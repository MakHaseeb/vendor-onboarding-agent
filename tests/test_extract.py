"""Tests for extract.py. They use a FAKE AI, so they cost no free quota."""
import json

from app.extract import extract_vendor

LICENCE = b"%PDF fake licence SAMPLE"
VAT = b"%PDF fake vat SAMPLE"

GOOD_JSON = json.dumps({
    "company_name": "Al Noor Cleaning Services",
    "licence_number": "DED-100203",
    "licence_expiry": "2026-12-07",
    "trn": "100456789000003",
})
BAD_JSON = json.dumps({
    "company_name": "Al Noor Cleaning Services",
    "licence_number": None,  # the AI could not find it
    "licence_expiry": "2026-12-07",
    "trn": "100456789000003",
})


class FakeResponse:
    def __init__(self, text):
        self.text = text


class FakeClient:
    """Pretends to be Gemini. Gives back the answers we list, one per call."""

    def __init__(self, answers):
        self.answers = list(answers)
        self.calls = 0
        self.models = self  # so client.models.generate_content(...) works

    def generate_content(self, **kwargs):
        self.calls += 1
        answer = self.answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return FakeResponse(answer)


def run(client, tmp_path):
    return extract_vendor(LICENCE, VAT, client=client, cache_dir=tmp_path, wait=0)


def test_good_answer_is_accepted(tmp_path):
    result = run(FakeClient([GOOD_JSON]), tmp_path)
    assert result["status"] == "ok"
    assert result["vendor"].company_name == "Al Noor Cleaning Services"
    assert result["from_cache"] is False


def test_bad_first_answer_then_good_uses_the_retry(tmp_path):
    client = FakeClient([BAD_JSON, GOOD_JSON])
    result = run(client, tmp_path)
    assert result["status"] == "ok"
    assert client.calls == 2  # first try + one retry


def test_two_bad_answers_go_to_a_human(tmp_path):
    client = FakeClient([BAD_JSON, BAD_JSON])
    result = run(client, tmp_path)
    assert result["status"] == "human_review"
    assert client.calls == 2  # we retried ONCE, not forever


def test_ai_error_then_good_answer_still_works(tmp_path):
    client = FakeClient([RuntimeError("503 overloaded"), GOOD_JSON])
    assert run(client, tmp_path)["status"] == "ok"


def test_second_run_uses_cache_and_makes_no_ai_call(tmp_path):
    first = FakeClient([GOOD_JSON])
    run(first, tmp_path)
    second = FakeClient([])  # empty: any AI call would crash this test
    result = run(second, tmp_path)
    assert result["from_cache"] is True
    assert second.calls == 0


def test_failed_answers_are_not_cached(tmp_path):
    run(FakeClient([BAD_JSON, BAD_JSON]), tmp_path)
    retry = FakeClient([GOOD_JSON])  # a later run must try the AI again
    assert run(retry, tmp_path)["status"] == "ok"
    assert retry.calls == 1
