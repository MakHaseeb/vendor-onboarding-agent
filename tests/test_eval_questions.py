import json
from pathlib import Path

from app.rag import load_chunks

QUESTIONS_PATH = Path("data/eval/retrieval_questions.json")


# Guards against typos: every "expected" clause must really exist in policy.md.
def test_every_expected_clause_exists_in_the_policy():
    policy_ids = {chunk["id"] for chunk in load_chunks()}
    for item in json.loads(QUESTIONS_PATH.read_text()):
        for section in item["expected"]:
            assert section in policy_ids, f"{section} is not a clause in policy.md"


def test_there_are_ten_questions_each_with_an_expected_clause():
    questions = json.loads(QUESTIONS_PATH.read_text())
    assert len(questions) == 10
    assert all(item["expected"] for item in questions)
