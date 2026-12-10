from pathlib import Path
import chromadb
import ollama

def embed(text):
    return ollama.embed(model="nomic-embed-text", input=text)["embeddings"][0]

client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_or_create_collection(
    "company_files", metadata={"hnsw:space": "cosine"}
)

def chunk_text(text, size=120, overlap=20):
    words = text.split()
    step = size - overlap
    chunks = []
    for i in range(0, len(words), step):
        chunks.append(" ".join(words[i:i + size]))
        if i + size >= len(words):
            break
    return chunks

def ingest(folder="docs"):
    for path in Path(folder).rglob("*.txt"):
        dept = path.parent.name
        chunks = chunk_text(path.read_text(encoding="utf-8"))
        if not chunks:
            continue
        collection.upsert(
            ids=[f"{dept}-{path.stem}-{i}" for i in range(len(chunks))],
            documents=chunks,
            embeddings=[embed(c) for c in chunks],
            metadatas=[{"dept": dept, "source": path.name} for _ in chunks],
        )
        print(f"Ingested {path} ({len(chunks)} chunks)")

ACCESS = {
    "hr_user": ["HR", "General"],
    "it_user": ["IT", "General"],
    "finance_user": ["Finance", "General"],
}

def retrieve(query, user, k=3):
    res = collection.query(
        query_embeddings=[embed(query)],
        n_results=k,
        where={"dept": {"$in": ACCESS[user]}},
    )
    return res["documents"][0], res["metadatas"][0]

def answer(question, user):
    docs, metas = retrieve(question, user)
    context = "\n\n".join(docs)
    response = ollama.chat(
        model="llama3.2:3b",
        messages=[
            {"role": "system", "content": "Answer only using the provided context. If the answer is not in the context, say you don't know."},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ],
    )
    sources = sorted({m["source"] for m in metas})
    return response["message"]["content"], sources

ingest()

user = input(f"Log in as {list(ACCESS)}: ")
while True:
    q = input("\nAsk (or 'quit'): ")
    if q == "quit":
        break
    text, sources = answer(q, user)
    print(text)
    print("Sources:", ", ".join(sources))