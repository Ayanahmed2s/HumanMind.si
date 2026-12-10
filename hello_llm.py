import math
import ollama

docs = [
    "Employees get 20 days of paid leave per year.",
    "The VPN must be used when working from home.",
    "Expense reports are due by the 5th of each month.",
    "The office cafeteria is open from 8am to 3pm.",
]

def embed(text):
    return ollama.embed(model="nomic-embed-text", input=text)["embeddings"][0]

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))

doc_vectors = [embed(d) for d in docs]

def retrieve(query, k=4):
    q = embed(query)
    scored = sorted(
        ((cosine(q, v), d) for v, d in zip(doc_vectors, docs)),
        reverse=True,
    )
    return [d for _, d in scored[:k]]   # your line, plus [:k] to keep the top k
print(retrieve("When are expense reports due?", k=4))  # Example usage of the retrieve function
def answer(question):
    context = "\n".join(retrieve(question, k=2))
    response = ollama.chat(
        model="llama3.2:3b",
        messages=[
            # {"role": "system", "content": "Answer only using the provided context. If the answer is not in the context, say you don't know."},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ],
    )
    return response["message"]["content"]

while True:
    q = input("\nAsk (or 'quit'): ")
    if q == "quit":
        break
    print(answer(q))