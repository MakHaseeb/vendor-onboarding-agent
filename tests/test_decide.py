"""Tests for decide.py. A FAKE AI answers, so no Gemini quota is used."""
import json
from datetime import date

import chromadb
import pytest

from app.decide import decide
from app.rag import PolicyIndex
from tests.test_extract import BAD_JSON, GOOD_JSON, LICENCE, VAT, FakeClient

TODAY = date(2026, 11, 25)  # the same fixed date as the sample packs

# A vendor with plenty of validity and a correct 15-digit TRN
HEALTHY_JSON = json.dumps({
    "company_name": "Gulf Shine Facilities",
    "licence_number": "DED-200300",
    "licence_expiry": "2027-06-30",
    "trn": "100123456700003",
})
# Expired licence AND a 14-digit TRN, so two rules fail at once
TWO_PROBLEMS_JSON = json.dumps({
    "company_name": "Palm Grove Landscaping",
    "licence_number": "DED-300400",
    "licence_expiry": "2026-11-22",
    "trn": "10045678900000",
})


@pytest.fixture(scope="module")
def index():
    return PolicyIndex(client=chromadb.EphemeralClient(), name="test_decide_policy")


def run(index, tmp_path, client):
    return decide(LICENCE, VAT, TODAY, index, client=client,
                  extract_cache=tmp_path / "extract", rag_cache=tmp_path / "rag", wait=0)


def test_good_vendor_is_approved_without_asking_the_policy(index, tmp_path):
    client = FakeClient([HEALTHY_JSON])
    result = run(index, tmp_path, client)
    assert result["decision"] == "approve"
    assert result["vendor"].trn == "100123456700003"
    assert client.calls == 1  # only the extraction, no policy lookup


def test_al_noor_is_asked_for_documents_with_the_policy_quoted(index, tmp_path):
    client = FakeClient([GOOD_JSON, "Licence needs at least 30 days left [3.3]."])
    result = run(index, tmp_path, client)
    assert result["decision"] == "request_documents"
    assert "12 days" in result["message"]
    assert "[3.3]" in result["message"]


def test_two_failed_rules_give_two_policy_lookups(index, tmp_path):
    client = FakeClient([TWO_PROBLEMS_JSON, "Expired licences are refused [3.2].",
                         "The TRN must have 15 digits [4.1]."])
    result = run(index, tmp_path, client)
    assert result["decision"] == "request_documents"
    assert "[3.2]" in result["message"] and "[4.1]" in result["message"]
    assert client.calls == 3


def test_unreadable_documents_go_to_a_human(index, tmp_path):
    client = FakeClient([BAD_JSON, BAD_JSON])  # extraction fails twice
    result = run(index, tmp_path, client)
    assert result["decision"] == "human_review"
    assert result["vendor"] is None
    assert result["reason"]
    assert client.calls == 2  # no rules and no policy lookup after a failed read


def test_unverified_policy_answer_still_asks_for_documents_but_without_a_quote(index, tmp_path):
    client = FakeClient([GOOD_JSON, "Made up [9.9].", "Made up [9.9]."])
    result = run(index, tmp_path, client)
    assert result["decision"] == "request_documents"
    assert "12 days" in result["message"]
    assert "Policy:" not in result["message"]
