from typing import Optional

from fastapi import FastAPI, File, UploadFile

# The app object. FastAPI also builds a test page for us at /docs
app = FastAPI(title="Vendor Onboarding Agent")


@app.get("/health")
def health():
    # "Is the app alive?" Render will call this later
    return {"status": "ok"}


@app.post("/submit")
async def submit(
    # Both files are optional here ON PURPOSE: if one is missing,
    # we want to reply with our own message, not a generic error.
    trade_licence: Optional[UploadFile] = File(None),
    vat_certificate: Optional[UploadFile] = File(None),
):
    # Exact check in plain code (no AI): is each file present and not empty?
    missing = []
    for name, upload in [("trade_licence", trade_licence), ("vat_certificate", vat_certificate)]:
        if upload is None or len(await upload.read()) == 0:
            missing.append(name)

    # Missing a file -> the "request documents" outcome
    if missing:
        return {"decision": "request_documents", "missing": missing}

    # Both present. Later steps (AI, rules, policy) will go here.
    return {"status": "received", "missing": []}
