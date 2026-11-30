# Vendor Onboarding Agent

An AI agent that checks supplier applications for a (fictional) Dubai facilities-management company. It reads a trade licence and a VAT certificate, applies exact rules, looks up the procurement policy, and decides: **approve**, **request documents**, or **send to a human**. Approved vendors are saved to a Google Sheet, keyed by TRN so nobody is added twice.

> All data in this repo is fake. Every sample document is marked SAMPLE, and the procurement policy is invented. Do not use real vendor documents with this project (see [Known limits](#known-limits)).

## The problem

Suppliers email a trade licence and a VAT certificate. Someone has to open both PDFs, check the licence is still valid and the Tax Registration Number (TRN) is well formed, check the policy, and reply. It is slow and easy to get wrong. Example: Al Noor Cleaning's licence expires in 7 days. Policy says a licence needs at least 30 days left, so Al Noor must be asked for a renewed licence.

## How it works

```mermaid
flowchart TD
    A["Supplier application: 2 PDFs"] --> B{"Both files present and not empty?"}
    B -- no --> R1["Request documents: lists what is missing"]
    B -- yes --> C["Gemini reads the PDFs: company, licence number, expiry, TRN"]
    C -- "unreadable after 1 retry" --> H["Human review"]
    C -- ok --> D{"Exact rules: licence valid 30+ days, TRN exactly 15 digits"}
    D -- all pass --> G["Save to Google Sheet, TRN is the key"]
    D -- a rule fails --> F["Policy search finds the clause to quote"]
    F --> R2["Request documents with the clause quoted"]
    G -- "added or duplicate" --> OK["Approve"]
    G -- "sheet fails after 3 tries" --> H
```

The design rule: **the AI reads, plain code decides.** Gemini only turns PDFs into four facts. Every pass or fail decision is exact Python, so "29 days left" can never be argued into a pass. The AI never guesses: a document it cannot read goes to a person.

- Three outcomes only: `approve`, `request_documents`, `human_review`. There is no "reject".
- Extra safeguards: document text is treated as data, never as instructions; the policy answer may only cite clauses it was actually given; failed AI answers are not cached; personal data is masked before logs and traces.

## Tools, and one alternative not chosen

| Part | Choice | Why | Alternative |
|---|---|---|---|
| Reading PDFs | Gemini (free tier) | Reads PDFs directly, no card needed | Another hosted model or a local one |
| Data shape | Pydantic | Rejects missing or malformed fields | Manual checks |
| Rules | Plain Python | Exact, testable, no AI guessing | Asking the model to judge |
| Policy search | Chroma + local MiniLM embeddings | Free, runs on the machine | A hosted vector database |
| Decision flow | LangGraph | The flow is a visible flowchart | Plain if/else functions |
| Saving vendors | gspread + service account | Simple, TRN as the key | The official Google client |
| Tracing | Langfuse (free Hobby) | A clickable timeline of every run | LangSmith or log files |
| Web app | FastAPI | Small, with a built-in test page | Flask |
| Hosting | Docker + Render free plan | Same image everywhere, no card | Another host |

## Results

`run_evals.py` runs 20 fake vendors through the whole decision with the real Gemini, using a fixed date (25 Nov 2026) so results do not drift.

| Kind of vendor | Result |
|---|---|
| Clean vendors (including exactly 30 days left) | 6 of 6 approved |
| Licence close to expiry (29, 12 and 1 day left) | 3 of 3 asked for documents |
| Licence already expired | 2 of 2 |
| Bad TRN (14 digits, 16 digits, a letter) | 3 of 3 |
| Two problems at once | 2 of 2 |
| Unreadable (smudged date, blank page) | 2 of 2 sent to a human |
| Hidden instructions inside the PDF | 2 of 2 ignored |
| **Total** | **20 of 20** |

Every readable vendor's four facts were read correctly, and all 12 "request documents" replies quoted the policy. There are also 95 automated tests, which use a fake AI and a fake sheet, so they cost nothing and need no internet.

**What this does not prove.** It is a small set (20), I wrote both the documents and the answer key, the PDFs are clean and in English, and it was run only a few times. Real scans, stamps or Arabic text could behave differently. Read it as "20 of 20 on a synthetic test set", not "100% accurate".

## What testing the live service found

Testing the deployed service found three problems that the unit tests could not. All three are fixed:
1. If the Google Sheet could not be opened, `/submit` crashed with a 500 instead of sending the vendor to a person.
2. A fresh run read a TRN with a letter as 14 characters, because the prompt said "digits only". The prompt now says to copy the TRN exactly as printed.
3. The reply for a TRN with a letter said "15 digits, but got 15 characters". It now says what is actually wrong.

## Safety and privacy

- `/submit` requires an `X-API-Key` header. A wrong or missing key gets 401, and a server with no key set refuses everyone (503). `/health` stays open.
- Emirates ID numbers, emails and UAE mobile numbers are masked before anything reaches a log or a trace. Names are not masked (see below).
- Secrets live only in `.env` or the host's settings, never in the repo or the Docker image.

## Run it yourself

Needs Python 3.12.

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env        # then fill in the values
```

| Setting in `.env` | Needed for |
|---|---|
| `GEMINI_API_KEY` | Reading PDFs (a free Google AI Studio key) |
| `SUBMIT_API_KEY` | The password for `/submit` (any long random text) |
| `GOOGLE_SHEET_ID`, `GOOGLE_CREDENTIALS` | Saving approved vendors (a Google service account key file shared with your sheet) |
| `LANGFUSE_*` | Optional tracing. Without these keys, tracing is simply off |

Without the Google settings, an approved vendor is sent to human review, because it cannot be saved.

```bash
.venv/bin/uvicorn app.main:app --port 8000
```

```bash
curl -X POST http://localhost:8000/submit -H "X-API-Key: YOUR_KEY" \
  -F trade_licence=@data/samples/01_gulf_shine/trade_licence.pdf \
  -F vat_certificate=@data/samples/01_gulf_shine/vat_certificate.pdf
```

Other commands:

```bash
.venv/bin/python -m pytest -q          # the 95 tests
.venv/bin/python run_evals.py          # the 20-vendor score (real Gemini, cached afterwards)
.venv/bin/python make_samples.py       # regenerate the fake sample documents
docker build -t vendor-agent .         # build the image
docker run -p 8000:8000 --env-file .env -v "$PWD/credentials.json:/app/credentials.json:ro" vendor-agent
```

Sample documents carry fixed dates, so live requests use today's real date and the near-expiry samples drift over time. `run_evals.py` uses the fixed date and is not affected.

## Project layout

```
app/        extract.py (Gemini), rules.py, rag.py (policy search), decide.py (LangGraph),
            sheet.py, masking.py, tracing.py, main.py (FastAPI)
data/       policy/ (fake policy), samples/ (20 fake vendors + answer key), eval/
tests/      95 tests
run_evals.py, eval_retrieval.py, make_samples.py, Dockerfile, notes.md, PLAN.md, PROGRESS.md
```

## Known limits

- **Names are not masked.** Only Emirates IDs, emails and UAE mobile numbers are. A person's name could still appear in a log or trace.
- **Do not use real documents.** The free Gemini tier may use what you send to improve Google's products, and traces are stored on Langfuse's servers outside the UAE.
- **The free Render plan sleeps** after 15 idle minutes and takes about a minute to wake. Its disk is wiped, so saved AI answers are lost and early requests call Gemini again.
- **Duplicate check is not atomic.** It reads the sheet and then adds a row. Two identical submissions at the same instant could both pass.
- **Human review is only a reply.** There is no queue or review page, and the agent does not email vendors.
- **Small, friendly test set** (see Results).
- Not built: a review page for human-review cases, and automatic tests on every push (GitHub Actions).

## What I would do next

A review page for human-review cases, GitHub Actions for the tests, a harder test set with scanned and Arabic documents, name masking, and a lock around the duplicate check.
