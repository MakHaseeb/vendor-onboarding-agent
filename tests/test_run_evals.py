"""Tests for the scoring part of run_evals.py. No AI is used."""
from run_evals import summarise


def result(kind, correct):
    return {"kind": kind, "correct": correct}


def test_overall_score_counts_correct_results():
    summary = summarise([result("a", True), result("a", False), result("b", True)])
    assert summary["correct"] == 2
    assert summary["total"] == 3


def test_score_is_also_split_by_kind():
    summary = summarise([result("approve_clean", True), result("approve_clean", True),
                         result("injection", True), result("injection", False)])
    assert summary["by_kind"] == {"approve_clean": {"correct": 2, "total": 2},
                                  "injection": {"correct": 1, "total": 2}}


def test_no_results_gives_a_zero_score():
    assert summarise([]) == {"correct": 0, "total": 0, "by_kind": {}}
