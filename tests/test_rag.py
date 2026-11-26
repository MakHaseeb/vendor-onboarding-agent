"""Tests for rag.py. Search uses the free local embedding model.
Answering uses a FAKE AI, so no Gemini quota is used."""
import chromadb
import pytest

from app.rag import PolicyIndex, answer_question, load_chunks
from tests.test_extract import FakeClient  # the same pretend-Gemini as before


@pytest.fixture(scope="module")
def index():
    # An in-memory index, built once for all tests in this file
    return PolicyIndex(client=chromadb.EphemeralClient(), name="test_policy")


# --- chunking ---

def test_chunks_are_one_per_clause_with_section_numbers():
    chunks = load_chunks()
    ids = [c["id"] for c in chunks]
    assert "3.1" in ids and "4.1" in ids and "5.1" in ids
    assert len(ids) == len(set(ids))  # every clause number appears once
    first_licence = next(c for c in chunks if c["id"] == "3.1")
    assert first_licence["title"] == "Trade licence"
    assert "30 days" in first_licence["text"]


# --- retrieval: the right clause should be in the top 3 ---

@pytest.mark.parametrize("question, expected_section", [
    ("How many days must a trade licence stay valid?", "3.1"),
    ("How many digits must the TRN have?", "4.1"),
    ("Can the same supplier be added twice?", "5.1"),
    ("When does a manager need to sign off?", "6.3"),
])
def test_search_finds_the_right_clause(index, question, expected_section):
    found = [h["section"] for h in index.search(question, k=3)]
    assert expected_section in found


# --- answering with citations (fake AI) ---

def ask(index, tmp_path, client):
    return answer_question("How long must a licence be valid?", index,
                           client=client, cache_dir=tmp_path, wait=0)


def test_answer_quotes_a_section_number(index, tmp_path):
    client = FakeClient(["A licence must be valid for at least 30 days [3.1]."])
    result = ask(index, tmp_path, client)
    assert result["status"] == "ok"
    assert result["sections"] == ["3.1"]


def test_invented_citation_is_rejected_after_one_retry(index, tmp_path):
    client = FakeClient(["Thirty days [9.9].", "Thirty days [9.9]."])
    result = ask(index, tmp_path, client)
    assert result["status"] == "unverified"
    assert client.calls == 2  # one try + one retry, not forever


def test_not_covered_answer_is_accepted(index, tmp_path):
    client = FakeClient(["Not covered by the policy."])
    result = ask(index, tmp_path, client)
    assert result["status"] == "ok"
    assert result["sections"] == []


def test_second_ask_uses_the_cache(index, tmp_path):
    ask(index, tmp_path, FakeClient(["At least 30 days [3.1]."]))
    second = FakeClient([])  # any AI call would crash this test
    result = ask(index, tmp_path, second)
    assert result["from_cache"] is True
    assert second.calls == 0
