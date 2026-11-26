# Vendor Onboarding Agent: notes

## The problem in one line
A Dubai facilities management firm checks supplier applications (trade licence + VAT certificate) by hand against a procurement policy. The agent does the first check in seconds.

Example: Al Noor Cleaning Services sends a licence that expires in 12 days. The agent asks for a renewed licence and quotes the 30 day rule.

## Done means
- A public link
- 20 test vendors checked automatically (target 20/20, minimum 18/20)
- Every run traceable in Langfuse, with cost per run
- I can explain every part in 30 seconds
- Budget: $0, free plans only, no credit card

## Flow, input to output

```mermaid
flowchart TD
    A[Vendor emails trade licence + VAT certificate] --> B[FastAPI webhook receives submission]
    B -->|attachment missing| M[Ask vendor for missing documents]
    B --> P[Mask personal data]
    P --> C[LLM reads PDFs]
    C --> D[Pydantic schema: name, licence no., expiry, TRN]
    D -->|invalid or missing fields| M
    D -->|valid| E[Rule checks: 30+ days left, TRN is exactly 15 digits]
    E --> F[RAG: search procurement policy, return citations]
    F --> G{LangGraph decision}
    G -->|all pass| H[Approve]
    G -->|rule failed or document missing| M
    G -->|unclear or risky| N[Send to human reviewer]
    H --> I[Write to Google Sheet: skip if TRN exists, retry on error]
    M --> O[Reply to vendor quoting the policy rule]
    B -.->|every step is recorded| T[Langfuse trace + cost per run]
```

Three outcomes only: **approve**, **ask for missing or renewed documents**, **send to a human**. There is no "reject".

## Tools, why, and one alternative not picked

| Tool | What it is | Why we chose it | Alternative not picked |
|---|---|---|---|
| Python | The language | Best AI libraries | Node.js |
| FastAPI | Web framework. A webhook is a URL other systems call to hand us data. | Small, fast, auto-made test page | Flask |
| LLM (Gemini free tier) | AI that reads the PDFs and pulls out four fields | Layouts vary, so fixed rules cannot read them | OCR + regex |
| Pydantic | Defines the exact shape of data and rejects bad output | AI output can be messy, this forces clean data | Plain dictionaries |
| Plain Python rule checks | 30+ days left, TRN is exactly 15 digits | Exact rules, code never guesses | Asking the LLM to check |
| RAG | Search the policy, give only relevant parts to the AI, cite them | Citations let a human verify | Pasting the whole policy into every prompt |
| LangGraph | Workflow as steps and branches | Three-way decision is easy to see and explain | Plain if/else |
| Google Sheets API | The vendor list the client already uses | Matches how the client works | SQLite database |
| Langfuse | Records every run's steps, time and AI cost (tracing) | Gives "every run traceable" and cost per run | Print logs |
| Personal data masking | Hide personal data before storing or tracing | Responsible handling of personal data | No masking |
| GitHub Actions | Runs the 20 tests on every code change | Free on public repos | Running tests by hand |
| Docker | Packs the app so it runs the same everywhere | Needed for hosting | Raw Python hosting |
| Render | Free host for the public link | Free web tier, no card (verify at signup) | Railway, Fly.io |
| MCP server (later) | Standard way for AI assistants to use our tool | Later phase | Custom API only |

## Free-tier rules we follow
- Short wait between AI calls (rate limits).
- Cache AI results on disk so tests do not call the AI again when nothing changed.
- Render free service sleeps after about 15 minutes idle, so the first request is slow.
- If any step needs a card or payment: stop and tell the owner first, offer a free option.
