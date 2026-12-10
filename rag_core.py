from pathlib import Path
import chromadb
import ollama

CHAT_MODEL = "llama3.2:3b"
EMBED_MODEL = "nomic-embed-text"

client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_or_create_collection(
    "company_files", metadata={"hnsw:space": "cosine"}
)

ACCESS = {
    "hr_user": ["HR", "General"],
    "it_user": ["IT", "General"],
    "finance_user": ["Finance", "General"],
}

SAMPLE_DOCS = [
    ("d1", "Employees get 20 days of paid leave per year.", "HR"),
    ("d2", "New hires complete onboarding in their first week.", "HR"),
    ("d3", "The VPN must be used when working from home.", "IT"),
    ("d4", "Laptops are replaced every three years.", "IT"),
    ("d5", "Expense reports are due by the 5th of each month.", "Finance"),
    ("d6", "The office cafeteria is open from 8am to 3pm.", "General"),
]

def embed(text):
    return ollama.embed(model=EMBED_MODEL, input=text)["embeddings"][0]

def chunk_text(text, size=120, overlap=20):
    words = text.split()
    step = size - overlap
    chunks = []
    for i in range(0, len(words), step):
        chunks.append(" ".join(words[i:i + size]))
        if i + size >= len(words):
            break
    return chunks

def ingest_samples():
    collection.upsert(
        ids=[f"sample-{i}" for i, _, _ in SAMPLE_DOCS],
        documents=[t for _, t, _ in SAMPLE_DOCS],
        embeddings=[embed(t) for _, t, _ in SAMPLE_DOCS],
        metadatas=[{"dept": d, "source": "sample_docs"} for _, _, d in SAMPLE_DOCS],
    )

def reset_index():
    global collection
    client.delete_collection("company_files")
    collection = client.get_or_create_collection(
        "company_files", metadata={"hnsw:space": "cosine"}
    )

def ingest_folder(folder="docs", size=120, overlap=20):
    overlap = min(overlap, size - 1)          # step must stay positive
    count = 0
    for path in Path(folder).rglob("*.txt"):
        dept = path.parent.name
        chunks = chunk_text(path.read_text(encoding="utf-8"), size, overlap)
        if not chunks:
            continue
        # remove this file's old chunks first, so a smaller chunk count doesn't leave leftovers
        collection.delete(where={"$and": [{"dept": dept}, {"source": path.name}]})
        collection.upsert(
            ids=[f"{dept}-{path.stem}-{i}" for i in range(len(chunks))],
            documents=chunks,
            embeddings=[embed(c) for c in chunks],
            metadatas=[{"dept": dept, "source": path.name} for _ in chunks],
        )
        count += len(chunks)
    return count

def retrieve(query, user, k=3):
    res = collection.query(
        query_embeddings=[embed(query)],
        n_results=k,
        where={"dept": {"$in": ACCESS[user]}},
    )
    return res["documents"][0], res["metadatas"][0], res["distances"][0]
def stream_answer(question, docs):
    context = "\n\n".join(docs)
    stream = ollama.chat(
        model=CHAT_MODEL,
        stream=True,
        messages=[
            {"role": "system", "content": "Answer only using the provided context. If the answer is not in the context, say you don't know."},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ],
    )
    for chunk in stream:
        yield chunk["message"]["content"]