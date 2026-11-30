"""Tests for tracing.py. A FAKE Langfuse is used, so nothing is sent anywhere."""
import json
from datetime import date

import chromadb
import pytest

from app import tracing
from app.decide import decide
from app.rag import PolicyIndex
from tests.test_decide import HEALTHY_JSON, TODAY
from tests.test_extract import GOOD_JSON, LICENCE, VAT, FakeClient


class FakeSpan:
    def __init__(self, record):
        self.record = record

    def update(self, output=None, **kwargs):
        self.record["output"] = output


class FakeManager:
    def __init__(self, record):
        self.record = record

    def __enter__(self):
        return FakeSpan(self.record)

    def __exit__(self, *args):
        self.record["closed"] = True
        self.record["error"] = args[0] is not None


class FakeTracer:
    """Pretends to be Langfuse and writes down every step it is given."""

    def __init__(self):
        self.records = []

    def start_as_current_observation(self, name, as_type, input=None):
        record = {"name": name, "input": input, "output": None, "closed": False}
        self.records.append(record)
        return FakeManager(record)


class BrokenTracer:
    def start_as_current_observation(self, **kwargs):
        raise ConnectionError("Langfuse is down")


@pytest.fixture
def tracer(monkeypatch):
    fake = FakeTracer()
    monkeypatch.setattr(tracing, "get_tracer", lambda: fake)
    return fake


@pytest.fixture(scope="module")
def index():
    return PolicyIndex(client=chromadb.EphemeralClient(), name="test_tracing_policy")


def test_a_step_records_its_name_input_and_output(tracer):
    with tracing.step("rules", days=12) as record:
        record.set({"passed": False})
    assert tracer.records == [{"name": "rules", "input": {"days": 12},
                               "output": {"passed": False}, "closed": True, "error": False}]


def test_personal_data_is_masked_before_it_is_recorded(tracer):
    with tracing.step("extract", note="owner 050 123 4567") as record:
        record.set({"reason": "ID 784-1990-1234567-1 and mail a@b.com"})
    saved = tracer.records[0]
    assert saved["input"] == {"note": "owner [PHONE]"}
    assert saved["output"] == {"reason": "ID [EMIRATES_ID] and mail [EMAIL]"}


def test_with_tracing_off_the_code_still_runs():
    with tracing.step("anything") as record:  # the test setup has tracing off
        record.set({"x": 1})
        result = 42
    assert result == 42


def test_a_broken_langfuse_never_breaks_the_agent(monkeypatch):
    monkeypatch.setattr(tracing, "get_tracer", lambda: BrokenTracer())
    with tracing.step("rules") as record:
        record.set({"passed": True})
        result = "agent carried on"
    assert result == "agent carried on"


def test_an_error_inside_a_step_still_closes_it_and_is_not_hidden(tracer):
    with pytest.raises(ValueError):
        with tracing.step("rules"):
            raise ValueError("boom")
    assert tracer.records[0]["closed"] is True
    assert tracer.records[0]["error"] is True


def test_no_keys_means_tracing_is_off(monkeypatch):
    monkeypatch.delenv("LANGFUSE_PUBLIC_KEY", raising=False)
    monkeypatch.delenv("LANGFUSE_SECRET_KEY", raising=False)
    assert tracing._build_client() is None


# --- the real flow ---

def run(index, tmp_path, client):
    return decide(LICENCE, VAT, TODAY, index, client=client,
                  extract_cache=tmp_path / "extract", rag_cache=tmp_path / "rag", wait=0)


def test_an_approved_run_records_extract_and_rules(tracer, index, tmp_path):
    run(index, tmp_path, FakeClient([HEALTHY_JSON]))
    assert [r["name"] for r in tracer.records] == ["extract", "rules"]
    assert tracer.records[1]["output"]["passed"] is True


def test_a_failed_rule_also_records_the_policy_lookup_with_cited_sections(tracer, index, tmp_path):
    run(index, tmp_path, FakeClient([GOOD_JSON, "Licence needs 30 days left [3.3]."]))
    assert [r["name"] for r in tracer.records] == ["extract", "rules", "policy_lookup"]
    assert tracer.records[2]["output"]["cited_sections"] == ["3.3"]


def test_the_pdfs_are_never_put_on_the_timeline(tracer, index, tmp_path):
    run(index, tmp_path, FakeClient([GOOD_JSON, "Licence needs 30 days left [3.3]."]))
    everything = json.dumps(tracer.records, default=str)
    assert LICENCE.decode() not in everything
    assert VAT.decode() not in everything
