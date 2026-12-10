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

query = input("Ask something: ")
q = embed(query)

results = sorted(
    ((cosine(q, v), d) for v, d in zip(doc_vectors, docs)),
    reverse=True,
)
for score, doc in results:
    print(f"{score:.3f}  {doc}")

exportable_docs = [d for _, d in results]
  
