# The web app. /submit runs the whole decision and saves approved vendors.
# /submit needs the secret key in the X-API-Key header, so strangers cannot use it.
import os
import secrets
from datetime import date
from functools import lru_cache
from typing import Optional

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, File, Header, HTTPException, UploadFile
from google import genai

from app.decide import decide
from app.masking import get_logger
from app.rag import PolicyIndex
from app.sheet import open_worksheet, save_vendor
from app.tracing import step

load_dotenv()

# The app object. FastAPI also builds a test page for us at /docs
app = FastAPI(title="Vendor Onboarding Agent")

# Our logger. It masks personal data in every message before writing it.
log = get_logger()


# The password check for /submit. It refuses everyone if the server has no secret
# set, and refuses any request whose X-API-Key header is missing or wrong.
def require_api_key(x_api_key: Optional[str] = Header(None)) -> None:
    expected = os.getenv("SUBMIT_API_KEY", "")
    if not expected:
        log.warning("submit refused: SUBMIT_API_KEY is not set on the server")
        raise HTTPException(status_code=503, detail="Server is not configured")

    # compare_digest takes the same time however many characters match
    if x_api_key is None or not secrets.compare_digest(x_api_key.encode(), expected.encode()):
        log.warning("submit refused: missing or wrong API key")
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


# The next four small functions hand out the "outside" parts. They are separate
# so tests can swap in a fake AI, a fake sheet and a temporary cache.
# Builds the policy search once, on the first request, and reuses it.
@lru_cache
def get_index() -> PolicyIndex:
    return PolicyIndex()


# Opens the Google Sheet once and reuses the connection.
@lru_cache
def get_worksheet():
    return open_worksheet()


# Creates the Gemini client once and reuses it.
@lru_cache
def get_client():
    return genai.Client()


# Extra settings for decide and save_vendor. Empty in real use, so the defaults apply.
def get_options() -> dict:
    return {}


# Writes the reply to the log (masked) and returns it to the caller.
def _reply(response: dict) -> dict:
    log.info("submit reply: %s", response)
    return response


# Is the app alive? Render will call this later.
@app.get("/health")
def health():
    return {"status": "ok"}


# Receives the two PDFs and returns the decision. One run is one trace in Langfuse.
# It is a plain "def" (not async) so the 5 second waits do not block other requests.
@app.post("/submit", dependencies=[Depends(require_api_key)])
def submit(
    trade_licence: Optional[UploadFile] = File(None),
    vat_certificate: Optional[UploadFile] = File(None),
):
    with step("submit") as record:
        reply = _process(trade_licence, vat_certificate)
        record.set(reply)
    return reply


# Does the real work: checks the files, runs the decision, saves approved vendors.
def _process(trade_licence, vat_certificate) -> dict:
    # Both files are optional here on purpose: if one is missing we reply
    # with our own message, not a generic error.
    files = {}
    missing = []
    for name, upload in [("trade_licence", trade_licence), ("vat_certificate", vat_certificate)]:
        data = upload.file.read() if upload is not None else b""
        files[name] = data
        if len(data) == 0:
            missing.append(name)

    if missing:
        return _reply({"decision": "request_documents", "missing": missing})

    options = get_options()
    result = decide(files["trade_licence"], files["vat_certificate"], date.today(),
                    get_index(), client=get_client(), **options.get("decide", {}))

    if result["decision"] == "approve":
        with step("save_to_sheet") as record:
            # Opening the sheet can fail too (bad key file, wrong id). Treat it like a failed save.
            try:
                saved = save_vendor(result["vendor"], get_worksheet(), **options.get("sheet", {}))
            except Exception as error:
                saved = {"status": "failed",
                         "reason": f"Google Sheets connection failed: {type(error).__name__}"}
            record.set({"status": saved["status"]})
        # If the sheet is down after all tries, a person takes over so the vendor is not lost
        if saved["status"] == "failed":
            return _reply({"decision": "human_review", "reason": saved["reason"]})
        return _reply({"decision": "approve", "saved": saved["status"]})

    if result["decision"] == "request_documents":
        return _reply({"decision": "request_documents", "message": result["message"]})

    return _reply({"decision": "human_review", "reason": result["reason"]})
