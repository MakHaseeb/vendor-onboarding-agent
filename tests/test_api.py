from fastapi.testclient import TestClient

from app.main import app

# TestClient calls our app like a browser would, without starting a server
client = TestClient(app)

# Tiny fake file content (a real PDF is not needed for this step)
FAKE_PDF = b"%PDF-1.4 SAMPLE"


def test_health_is_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_both_files_are_received():
    files = {
        "trade_licence": ("licence.pdf", FAKE_PDF, "application/pdf"),
        "vat_certificate": ("vat.pdf", FAKE_PDF, "application/pdf"),
    }
    response = client.post("/submit", files=files)
    assert response.json() == {"status": "received", "missing": []}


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
