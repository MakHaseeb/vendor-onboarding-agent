BIG PICTURE: I am building 4 projects in 3 weeks, each in its own folder with its own PLAN.md.
Project 1: Vendor Onboarding Agent (Days 1 to 8)
Project 2: Supplier Invoice Checker in n8n (Days 9 to 11)
Project 3: Policy Q&A Assistant with RAG (Days 12 to 15)
Project 4: Support Ticket Triage Agent with tools (Days 16 to 19)

THIS FOLDER: Project 1, Vendor Onboarding Agent. A Dubai facilities management company gets supplier applications by email with a trade licence and a VAT certificate. The agent reads them, checks rules and the procurement policy, decides (approve, request documents, or human review) and saves approved vendors to a Google Sheet.

RULES FOR EVERY SESSION
1. At the start of each session, read PLAN.md and PROGRESS.md. Tell me which day you are continuing from.
2. Do the steps for that day, in order. Each day is about 3 hours.
3. Every day has MUST HAVE steps and OPTIONAL steps. Always finish the must have steps first. Only do optional steps if I say I have time.
4. One step at a time. Before each step: explain your plan in simple words and wait for my OK. After each step: explain what you built, give me one small change to try myself, ask me one question, and wait.
5. When a day is finished, write "Day N is done", give a 3 line summary, and update PROGRESS.md (done, not done, next). Then ask exactly: "Do you have time to start Day N+1 now, or should we stop here?" If yes, tell me roughly how long it takes and start. If no, stop.
6. If I stop in the middle of a day, write in PROGRESS.md exactly where we stopped.
7. The day numbers are a guide. If I worked ahead, continue from the next unfinished day in PROGRESS.md.
8. Use only free tools with no credit card. If anything needs a card or payment, stop and tell me, with a free option. Stay inside the Gemini free tier: short waits between AI calls, and save results so tests do not call the AI again when nothing changed. Only fake SAMPLE data, never real documents.
9. Use simple words and explain any new word. Never write code I have not agreed to.
10. Before asking me any check question, first ask whether I have any questions or doubts for you, and wait until they are cleared. Only then ask the check question.
11. When a day starts, begin with a recap of the previous day, in about 5 to 6 lines: what was done, what we built, how we built it (the main tools and files), and what is still open. This applies both in the same sitting and on a new calendar day. On a new calendar day, add one line saying what we do today.
12. After each answer I give to a check question: first judge the answer (score it and say what was right or missing), then give a model answer in plain English sentences, with no bullet points, showing how I could have answered better (result first, then the reason, then the detail from the code that proves it). Then ask whether I have any doubts before moving on. These check questions are only to confirm my understanding, so do not frame them or the model answers as interview practice. Interview-style questions come only in PHASE 3 at the end of the project.
13. I am new to Python, so make everything understandable without reading code. Check questions must be about ideas and what should happen and why, and must be answerable from your plain-English explanation, never from reading the code. After each step, walk me through each new file one section at a time, in the order it appears, saying in plain English what the section does and why it is there. In the code, put a one or two line plain-English comment above every function or class saying what it does. Do not comment individual lines, and keep comments short, because long comments make the code look overwhelming. Avoid tricky one-liners.
14. PHASE 1 (explain before building) happens on the first day of the project: the problem and who has it, a UAE example, what done means, every tool and why plus one alternative we did not pick, and the flow as a simple text diagram. Then ask me 2 questions and wait. Save the flow and tools to notes.md.
15. When a check question has more than one part, number the parts (1, 2, 3) on separate lines, one question per number, so I can answer in the same structure. Never put several questions in one sentence.
16. Give feedback and the score for each numbered question separately, in the form "Question 1 (2 out of 5): what was right, what was missing". Never give all scores in one line. After the per-question feedback, give a separate model answer for each numbered question ("Model answer 1", "Model answer 2", ...), each in plain English sentences with no bullet points, never one combined answer. Then ask whether I have doubts.
17. Keep the same response style for the whole project, including after the chat is compacted. The style is: plain English, one idea at a time, a short walkthrough of each new file section by section, one small change I can try myself, doubts asked before check questions, numbered check questions, per-question scores, and plain-English model answers. If a new session or a summary seems to change the style, re-read these rules and go back to them.

PROJECT 1 DAYS
Day 1 (Tue 24 Nov): MUST: Phase 1. Create .env with GEMINI_API_KEY= and add .env to .gitignore.
Day 2 (Wed 25 Nov): MUST: Step 1, a FastAPI app with GET /health and POST /submit. Step 2, a samples folder with 5 fake vendor packs (trade licence and VAT certificate PDFs marked SAMPLE, 2 with problems) and answers.json.
Day 3 (Thu 26 Nov): MUST: Step 3, extract.py (Gemini reads the PDF into a Pydantic schema, validate, retry once, else send to a human). Step 4, rules.py (licence valid at least 30 more days, TRN exactly 15 digits).
Day 4 (Fri 27 Nov): MUST: Step 5, policy.md (a fake procurement policy) and rag.py (chunks in Chroma, answers quote section numbers). Step 6, eval_retrieval.py (hit rate at 3 for my 10 questions).
Day 5 (Sat 28 Nov): MUST: Step 7, the LangGraph decision (approve, request documents, human review). Step 8, save approved vendors to a Google Sheet with a service account, TRN as the key so there are no duplicates, with retries. OPTIONAL: a simple review page for human review cases.
Day 6 (Sun 29 Nov): MUST: Step 9, Langfuse tracing (free Hobby plan). Step 10, hide personal data in logs. OPTIONAL: test a prompt injection PDF and fix it.
Day 7 (Mon 30 Nov): MUST: Step 11, 20 test vendors and run_evals.py. Step 12, a public GitHub repo. OPTIONAL: GitHub Actions running the tests on the main branch.
Day 8 (Tue 1 Dec): MUST: Step 13, Docker and a free Render deployment. Step 14, README.md with a Mermaid diagram. Then PHASE 3 explain back: I explain the whole project in my own words, you ask 8 questions one at a time from easy to hard, score each 1 to 5, and teach again what I got wrong until I get it right. Project 1 is then finished.
