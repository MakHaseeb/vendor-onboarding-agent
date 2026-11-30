import json

import chromadb
import pytest
from fastapi.testclient import TestClient

import app.main as main
from app.main import app
from app.rag import PolicyIndex
from tests.test_extract import BAD_JSON, FakeClient
from tests.test_sheet import FakeSheet

# The password used in these tests (a fake one, only for tests)
TEST_KEY = "test-secret-key"

# TestClient calls our app like a browser would, without starting a server.
# "client" sends the right key. "anonymous" sends none.
client = TestClient(app, headers={"X-API-Key": TEST_KEY})
anonymous = TestClient(app)


# Runs before every test: the server has the test key set.
@pytest.fixture(autouse=True)
def server_has_a_key(monkeypatch):
    monkeypatch.setenv("SUBMIT_API_KEY", TEST_KEY)

# Tiny fake file content (a real PDF is not needed here, the AI is fake too)
FAKE_PDF = b"%PDF-1.4 SAMPLE"
FILES = {
    "trade_licence": ("licence.pdf", FAKE_PDF, "application/pdf"),
    "vat_certificate": ("vat.pdf", FAKE_PDF, "application/pdf"),
}

# Far-away dates, so these tests give the same answer whatever day they run
HEALTHY_JSON = json.dumps({"company_name": "Gulf Shine Facilities", "licence_number": "DED-200300",
                           "licence_expiry": "2099-01-01", "trn": "100123456700003"})
EXPIRED_JSON = json.dumps({"company_name": "Palm Grove Landscaping", "licence_number": "DED-300400",
                           "licence_expiry": "2000-01-01", "trn": "100456789000003"})


@pytest.fixture(scope="module")
def index():
    return PolicyIndex(client=chromadb.EphemeralClient(), name="test_api_policy")


# Swaps the real AI, sheet and cache for fakes, so no Google or Gemini is touched.
def use_fakes(monkeypatch, tmp_path, index, answers, sheet):
    ai = FakeClient(answers)
    monkeypatch.setattr(main, "get_index", lambda: index)
    monkeypatch.setattr(main, "get_client", lambda: ai)
    monkeypatch.setattr(main, "get_worksheet", lambda: sheet)
    monkeypatch.setattr(main, "get_options", lambda: {
        "decide": {"extract_cache": tmp_path / "extract", "rag_cache": tmp_path / "rag", "wait": 0},
        "sheet": {"wait": 0},
    })
    return ai


def test_health_is_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_missing_vat_certificate_asks_for_documents():
    files = {"trade_licence": ("licence.pdf", FAKE_PDF, "application/pdf")}
    response = client.post("/submit", files=files)
    assert response.json() == {
        "decision": "request_documents",
        "missing": ["vat_certificate"],
    }


def test_no_files_at_all_lists_both_missing():
    # No files: send a harmless text field so the request is still a form
    response = client.post("/submit", data={"note": "hello"})
    assert response.json()["missing"] == ["trade_licence", "vat_certificate"]


def test_good_vendor_is_approved_and_saved_once(monkeypatch, tmp_path, index):
    sheet = FakeSheet()
    use_fakes(monkeypatch, tmp_path, index, [HEALTHY_JSON], sheet)

    first = client.post("/submit", files=FILES).json()
    second = client.post("/submit", files=FILES).json()  # same vendor again

    assert first == {"decision": "approve", "saved": "added"}
    assert second == {"decision": "approve", "saved": "duplicate"}
    assert len(sheet.rows) == 2  # header + one vendor


def test_expired_licence_asks_for_documents_and_saves_nothing(monkeypatch, tmp_path, index):
    sheet = FakeSheet()
    use_fakes(monkeypatch, tmp_path, index, [EXPIRED_JSON, "Expired licences are refused [3.2]."], sheet)

    body = client.post("/submit", files=FILES).json()

    assert body["decision"] == "request_documents"
    assert "[3.2]" in body["message"]
    assert len(sheet.rows) == 1  # only the header


def test_unreadable_documents_go_to_a_human(monkeypatch, tmp_path, index):
    sheet = FakeSheet()
    use_fakes(monkeypatch, tmp_path, index, [BAD_JSON, BAD_JSON], sheet)

    body = client.post("/submit", files=FILES).json()

    assert body["decision"] == "human_review"
    assert len(sheet.rows) == 1


def test_sheet_failure_sends_the_vendor_to_a_human(monkeypatch, tmp_path, index):
    sheet = FakeSheet(fail_times=99)
    use_fakes(monkeypatch, tmp_path, index, [HEALTHY_JSON], sheet)

    body = client.post("/submit", files=FILES).json()

    assert body["decision"] == "human_review"
    assert "Google Sheets" in body["reason"]


# --- the password on /submit ---

def test_health_needs_no_key():
    assert anonymous.get("/health").status_code == 200


def test_no_key_is_refused_before_any_work_is_done(monkeypatch, tmp_path, index):
    sheet = FakeSheet()
    ai = use_fakes(monkeypatch, tmp_path, index, [HEALTHY_JSON], sheet)

    response = anonymous.post("/submit", files=FILES)

    assert response.status_code == 401
    assert ai.calls == 0  # Gemini was never called
    assert len(sheet.rows) == 1  # nothing was saved


def test_wrong_key_is_refused(monkeypatch, tmp_path, index):
    sheet = FakeSheet()
    ai = use_fakes(monkeypatch, tmp_path, index, [HEALTHY_JSON], sheet)

    response = anonymous.post("/submit", files=FILES, headers={"X-API-Key": "not-the-key"})

    assert response.status_code == 401
    assert ai.calls == 0


def test_a_server_with_no_key_set_refuses_everyone(monkeypatch):
    monkeypatch.delenv("SUBMIT_API_KEY")  # the server was never given a secret

    response = client.post("/submit", files=FILES)  # even a request that sends a key

    assert response.status_code == 503


# --- the Google Sheet cannot even be opened ---

def test_a_sheet_that_cannot_be_opened_sends_the_vendor_to_a_human(monkeypatch, tmp_path, index):
    use_fakes(monkeypatch, tmp_path, index, [HEALTHY_JSON], FakeSheet())

    def cannot_open():
        raise FileNotFoundError("no key file")

    monkeypatch.setattr(main, "get_worksheet", cannot_open)

    response = client.post("/submit", files=FILES)

    assert response.status_code == 200  # a normal reply, not a crash
    body = response.json()
    assert body["decision"] == "human_review"
    assert body["reason"] == "Google Sheets connection failed: FileNotFoundError"
