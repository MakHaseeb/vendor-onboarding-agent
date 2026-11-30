"""Runs the REAL AI on the 5 sample vendors and compares with answers.json.

Run:  .venv/bin/python check_extract.py
Answers are cached, so running it a second time makes no AI calls.
"""
import json
from pathlib import Path

from app.extract import extract_vendor

SAMPLES = Path("data/samples")
FIELDS = ["company_name", "licence_number", "licence_expiry", "trn"]


def main():
    key = json.loads((SAMPLES / "answers.json").read_text())
    right = 0
    for v in key["vendors"]:
        if v["expected_decision"] == "human_review":
            continue  # these are unreadable on purpose, run_evals.py checks them
        folder = SAMPLES / v["id"]
        result = extract_vendor(
            (folder / "trade_licence.pdf").read_bytes(),
            (folder / "vat_certificate.pdf").read_bytes(),
        )
        if result["status"] != "ok":
            print(f"{v['id']}: HUMAN REVIEW ({result['reason']})")
            continue

        got = result["vendor"].model_dump(mode="json")  # dates become text
        wrong = [f for f in FIELDS if got[f] != v[f]]
        source = "cache" if result["from_cache"] else "AI"
        if wrong:
            print(f"{v['id']}: WRONG fields {wrong} ({source})")
            for f in wrong:
                print(f"    {f}: expected {v[f]!r}, got {got[f]!r}")
        else:
            right += 1
            print(f"{v['id']}: all 4 fields correct ({source})")

    print(f"\n{right} of {len(key['vendors'])} vendors extracted correctly")


if __name__ == "__main__":
    main()
