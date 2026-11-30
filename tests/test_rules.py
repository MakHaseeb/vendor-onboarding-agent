import json
from datetime import date, timedelta
from pathlib import Path

from app.rules import check_rules
from app.schema import VendorDocument

TODAY = date(2026, 11, 25)  # fixed "today", same idea as as_of in answers.json
GOOD_TRN = "100234567800003"  # 15 digits


def vendor(days_left=100, trn=GOOD_TRN):
    """A vendor whose licence has `days_left` days left on TODAY."""
    return VendorDocument(
        company_name="Test Vendor LLC",
        licence_number="DED-1",
        licence_expiry=TODAY + timedelta(days=days_left),
        trn=trn,
    )


def codes(result):
    return [p["code"] for p in result["problems"]]


# --- Rule 1: licence validity ---

def test_30_days_left_passes():
    assert check_rules(vendor(days_left=30), TODAY)["passed"] is True


def test_29_days_left_fails():
    result = check_rules(vendor(days_left=29), TODAY)
    assert codes(result) == ["licence_expires_soon"]


def test_31_days_left_passes():
    assert check_rules(vendor(days_left=31), TODAY)["passed"] is True


def test_al_noor_12_days_left_quotes_the_rule():
    result = check_rules(vendor(days_left=12), TODAY)
    assert codes(result) == ["licence_expires_soon"]
    assert "12 days" in result["problems"][0]["message"]
    assert "30 days" in result["problems"][0]["message"]


def test_expired_licence_fails():
    result = check_rules(vendor(days_left=-3), TODAY)
    assert codes(result) == ["licence_expired"]
    assert "3 days ago" in result["problems"][0]["message"]


# --- Rule 2: TRN is exactly 15 digits ---

def test_14_digit_trn_fails():
    assert codes(check_rules(vendor(trn="10056789010003"), TODAY)) == ["trn_invalid"]


def test_16_digit_trn_fails():
    assert codes(check_rules(vendor(trn="1002345678000033"), TODAY)) == ["trn_invalid"]


def test_trn_with_letters_fails():
    assert codes(check_rules(vendor(trn="10023456780000A"), TODAY)) == ["trn_invalid"]


def test_trn_with_spaces_fails():
    assert codes(check_rules(vendor(trn="1002 3456 7800 003"), TODAY)) == ["trn_invalid"]


# --- Both rules run, so every problem is reported ---

def test_two_problems_are_both_reported():
    result = check_rules(vendor(days_left=5, trn="123"), TODAY)
    assert codes(result) == ["licence_expires_soon", "trn_invalid"]


# --- Tie-in: rules agree with the answer key for every readable sample vendor ---

def test_rules_match_answers_json():
    path = Path(__file__).parent.parent / "data/samples/answers.json"
    key = json.loads(path.read_text())
    as_of = date.fromisoformat(key["as_of"])

    for v in key["vendors"]:
        if v["expected_decision"] == "human_review":
            continue  # unreadable documents never reach the rules, a person looks first
        fields = {k: v[k] for k in ("company_name", "licence_number", "licence_expiry", "trn")}
        result = check_rules(VendorDocument(**fields), as_of)
        should_pass = v["expected_decision"] == "approve"
        assert result["passed"] is should_pass, v["id"]
