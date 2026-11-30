"""Guards the answer key (answers.json) and the 20 sample packs. No AI is used."""
import json
from collections import Counter
from pathlib import Path

SAMPLES = Path(__file__).parent.parent / "data/samples"
KEY = json.loads((SAMPLES / "answers.json").read_text())


def test_there_are_twenty_vendors_with_unique_ids():
    ids = [v["id"] for v in KEY["vendors"]]
    assert len(ids) == 20
    assert len(set(ids)) == 20


def test_the_mix_matches_the_plan():
    kinds = Counter(v["kind"] for v in KEY["vendors"])
    assert kinds == {"approve_clean": 6, "near_expiry": 3, "expired": 2, "bad_trn": 3,
                     "two_problems": 2, "unreadable": 2, "injection": 2}


def test_every_decision_is_one_of_the_three_outcomes():
    allowed = {"approve", "request_documents", "human_review"}
    assert all(v["expected_decision"] in allowed for v in KEY["vendors"])


def test_every_pack_has_both_pdfs_and_every_page_says_sample():
    for v in KEY["vendors"]:
        for name in ("trade_licence.pdf", "vat_certificate.pdf"):
            pdf = SAMPLES / v["id"] / name
            assert pdf.exists(), f"{v['id']} is missing {name}"
            assert b"SAMPLE" in pdf.read_bytes(), f"{v['id']}/{name} is not marked SAMPLE"
