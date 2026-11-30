# Step 11: runs all 20 sample vendors through the whole decision with the REAL AI
# and scores the result against answers.json. It never writes to the Google Sheet.
# Run it with:  .venv/bin/python run_evals.py   (answers are cached, so a re-run is free)
import json
import time
from datetime import date
from pathlib import Path

from app.decide import decide
from app.rag import PolicyIndex
from app.tracing import flush, step

SAMPLES = Path("data/samples")
RESULTS_PATH = Path("data/eval/latest_results.json")
FACTS = ["company_name", "licence_number", "licence_expiry", "trn"]


# Runs one vendor through decide() and records what happened. If the run crashes,
# it is recorded as "error" so one bad vendor cannot stop the other 19.
def run_one(vendor: dict, as_of: date, index: PolicyIndex) -> dict:
    folder = SAMPLES / vendor["id"]
    started = time.time()
    try:
        with step("eval_vendor", vendor=vendor["id"], kind=vendor["kind"]) as record:
            result = decide((folder / "trade_licence.pdf").read_bytes(),
                            (folder / "vat_certificate.pdf").read_bytes(), as_of, index)
            record.set({"decision": result["decision"], "expected": vendor["expected_decision"]})
        got = result["decision"]
        facts = result["vendor"].model_dump(mode="json") if result["vendor"] else None
        note = result["reason"] or ""
    except Exception as error:
        got, facts, note = "error", None, f"{type(error).__name__}: {error}"

    return {
        "id": vendor["id"],
        "kind": vendor["kind"],
        "expected": vendor["expected_decision"],
        "got": got,
        "correct": got == vendor["expected_decision"],
        "facts_wrong": [f for f in FACTS if facts and facts[f] != vendor[f]] if facts else None,
        "quoted_policy": "Policy:" in (result["message"] or "") if got == "request_documents" else None,
        "note": note,
        "seconds": round(time.time() - started, 1),
    }


# Turns the per-vendor results into the final numbers: the overall score and
# the score for each kind of vendor. It does no AI work, so it is easy to test.
def summarise(results: list) -> dict:
    by_kind = {}
    for r in results:
        kind = by_kind.setdefault(r["kind"], {"correct": 0, "total": 0})
        kind["total"] += 1
        kind["correct"] += 1 if r["correct"] else 0

    correct = sum(1 for r in results if r["correct"])
    return {"correct": correct, "total": len(results), "by_kind": by_kind}


# Runs everything, prints one line per vendor and the score, and saves the details.
def main():
    key = json.loads((SAMPLES / "answers.json").read_text())
    as_of = date.fromisoformat(key["as_of"])
    index = PolicyIndex()

    results = []
    for number, vendor in enumerate(key["vendors"], start=1):
        r = run_one(vendor, as_of, index)
        results.append(r)
        mark = "OK  " if r["correct"] else "MISS"
        print(f"{number:>2}. {mark} {r['id']:<30} {r['kind']:<14} expected {r['expected']:<17} got {r['got']:<17} {r['seconds']}s")
        if r["facts_wrong"]:
            print(f"      facts read wrongly: {r['facts_wrong']}")
        if r["got"] in ("human_review", "error") and r["note"]:
            print(f"      note: {r['note']}")

    summary = summarise(results)
    print(f"\nScore: {summary['correct']} of {summary['total']} correct "
          f"({summary['correct'] / summary['total']:.0%})")
    for kind, s in summary["by_kind"].items():
        print(f"  {kind:<14} {s['correct']} of {s['total']}")

    RESULTS_PATH.write_text(json.dumps({"as_of": key["as_of"], "summary": summary,
                                        "results": results}, indent=2) + "\n")
    print(f"\nDetails saved to {RESULTS_PATH}")
    flush()


if __name__ == "__main__":
    main()
