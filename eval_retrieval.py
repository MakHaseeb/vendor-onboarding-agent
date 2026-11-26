# Step 6: measures how good the policy search is, using the 10 approved questions.
# Run it with:  .venv/bin/python eval_retrieval.py   (free, uses no Gemini quota)
import json
from pathlib import Path

from app.rag import PolicyIndex

QUESTIONS_PATH = Path("data/eval/retrieval_questions.json")
K = 3


# Runs every question through the search. A question is a "hit" if at least one
# correct clause is among the top K results. Returns the hit rate and the details.
def hit_rate(index: PolicyIndex, questions: list, k: int = K):
    details = []
    for item in questions:
        found = [hit["section"] for hit in index.search(item["question"], k=k)]
        is_hit = any(section in found for section in item["expected"])
        details.append({"question": item["question"], "expected": item["expected"],
                        "found": found, "hit": is_hit})
    hits = sum(1 for d in details if d["hit"])
    return hits / len(questions), details


# Prints each question with a tick or cross, then the final score.
def main():
    questions = json.loads(QUESTIONS_PATH.read_text())
    rate, details = hit_rate(PolicyIndex(), questions)

    for number, d in enumerate(details, start=1):
        mark = "HIT " if d["hit"] else "MISS"
        print(f"{number:>2}. {mark} expected {d['expected']}  found {d['found']}")
        if not d["hit"]:
            print(f"      question: {d['question']}")

    hits = sum(1 for d in details if d["hit"])
    print(f"\nHit rate at {K}: {hits} of {len(details)} = {rate:.0%}")


if __name__ == "__main__":
    main()
