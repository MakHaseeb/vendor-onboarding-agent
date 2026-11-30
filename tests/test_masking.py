"""Tests for masking.py. All personal data below is made up. No AI is used."""
import logging
from datetime import date

import pytest

from app.masking import get_logger, mask_data, mask_text


# --- personal data must disappear ---

@pytest.mark.parametrize("text", [
    "784-1990-1234567-1",
    "784 1990 1234567 1",
    "784199012345671",
    "Owner ID 784-2001-7654321-9 on file",
])
def test_emirates_id_is_masked(text):
    masked = mask_text(text)
    assert "[EMIRATES_ID]" in masked
    assert "1234567" not in masked and "7654321" not in masked


def test_email_is_masked():
    assert mask_text("Contact owner.name@example.ae today") == "Contact [EMAIL] today"


@pytest.mark.parametrize("phone", [
    "+971 50 123 4567",
    "+971501234567",
    "050 123 4567",
    "0501234567",
    "00971501234567",
    "055-123-4567",
])
def test_uae_mobile_number_is_masked(phone):
    assert mask_text(f"Call {phone} now") == "Call [PHONE] now"


def test_several_items_in_one_text_are_all_masked():
    text = "ID 784-1990-1234567-1, mail a@b.com, mobile 050 123 4567"
    assert mask_text(text) == "ID [EMIRATES_ID], mail [EMAIL], mobile [PHONE]"


# --- business data must stay visible ---

@pytest.mark.parametrize("text", [
    "TRN 100456789000003",
    "Al Noor Cleaning Services",
    "Licence DED-100203",
    "Expires 2027-06-30",
    "Licence expires in 12 days. Policy requires at least 30 days.",
    "784123456789012",  # 15 digits starting 784 but no birth year: not an Emirates ID
])
def test_business_data_is_left_alone(text):
    assert mask_text(text) == text


# --- whole dictionaries and the logger ---

def test_mask_data_cleans_nested_data_and_keeps_other_values():
    data = {
        "reason": "owner mobile 050 123 4567",
        "items": [{"email": "x@y.com"}, "fine"],
        "expiry": date(2027, 6, 30),
        "days": 12,
        "nothing": None,
    }
    assert mask_data(data) == {
        "reason": "owner mobile [PHONE]",
        "items": [{"email": "[EMAIL]"}, "fine"],
        "expiry": date(2027, 6, 30),
        "days": 12,
        "nothing": None,
    }


def test_logger_masks_before_writing():
    written = []

    class Collect(logging.Handler):
        def emit(self, record):
            written.append(record.getMessage())

    logger = get_logger("test_masking_logger")
    logger.addHandler(Collect())

    logger.info("ID is %s", "784-1990-1234567-1")

    assert written == ["ID is [EMIRATES_ID]"]
