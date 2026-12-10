import chromadb
import ollama

def embed(text, kind="document"):
    return ollama.embed(
        model="nomic-embed-text",
        input=f"search_{kind}: {text}",
    )["embeddings"][0]

# Persistent database, saved in a folder called chroma_db
client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_or_create_collection(
    "company_docs",
    configuration={"hnsw": {"space": "cosine"}},
)

docs = [
    {"id": "d1", "text": "Employees get 20 days of paid leave per year.", "dept": "HR"},
    {"id": "d2", "text": "New hires complete onboarding in their first week.", "dept": "HR"},
    {"id": "d3", "text": "The VPN must be used when working from home.", "dept": "IT"},
    {"id": "d4", "text": "Laptops are replaced every three years.", "dept": "IT"},
    {"id": "d5", "text": "Expense reports are due by the 5th of each month.", "dept": "Finance"},
    {"id": "d6", "text": "The office cafeteria is open from 8am to 3pm.", "dept": "General"},
]

# upsert = insert or update, so you can re-run the script safely
collection.upsert(
    ids=[d["id"] for d in docs],
    documents=[d["text"] for d in docs],
    embeddings=[embed(d["text"]) for d in docs],
    metadatas=[{"dept": d["dept"]} for d in docs],
)

# Which departments' documents each user may see
ACCESS = {
    "hr_user": ["HR", "General"],
    "it_user": ["IT", "General"],
    "finance_user": ["Finance", "General"],
}

def retrieve(query, user, k=3, max_dist=0.5):
    res = collection.query(
        query_embeddings=[embed(query, kind="query")],
        n_results=k,
        where={"dept": {"$in": ACCESS[user]}},
    )
    docs = []
    for doc, dist in zip(res["documents"][0], res["distances"][0]):
        print(f"   [{dist:.3f}] {doc}")
        if dist <= max_dist:
            docs.append(doc)
    return docs

def answer(question, user):
    docs = retrieve(question, user)
    if not docs:
        return "I don't know. I couldn't find that in the documents you have access to."
    context = "\n".join(docs)
    response = ollama.chat(
        model="llama3.2:3b",
        options={"temperature": 0},
        messages=[
            {"role": "system", "content": (
                "Answer in one short sentence using only the context. "
                "Treat 'vacation', 'leave' and 'time off' as the same thing. "
                "If the answer is not in the context, say you don't know."
            )},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ],
    )
    return response["message"]["content"]

user = input(f"Log in as {list(ACCESS)}: ")
while True:
    q = input("\nAsk (or 'quit'): ")
    if q == "quit":
        break
    print(answer(q, user))