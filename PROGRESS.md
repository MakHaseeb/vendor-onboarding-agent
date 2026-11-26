# PROGRESS

Current day: Day 2 (Wed 25 Nov), not started. Day 1 is done.

## Done
- Day 1 MUST: Phase 1 (problem, UAE example, what done means, tools, flow, check questions, passed after one retry on Al Noor).
- Day 1: flow diagram and tools table saved in notes.md.
- Day 1: .gitignore lists .env. .env exists with an empty GEMINI_API_KEY=.
- Worked ahead earlier (before PLAN.md existed, recorded honestly): Python 3.12 virtual environment (.venv), requirements.txt (the owner added fastapi), folders app/ tests/ data/, app/schema.py (VendorDocument) and tests/test_schema.py (5 tests, passing). Schema belongs with Day 3 (Step 3).

## Not done
- Gemini key is still empty in .env (checked Wed 25 Nov). Not needed for Day 2. Needed on Day 3 (Step 3). Owner pastes it themselves, never in chat.
- Open check question: the schema ACCEPTS a licence that expires in 12 days. rules.py (Day 3, Step 4) catches it. Owner answered wrongly once; re-ask later.
- Nothing is committed to git yet (git repo exists).
- fastapi is in requirements.txt but not installed yet.

## Day 2 progress
- Step 1 DONE (built, 9 tests passing): app/main.py with GET /health and POST /submit (checks both files are present and non-empty; missing -> decision "request_documents"), tests/test_api.py. requirements.txt now has fastapi, uvicorn, python-multipart, httpx (all installed).
- Step 1 owner check question: answered correctly (optional files so we can send our own message). Owner changed /health to return "Running" as the small exercise; test_health_is_ok now fails until they revert it or update the test.
- Owner reverted /health to "ok"; all 9 tests pass again.
- Step 2 DONE: make_samples.py generates 5 fake packs in data/samples/ (10 SAMPLE PDFs) plus data/samples/answers.json (as_of 2026-11-25, expected_decision per vendor). 2 approve, 3 request_documents (Al Noor 12 days left, Emirates Secure 14-digit TRN, Palm Grove expired 3 days ago). Added fpdf2 to requirements.txt. Owner chose 3 problem packs instead of 2.
- Step 2 owner check question (why fixed as_of date): answered vaguely, scored 3/5, re-taught: without a fixed date a pack that is valid today would expire later and the test would fail with no code change.
- Owner's small exercise: changed Gulf Shine licence_expiry to 2026-12-10 in make_samples.py (15 days left) but expected_decision is still "approve". Answer key disagrees with the rule until they set it to request_documents or revert. Check before Day 3 and regenerate with make_samples.py.

## Day 2 is done
Both MUST steps (FastAPI app, sample packs and answers.json) are built and verified.

## Day 3 progress (started same sitting as Day 2, owner said yes)
- Gulf Shine answer key fixed (expiry back to 2027-06-30, approve). PLAN.md rule 11 now asks for a 5 to 6 line recap at the start of each day.
- Card check passed: key works on the free tier with no card prompt. Model gemini-3.5-flash-lite (2.5 models are closed to new users; gemini-3.8-flash gave a temporary 503). Model name is in one setting: GEMINI_MODEL in .env, default in app/extract.py.
- Step 3 DONE: app/extract.py (Gemini reads both PDFs, strict Pydantic validation, retry once, else human_review, 5 s wait between real calls, disk cache in .cache/extract, document text treated as data not instructions), tests/test_extract.py (6 tests with a fake AI), check_extract.py (real AI on the 5 samples). Result: 5 of 5 vendors correct; second run came from cache. 15 tests passing. Added google-genai and python-dotenv to requirements.txt.
- Step 3 owner check: first try 3/5 (missed what is returned, why no guessing, failed answers not cached). Re-taught. Second try correct: returns human_review, failed answers are not cached so the vendor is not stuck forever. Passed.
- Step 4 DONE: app/rules.py (check_rules(vendor, today): licence valid at least 30 more days, split into licence_expired and licence_expires_soon; TRN exactly 15 digits with a strict regex; both rules always run; today is passed in) and tests/test_rules.py (11 tests: 29/30/31 day boundary, Al Noor 12 days, expired, TRN 14/16/letters/spaces, two problems, and a tie-in test against answers.json). 26 tests passing in total.
- Step 4 owner check: question 1 correct, question 3 mostly correct, question 2 re-taught then answered correctly (5/5). No doubts left.
- Owner exercise (MIN_DAYS 45) run: 3 tests failed as expected, reverted to 30, 26 tests pass. Note: test_rules_match_answers_json does not fail at 45 because the good vendors have 110+ days left.
- PLAN.md rules added this session: 10 ask for doubts before a check question; 11 recap of 5 to 6 lines at the start of each day; 12 judge answer, plain-English model answer, then ask for doubts (questions are for understanding, interview questions only in Phase 3).

## Day 3 is done
Both MUST steps (Step 3 extract.py, Step 4 rules.py) are built, tested and checked.

## Where we stopped
End of Day 3. Owner is deciding whether to start Day 4 now.

## Still open
- Nothing is committed to git yet (all files untracked).
- fpdf2, google-genai, python-dotenv are installed in .venv and listed in requirements.txt.
- The earlier schema question (schema accepts a 12-day licence, rules.py rejects it) is now covered by Step 4 and tests; no need to re-ask.

## Still open
- Gemini key in .env (needed for Day 3 Step 3).
- Re-ask the schema question: schema ACCEPTS a 12-day licence, rules.py rejects it.
- Fix or revert the Gulf Shine exercise change, then run .venv/bin/python make_samples.py.
- Nothing committed to git yet.

## Next
- Day 2 MUST: Step 1 FastAPI app with GET /health and POST /submit. Step 2 samples folder with 5 fake vendor packs (PDFs marked SAMPLE, 2 with problems) and answers.json.
