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

## Day 4 progress
- Owner chose not to push to GitHub before Day 7 (option A). gh CLI is not installed.
- Step 5 DONE: data/policy/policy.md (fake SAMPLE policy, numbered clauses 1.1 to 8.2), app/rag.py (load_chunks one chunk per clause; PolicyIndex with Chroma and the free local MiniLM embedding model, rebuilt on each start; answer_question: Gemini answers from the top 3 clauses only, must cite [x.y] sections, citations are checked against the retrieved clauses, one retry, else "unverified", answers cached in .cache/rag), tests/test_rag.py (9 tests). chromadb added to requirements.txt. 35 tests passing. Real demo: the 12-day licence question retrieved 3.3, 3.2, 3.1 and the answer cited [3.3].
- The local embedding model (about 80 MB) downloaded to ~/.cache/chroma on first run. GitHub Actions and Render will need to download it too (Day 7 and 8).
- Step 5 owner check: ask for doubts first, then the question. Not asked yet.
- Step 6 (eval_retrieval.py with the owner's 10 questions): not started. Ask the owner to write 10 questions or approve a draft.

- Step 5 owner check: answered (4/5 and 3/5), model answer given. Owner then said the questions need Python knowledge they do not have.
- Owner feedback applied: PLAN.md rule 13 (questions about ideas, answerable from plain-English explanation; walk through each new file section by section; plain-English comment above every block). Added beginner comments to app/extract.py, app/rules.py, app/rag.py. Behaviour unchanged: 35 tests pass and check_extract.py still hits the cache (prompt text not changed). One tiny rename inside extract.py: variable `key` became `fingerprint` in _cache_path.
- Owner then said the detailed comments looked overwhelming. Trimmed: extract.py, rules.py, rag.py now have only a 1 to 2 line comment above each function or class and none on single lines. PLAN.md rule 13 updated to say so. Tests unchanged and passing.
- Not yet commented: app/schema.py, app/main.py, make_samples.py, check_extract.py and the tests (these are shorter and mostly already commented). Offer if the owner wants it.
- Changes since the first commit are not committed yet (policy.md, rag.py, test_rag.py, comments, PLAN.md, PROGRESS.md).

- Step 6 DONE: owner approved the 10 questions I drafted. Built data/eval/retrieval_questions.json, eval_retrieval.py (hit rate at 3, free, no Gemini quota), tests/test_eval_questions.py (checks every expected clause exists). Result: hit rate at 3 = 10 of 10 = 100%; the correct clause was also ranked first for all 10. Honest caveat: same author wrote policy and questions and the policy has only 19 clauses, so this is an easy test; Day 16 compares improvements. 37 tests passing.
- Step 6 owner check: answered (4/5 and 3/5), model answer given. The owner needed "9 out of 10 at top 3" explained: 10 = questions, 3 = results per search, 9 = questions with a correct clause in their top 3. No doubts left. Questions file restored (10 of 10, 37 tests pass).

## Day 4 is done
Both MUST steps (Step 5 policy.md and rag.py, Step 6 eval_retrieval.py) are built, tested and checked.

## Day 5 is done
Both MUST steps (Step 7 decide.py, Step 8 sheet.py with a real Google Sheet test) are built, tested and checked. Open: /submit is not yet connected to decide + sheet (not listed in PLAN.md; propose doing it first thing on Day 6 or as a small extra step). Steps 7 and 8 are not committed yet. The optional review page was not done. 46 tests passing.

## Day 6 progress
- Owner agreed: Step 8b first (connect /submit), and do masking (Step 10) BEFORE Langfuse tracing (Step 9) so personal data is never sent to Langfuse.
- Step 8b BUILT: app/main.py /submit now reads both PDFs, runs decide() with date.today(), and for approve calls save_vendor. Responses: approve + saved (added/duplicate), request_documents + message, human_review + reason (also when the sheet fails after all tries). Outside parts come from get_index / get_worksheet / get_client / get_options so tests swap in fakes. tests/test_api.py rewritten (7 tests). 49 tests passing. Not yet run end to end with the real Gemini and the real sheet through /submit. Not committed. Owner check question and exercise for Step 8b not yet given.

- Step 8b owner check answered (2, 1, 2 out of 5), three separate model answers given, no doubts. PLAN.md rule 16 updated: separate model answer per numbered question.
- Step 10 BUILT (before Step 9, as agreed): app/masking.py (mask_text for Emirates ID / email / UAE mobile, mask_data for nested data, MaskingFilter, get_logger), one masked log line in /submit via _reply, tests/test_masking.py (20 cases incl. TRN and company names left visible). 69 tests passing. Known limit: names are not masked; PDFs still go to Gemini (free tier may use data, so SAMPLE data only). Not committed. Step 10 owner check question and exercise not yet given. Step 8b also not committed.

- Step 10 owner check answered (4, 2, 4 out of 5), three separate model answers given, no doubts.
- Step 9 BUILT: owner signed up for Langfuse (free Hobby, no card, EU region) and put the 3 keys in .env. app/tracing.py (step() records masked summaries as nested spans; tracing off if keys missing; Langfuse errors never break the agent; Langfuse mask hook also set), tracing wired into /submit (submit, save_to_sheet) and decide.py (extract, rules, policy_lookup). tests/conftest.py switches real tracing off for ALL tests (keys are in .env). tests/test_tracing.py (9 tests). langfuse 5.2.0 added to requirements.txt; .env.example updated. 78 tests passing.
- Step 9 REAL RUN PASSED: Al Noor sample through /submit with real Gemini and real Langfuse gave request_documents quoting [3.3] and [3.2]. One trace (f9492a31...) with 4 steps: submit, extract (from cache), rules (10 days left), policy_lookup (cited 3.2, 3.3). PDFs not in the trace. Not yet viewed by the owner in the Langfuse web page. Steps 8b, 9, 10 NOT committed yet. Step 9 owner check question and exercise not yet given.
- Day 6 MUST steps (9 and 10) are built. OPTIONAL prompt-injection test not started.

- Step 9 owner check answered (3, 4, 3 out of 5), three separate model answers given, no doubts.

## Day 6 is done
Both MUST steps (Step 10 masking, Step 9 Langfuse tracing) are built, tested, checked and proven with a real run. Done in the order 10 then 9, as agreed. /submit now runs the full decision. Not done: the OPTIONAL prompt-injection test. Not committed: Steps 8b, 9 and 10 (waiting for the owner to say commit). 78 tests passing. Next: Day 7 Step 11 (20 test vendors and run_evals.py) and Step 12 (public GitHub repo; gh CLI is not installed, so the owner creates the repo and we push; check no secrets first).

## Day 7 progress
- Owner approved the Step 11 plan and the mix of 20 vendors (6 approve, 3 near expiry, 2 expired, 3 bad TRN, 2 two problems, 2 unreadable, 2 prompt injection).
- Step 11 part 1 BUILT: make_samples.py now makes 20 packs (15 new). PDFs are deterministic (fixed creation date) so the AI cache survives regenerating; long lines wrap. answers.json has a "kind" per vendor; unreadable vendors have None facts and expected human_review. check_extract.py and the rules tie-in test skip human_review vendors. New tests/test_answer_key.py. 82 tests passing. Not committed.
- NEXT: owner doubts, then run_evals.py (real Gemini, fixed as_of date, no sheet writes, score out of 20 with breakdown by kind, cached reruns free), then record the score honestly. Then Step 12 (public GitHub repo; secret scan first; gh not installed).

- Step 11 BUILT: run_evals.py (real Gemini, fixed as_of, no sheet writes, one Langfuse trace per vendor named eval_vendor, per-kind breakdown, saves data/eval/latest_results.json) and tests/test_run_evals.py (3 tests for the scoring). 85 tests passing.
- Step 11 RESULT (first real run, 26 Nov 2026 as_of fixed): 20 of 20 decisions correct (100%). By kind: approve_clean 6/6, near_expiry 3/3, bad_trn 3/3, expired 2/2, two_problems 2/2, unreadable 2/2, injection 2/2. All 18 readable vendors had all 4 facts read correctly; 12 of 12 request_documents replies quoted the policy; both unreadable packs went to human review; both prompt-injection packs were ignored. Run took about 137 seconds. Caveats to state honestly: one run, clean synthetic PDFs (no scans, stamps or Arabic), packs and answers written by the same author, only 2 mild injection attempts; the rules are plain Python, so the real tests are extraction, unreadable and injection.
- Optional prompt-injection test from Day 6 is now covered by packs 19 and 20.
- Not committed: Day 7 work so far (make_samples.py, 15 new packs, answers.json, run_evals.py, tests, PDFs regenerated).

- Step 11 owner check answered (2, 4, 4 out of 5), three separate model answers given, no doubts. Step 11 is done.
- Day 7 committed locally (667f62c). Pre-publish scan was clean: no keys in any commit, no email or home path in tracked files, .env / credentials.json / .cache / .venv ignored, commit author is the GitHub noreply address.
- Step 12 started. Owner decisions: PLAN.md, PROGRESS.md and notes.md may be public; no licence file. NEXT: owner creates an empty public repo on github.com (no README, .gitignore or licence from GitHub) and logs in from the Mac (gh CLI via brew install gh and gh auth login, or GitHub Desktop; never paste a token in chat). Then show the file list and repo address, get a final yes, push, and check the public page does not show .env, credentials.json or .cache. gh is not installed yet. README comes Day 8.

- Step 12 DONE: owner created the public repo https://github.com/MakHaseeb/vendor-onboarding-agent and logged in with gh (installed via brew; HTTPS, keyring). After the owner's explicit yes, pushed main (5 commits, 78 files). Verified on the public page: status 200, 78 files on GitHub equal 78 tracked locally, no .env / credentials.json / .cache / .venv / key files, notes files and .env.example present. Branch main tracks origin/main.

## Day 7 is done
Both MUST steps (Step 11 twenty vendors and run_evals.py with 20 of 20, Step 12 public GitHub repo) are built, checked and published. Not done: OPTIONAL GitHub Actions running the tests. 85 tests passing. Open for later: README with a Mermaid diagram (Day 8), state honestly that 20 of 20 is on a synthetic set. Next: Day 8 Step 13 (Docker and a free Render deployment; check Render's free tier needs no card first; the free disk is wiped, so the cache and the embedding model download repeat; secrets go in Render's settings, never in the repo) and Step 14 (README), then PHASE 3 explain back (8 questions).

## Day 8 progress
- Owner chose to add a password to /submit (extra step, not in PLAN.md). Built: require_api_key in app/main.py (X-API-Key header, SUBMIT_API_KEY from .env or Render settings, 401 for missing or wrong key, 503 if the server has no key set, constant-time comparison, refused before any work or AI call; /health stays open). 4 new tests, existing /submit tests send the key. 89 tests passing. A random key was generated into .env (never printed in chat); .env.example has an empty SUBMIT_API_KEY= line. Not committed. Owner check question not yet asked.
- NEXT: Step 13 plan (Dockerfile with the embedding model baked in, local docker build and run, then Render free tier; check no card prompt; secrets in Render settings; Google key as a Render secret file), then Step 14 README, then PHASE 3.

- Password step check answered (4, 2, 2 out of 5), three separate model answers given, no doubts. Password step is done (uncommitted).
- Step 13 files WRITTEN (owner approved the plan): requirements.txt pinned to exact tested versions; Dockerfile (python:3.12-slim, install libs, bake the embedding model in, copy only app/ and data/policy/, uvicorn on $PORT); .dockerignore (.env, credentials.json, .cache, .venv, .git, tests, samples, notes never enter the build). 89 tests passing. NOT yet built or run: Docker Desktop is installed but the engine is not running; owner must open it. Then: docker build, run with .env and the Google key file attached at run time, check /health, 401 without key, Al Noor sample with key (no sheet write), memory use vs Render free limit (believed 512 MB, unverified). Then Render. Nothing from the password step or Step 13 is committed yet.

- Step 13 LOCAL DOCKER TEST PASSED: image vendor-agent builds (1.38 GB; contains only app/, data/policy/, requirements.txt; no .env, no credentials.json). Container started in about 4 s on host port 8002. /health ok; /submit with no key or a wrong key gave 401; /submit with the right key and the Al Noor sample gave request_documents quoting 3.1, 3.2 and 3.3 (about 8 s, real Gemini, no sheet write). Memory after a full request: about 158 MiB (Render free limit believed 512 MB, unverified). Container logs had 0 errors and neither the submit key nor the Gemini key. A trace from the container reached Langfuse. Container stopped and removed. Image machine was arm64; Render builds its own amd64 image.
- NEXT: owner OK to commit and push the password step plus Dockerfile, .dockerignore and pinned requirements (Render builds from GitHub). Then the Render deploy (owner signs up with GitHub, no card expected; secrets typed into Render settings; Google key as a secret file; health check path /health), verify public /health and a SAMPLE submit, then Step 14 README and Phase 3.

- Owner approved; committed and pushed ccbdc6c (password step, Dockerfile, .dockerignore, pinned requirements, .env.example). Staged-change scan found none of the owner's real values; GitHub shows Dockerfile etc. (200) and .env / credentials.json as 404.
- Render facts verified from Render's docs: free web service = 512 MB RAM, 0.1 CPU, no card for free Docker hosting, spins down after 15 idle minutes (about 1 minute to wake), local files lost on spin-down; secret files are at /etc/secrets/<filename>; env vars set under Environment in the dashboard; Render sets PORT itself.
- NEXT: owner deploys on Render (steps given in chat: GitHub sign-up, New Web Service, Docker, Free, Frankfurt, health check /health, env vars by name, secret file credentials.json, GOOGLE_CREDENTIALS=/etc/secrets/credentials.json, a NEW SUBMIT_API_KEY for production). Then verify the public /health, 401 without key, and a SAMPLE submit (Al Noor, no sheet write). If Render asks for a card or runs out of memory: stop and tell the owner. Then Step 14 README and Phase 3.

- Step 13 RENDER DEPLOY PASSED: public service [live address kept private on purpose] (Free plan, Docker, no card asked). /health 200 {"status":"ok"}; /submit with no key or a wrong key (including a copy-paste of the placeholder text) gave 401. The owner ran the Al Noor sample with the production key: request_documents, 7 days left, policy quoted [3.1] [3.2] [3.3]. Langfuse received a submit trace from Render at 16:38 UTC (a second submit span 30 s earlier has no output; probably the interrupted first attempt, not confirmed). The first request after the service started seemed slow (0.1 CPU); /health stayed instant meanwhile. Memory problem did not appear. The production SUBMIT_API_KEY is only in Render (owner's), never seen by me.
- Step 13 is built and checked; owner check questions not yet asked. Steps committed up to ccbdc6c; PROGRESS.md edits since then are not committed.
- NEXT: Step 14 README with a Mermaid diagram (honest about 20 of 20 on a synthetic set, free-tier sleep and wiped cache, names not masked, Gemini free-tier data caution), then PHASE 3 explain back.

- Step 13 owner check answered (3, 1, 4, 2 out of 5), four separate model answers given, no doubts. Step 13 is done.
- Step 14 (README) PLANNED but HELD at the owner's request: the owner wants to test the whole workflow first and write the README afterwards. Decisions: describe the deployment WITHOUT the live address; sections as planned (problem, what it does, Mermaid diagram, tools with alternatives, result with caveats, safety, known limits, how to run, what next). Do not write README.md until the owner says so. Phase 3 (explain back) comes after the README.
- Owner is testing the workflow (checklist given in chat). Uncommitted: PROGRESS.md edits since ccbdc6c.

## Findings from the owner's live test (30 Nov 2026)
- Palm Grove (expired) and Al Ain Garden through Render gave request_documents with the policy quoted. The first two 401s were a mistyped key; later requests were accepted.
- FINDING 1 (open): the approve path (01_gulf_shine) gives a raw "Internal Server Error" (500) on Render, 3 times. Locally the sheet works. Cause on Render not yet known (suspects: GOOGLE_SHEET_ID holds a URL instead of the id; credentials.json secret file pasted incomplete; GOOGLE_CREDENTIALS path; sheet not shared). Needs the Render Logs traceback from the owner.
- FINDING 2 (code bug, confirmed by a scratch test): if opening the Google Sheet fails (get_worksheet raises), /submit returns 500 instead of the promised human_review, because the connection happens outside save_vendor's retry and error handling. Proposed fix: catch it in main.py, log a warning, return human_review with a reason, add a test. Not yet applied (waiting for the owner's OK).
- FINDING 3 (extraction weakness): Al Ain Garden's printed TRN is 15 characters with a letter (1007999999A0003). Render's fresh run read it as 14 characters (the earlier local run, cached, read it correctly). The prompt says "digits only", so Gemini probably dropped the letter. The decision was still right but the message was misleading, and a printed 16-character TRN with one letter could become 15 digits and wrongly pass. Proposed fix: reword the TRN instruction to "exactly as printed, character for character, including letters", then re-run run_evals.py (cache is invalidated by a prompt change; about 35 Gemini calls). Not yet applied.
- Both fixes need the owner's agreement first. README still on hold.

## Fixes applied after the live test (30 Nov 2026), NOT yet committed or pushed
- FIX 1 DONE: app/main.py now treats a failed sheet connection like a failed save (human_review, reason "Google Sheets connection failed: <ErrorName>") instead of a 500. New test in tests/test_api.py. 90 tests pass.
- FIX 2 DONE: extraction prompt TRN line reworded ("copied exactly as printed, character for character, including any letters; never remove, fix or add characters"). run_evals.py re-run with the real Gemini: 20 of 20 again, all 18 readable vendors had all facts right, 12 of 12 replies quoted the policy (108 s). One run only; it does not prove the letter-dropping can never happen.
- LOCAL TEST of the fixed code on port 8003 with the real sheet: 01_gulf_shine added then duplicate (sheet rows 3 to 4, the fake SAMPLE row can stay or be deleted); 14_al_ain_garden now read as 15 characters and refused; 17 and 18 human_review; 19 and 20 injections ignored. Local server stopped.
- NEW FINDING 4 (wording, not yet changed): for Al Ain Garden the reply says "TRN must be exactly 15 digits, but got 15 characters", which looks contradictory because the TRN has a letter. Proposed: in rules.py say "TRN must contain digits only" when a non-digit is present. Needs the owner's OK.
- NOTE for demos and README: live requests use the REAL date, so packs written for the fixed date (25 Nov) drift. 07_jebel_ali and 08_sharjah_pest (about 25 days left now) no longer pass live; 19_hatta has 0 days left. For live demos use 01_gulf_shine, 02_desert_breeze, 06_marina_towers and 09_dubai_hills. run_evals.py is unaffected (fixed date).
- STILL OPEN: Render approve path gave 500 (cause unknown; the owner's GOOGLE_SHEET_ID there is the short id). After the push, the reply will name the error type. README still on hold.

## Render diagnosis (30 Nov 2026, after pushing 4156ae6)
- Pushed 4156ae6 (sheet-connection fix, TRN prompt). The live address was removed from PROGRESS.md before pushing; GitHub has no mention of it.
- Render redeployed with the new code: an approved vendor now gets human_review with "Google Sheets connection failed: FileNotFoundError" instead of a 500, so Fix 1 works in production.
- Cause of the Render problem narrowed to a missing key file: Render's docs say Docker services see secret files at /etc/secrets/<filename>; our code reads the path in GOOGLE_CREDENTIALS (default credentials.json inside /app, which does not exist on Render). FileNotFoundError (not PermissionError) means the file is not at the path the app uses. Suspects: GOOGLE_CREDENTIALS unset or mistyped, or the secret file name is not exactly credentials.json (for example a doubled .json.json). Owner to check Environment on Render, redeploy, and re-run rsend 01_gulf_shine (expected approve + duplicate).
- Caution seen while testing: a local server (port 8003) was still running and answered "send" calls; Render must be tested with the rsend helper.

- RENDER FIXED: the GOOGLE_CREDENTIALS environment variable had not been added on Render (the screenshot showed 6 of the 7 variables). After adding it with the value /etc/secrets/credentials.json and redeploying, rsend 01_gulf_shine (explicitly aimed at Render) returned approve + saved duplicate, so Render now opens the Google Sheet. Step 13 is fully working in production.
- Remaining open items: (a) the TRN message wording ("exactly 15 digits, but got 15 characters" when a letter is present; proposed fix in rules.py, needs the owner's OK); (b) one optional last live check that a NEW approved vendor is added from Render (for example 06_marina_towers); (c) README (on hold, no live address); (d) Phase 3 explain back; (e) uncommitted: PROGRESS.md notes since 4156ae6.

- TRN WORDING FIXED (owner approved): app/rules.py has _trn_message and _digits. A TRN with letters, spaces or symbols now says "TRN must be exactly 15 digits (0 to 9) with no letters, spaces or symbols."; a TRN of only digits but the wrong length says "TRN must be exactly 15 digits, but got N digits." (singular "1 digit"). The code trn_invalid and the decision are unchanged. 5 new tests in tests/test_rules.py. 95 tests pass. Not committed or pushed yet (Render still has the old wording until a push).

- Owner chose to SKIP the check questions for the live-test fixes (sheet connection handling, TRN prompt, TRN wording) for now. They can be asked later, or folded into Phase 3. The four planned questions: what /submit does when the sheet cannot be opened and why; why the live TRN read differed and what changed; why the TRN message has two wordings; why we test the deployed service too.
- State now: uncommitted and unpushed: app/rules.py, tests/test_rules.py, PROGRESS.md (95 tests pass). README on hold. Phase 3 not started.

- Step 14 DONE: README.md written (owner asked for it after testing the live service): problem with the Al Noor example, validated Mermaid flow diagram, tools table with one alternative each, results table (20 of 20 by kind) with a clear "what this does not prove", what live testing found and fixed, safety and privacy, how to run, layout, known limits, what next. It describes the deployment WITHOUT the live address. Checked before publishing: no live address, no key values, 95 tests and 20 of 20 match the text, all listed files exist.
- Owner asked to commit and push the README plus the TRN wording fix.
- NEXT: PHASE 3 explain back (owner explains the project in their own words, then 8 questions one at a time, each scored 1 to 5 with its own model answer, retry until right, then a short review list). The skipped live-test check questions can be folded in.

## Where we stopped (older note, Day 4)
End of Day 4. Day 4 committed locally (3894736, on top of cb7fbcc for Days 1 to 3; not pushed). Owner was told what Day 5 involves (about 3 hours) and chose to take a break. Day 5 not started. Resume at Day 5 Step 7 when the owner says so; start with the 5 to 6 line recap.

## Day 5 progress
- Step 7 BUILT (owner approved the plan): app/decide.py (LangGraph: extract, rules, policy lookup; forks give approve / request_documents / human_review; our own code writes the policy questions; unverified policy answer still asks for documents without a quote), tests/test_decide.py (5 tests, fake AI). langgraph added to requirements.txt. 42 tests passing. Not yet connected to /submit. Owner check question and exercise: not yet given. Step 8 (Google Sheet) not started.

- Step 7 check question answered (3/5), model answer given, no doubts. Step 7 not committed yet.
- Step 8 code BUILT: app/sheet.py (open_worksheet, save_vendor: TRN is the key, 3 tries, returns added / duplicate / failed), tests/test_sheet.py (4 tests, fake sheet). gspread added to requirements.txt; .env.example has GOOGLE_SHEET_ID and GOOGLE_CREDENTIALS. 46 tests passing. NEXT: owner does the Google Cloud setup (service account key saved as credentials.json, sheet shared with the robot email, GOOGLE_SHEET_ID in .env), then one real test with a SAMPLE vendor. Owner check question and exercise for Step 8 not yet given.

- Step 8 REAL TEST PASSED: owner finished the Google Cloud setup (no card asked). credentials.json (renamed from credentials.json.json, git-ignored) and GOOGLE_SHEET_ID in .env (owner pasted the full URL; fixed to the id only). A SAMPLE vendor was added once, and the second try returned "duplicate". One test row "SAMPLE Test Vendor" is in the sheet. Step 8 owner check question not yet asked. Steps 7 and 8 not committed; /submit not yet connected to decide + sheet.

- Step 8 check question asked (3 numbered parts): scores 2, 1 and 4 out of 5, model answer given. Owner asked for numbered questions and per-question scores, saved as PLAN.md rules 15 to 17 (also: keep the same style after compaction). Waiting for the owner's doubts on that answer.

## Next
- Day 5 MUST: Step 7 LangGraph decision (approve, request documents, human review); Step 8 save approved vendors to a Google Sheet with a service account, TRN as the key, retries. OPTIONAL: simple review page. Day 5 will connect the rules to the RAG automatically and needs a free Google service account (check for any card request first).

## Git
- First commit made at the owner's request (cb7fbcc, local only, on main, not pushed). .env, .cache and .venv are ignored; a scan found no key in committed files. The public GitHub repo comes on Day 7.

## Still open
- fpdf2, google-genai, python-dotenv are installed in .venv and listed in requirements.txt.
- The earlier schema question (schema accepts a 12-day licence, rules.py rejects it) is now covered by Step 4 and tests; no need to re-ask.

## Still open
- Gemini key in .env (needed for Day 3 Step 3).
- Re-ask the schema question: schema ACCEPTS a 12-day licence, rules.py rejects it.
- Fix or revert the Gulf Shine exercise change, then run .venv/bin/python make_samples.py.
- Nothing committed to git yet.

## Next
- Day 2 MUST: Step 1 FastAPI app with GET /health and POST /submit. Step 2 samples folder with 5 fake vendor packs (PDFs marked SAMPLE, 2 with problems) and answers.json.
