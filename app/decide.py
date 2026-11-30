# Step 7: connects extraction, rules and the policy search into one decision.
# The flow is a LangGraph: boxes (nodes) joined by arrows, with forks after some boxes.
# Three outcomes only: approve, request_documents, human_review.
from datetime import date
from pathlib import Path
from typing import Optional, TypedDict

from langgraph.graph import END, START, StateGraph

from app.extract import CACHE_DIR, WAIT_SECONDS, extract_vendor
from app.rag import ANSWER_CACHE_DIR, PolicyIndex, answer_question
from app.rules import check_rules
from app.tracing import step


# The notebook that every box reads from and writes to as the vendor moves along.
class State(TypedDict, total=False):
    licence_pdf: bytes
    vat_pdf: bytes
    vendor: object
    problems: list
    decision: str
    reason: str
    message: str


# Turns one failed rule into a plain question for the policy search.
# Our own code writes the question, never the AI, so it cannot be steered by a PDF.
def _question_for(problem: dict) -> str:
    if problem["code"] == "licence_expired":
        return "A supplier's trade licence has already expired. What does the policy say?"
    if problem["code"] == "licence_expires_soon":
        return f"A supplier's trade licence has little validity left. {problem['message']} Can we accept it?"
    return "A supplier's tax registration number (TRN) is not 15 digits. What do we ask for?"


# Builds the flowchart. The AI client, the policy index and the cache folders
# are passed in, so tests can swap in a fake AI.
def build_graph(index: PolicyIndex, today: date, client, extract_cache: Path,
                rag_cache: Path, wait: float):

    # Box 1: reads the two PDFs. If that fails, a human takes over.
    def extract_box(state: State) -> State:
        with step("extract") as record:
            result = extract_vendor(state["licence_pdf"], state["vat_pdf"], client=client,
                                    cache_dir=extract_cache, wait=wait)
            record.set({"status": result["status"], "from_cache": result.get("from_cache"),
                        "reason": result.get("reason")})
        if result["status"] != "ok":
            return {"decision": "human_review", "reason": result["reason"]}
        return {"vendor": result["vendor"]}

    # Box 2: runs the exact rule checks (30 days, 15-digit TRN).
    def rules_box(state: State) -> State:
        with step("rules") as record:
            result = check_rules(state["vendor"], today)
            record.set({"passed": result["passed"], "days_left": result["days_left"],
                        "problems": [problem["code"] for problem in result["problems"]]})
        if result["passed"]:
            return {"decision": "approve", "problems": []}
        return {"problems": result["problems"]}

    # Box 3: for each failed rule, finds the policy clause and writes the vendor's reply.
    def policy_box(state: State) -> State:
        lines = ["We cannot approve your application yet:"]
        cited, unverified = [], 0
        with step("policy_lookup", problems=[p["code"] for p in state["problems"]]) as record:
            for problem in state["problems"]:
                line = f"- {problem['message']}"
                answer = answer_question(_question_for(problem), index, client=client,
                                         cache_dir=rag_cache, wait=wait)
                # Only quote the policy when the answer passed the citation check
                if answer["status"] == "ok" and answer["sections"]:
                    line += f"\n  Policy: {answer['answer']}"
                    cited.extend(answer["sections"])
                elif answer["status"] != "ok":
                    unverified += 1
                lines.append(line)
            record.set({"cited_sections": cited, "unverified_answers": unverified})
        lines.append("Please send corrected documents.")
        return {"decision": "request_documents", "message": "\n".join(lines)}

    # Fork after box 1: stop if a human is needed, else carry on to the rules.
    def after_extract(state: State) -> str:
        return END if state.get("decision") else "rules"

    # Fork after box 2: approved vendors stop here, others go to the policy lookup.
    def after_rules(state: State) -> str:
        return END if state.get("decision") else "policy"

    graph = StateGraph(State)
    graph.add_node("extract", extract_box)
    graph.add_node("rules", rules_box)
    graph.add_node("policy", policy_box)
    graph.add_edge(START, "extract")
    graph.add_conditional_edges("extract", after_extract)
    graph.add_conditional_edges("rules", after_rules)
    graph.add_edge("policy", END)
    return graph.compile()


# The main function. Gives it the two PDFs, gets back the decision, a reason or
# message, and the vendor's facts (when they could be read).
def decide(
    licence_pdf: bytes,
    vat_pdf: bytes,
    today: date,
    index: PolicyIndex,
    client=None,
    extract_cache: Path = CACHE_DIR,
    rag_cache: Path = ANSWER_CACHE_DIR,
    wait: float = WAIT_SECONDS,
) -> dict:
    if client is None:
        from google import genai
        client = genai.Client()

    graph = build_graph(index, today, client, extract_cache, rag_cache, wait)
    final = graph.invoke({"licence_pdf": licence_pdf, "vat_pdf": vat_pdf})
    return {
        "decision": final["decision"],
        "vendor": final.get("vendor"),
        "message": final.get("message"),
        "reason": final.get("reason"),
    }
