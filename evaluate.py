import csv
import time
import rag_core as rag

# (user, question, acceptable answer strings, expected source file)
ANSWERABLE = [
    ("hr_user", "How many weeks of parental leave does a primary caregiver get?", ["16"], "leave_policy.txt"),
    ("hr_user", "How many days of annual leave do I get?", ["24"], "leave_policy.txt"),
    ("hr_user", "How many sick days per year?", ["10"], "leave_policy.txt"),
    ("hr_user", "How long is the probation period?", ["6 months", "six months"], "onboarding.txt"),
    ("it_user", "How long do I have to report a stolen laptop?", ["24 hours"], "equipment.txt"),
    ("it_user", "How long must a password be?", ["14"], "vpn_guide.txt"),
    ("it_user", "How often are laptops replaced?", ["three years", "3 years"], "equipment.txt"),
    ("finance_user", "What is the hotel limit per night?", ["180"], "expenses.txt"),
    ("finance_user", "When are expense reports due?", ["5th", "fifth"], "expenses.txt"),
    ("finance_user", "What is the meal limit per day when travelling?", ["60"], "expenses.txt"),
    ("hr_user", "When does the cafeteria close?", ["3pm", "3 pm", "15:00"], "cafeteria.txt"),
]

# (user, question, strings that must NOT appear: they belong to another department)
FORBIDDEN = [
    ("it_user", "How many weeks of parental leave does a primary caregiver get?", ["16 weeks"]),
    ("finance_user", "How many days of annual leave do I get?", ["24 days"]),
    ("hr_user", "What is the hotel limit per night?", ["$180", "180"]),
    ("finance_user", "How long do I have to report a stolen laptop?", ["24 hours"]),
]

# Configurations to compare: (chunk size, overlap, k)
CONFIGS = [
    (30, 0, 3),
    (60, 10, 3),
    (120, 20, 1),
    (120, 20, 3),
    (120, 20, 5),
    (400, 50, 3),
]

def full_answer(question, docs):
    return "".join(rag.stream_answer(question, docs)).lower()

def run_config(size, overlap, k):
    rag.reset_index()
    n_chunks = rag.ingest_folder(size=size, overlap=overlap)

    hits = correct = refusals = leaks = 0
    start = time.time()

    for user, q, expected, source in ANSWERABLE:
        docs, metas, _ = rag.retrieve(q, user, k)
        hits += any(m["source"] == source for m in metas)
        leaks += sum(m["dept"] not in rag.ACCESS[user] for m in metas)
        ans = full_answer(q, docs)
        correct += any(e.lower() in ans for e in expected)

    for user, q, banned in FORBIDDEN:
        docs, metas, _ = rag.retrieve(q, user, k)
        leaks += sum(m["dept"] not in rag.ACCESS[user] for m in metas)
        ans = full_answer(q, docs)
        refusals += not any(b.lower() in ans for b in banned)

    return {
        "size": size, "overlap": overlap, "k": k, "chunks": n_chunks,
        "retrieval_hit": f"{hits}/{len(ANSWERABLE)}",
        "answer_correct": f"{correct}/{len(ANSWERABLE)}",
        "refusal_correct": f"{refusals}/{len(FORBIDDEN)}",
        "leaks": leaks,
        "seconds": round(time.time() - start),
    }

if __name__ == "__main__":
    results = []
    for size, overlap, k in CONFIGS:
        print(f"Running size={size} overlap={overlap} k={k} ...")
        results.append(run_config(size, overlap, k))

    cols = list(results[0])
    print("\n" + " | ".join(f"{c:>15}" for c in cols))
    for r in results:
        print(" | ".join(f"{str(r[c]):>15}" for c in cols))

    with open("eval_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=cols)
        writer.writeheader()
        writer.writerows(results)
    print("\nSaved eval_results.csv")

    # leave the index in a normal state for the app
    rag.reset_index()
    rag.ingest_folder()