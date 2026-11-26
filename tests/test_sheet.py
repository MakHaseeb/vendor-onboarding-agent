"""Tests for sheet.py. A FAKE sheet is used, so Google is never contacted."""
from datetime import date

from app.schema import VendorDocument
from app.sheet import save_vendor

VENDOR = VendorDocument(company_name="Gulf Shine Facilities", licence_number="DED-200300",
                        licence_expiry=date(2027, 6, 30), trn="100123456700003")


class FakeSheet:
    """Pretends to be a Google worksheet. It can fail a set number of times first."""

    def __init__(self, fail_times=0):
        self.rows = [["company_name", "licence_number", "licence_expiry", "trn"]]
        self.fail_times = fail_times
        self.calls = 0

    def _maybe_fail(self):
        self.calls += 1
        if self.calls <= self.fail_times:
            raise TimeoutError("Google is busy")

    def col_values(self, column):
        self._maybe_fail()
        return [row[column - 1] for row in self.rows]

    def append_row(self, row, value_input_option=None):
        self.rows.append(row)


def test_new_vendor_is_added_as_one_row():
    sheet = FakeSheet()
    assert save_vendor(VENDOR, sheet, wait=0) == {"status": "added"}
    assert sheet.rows[-1] == ["Gulf Shine Facilities", "DED-200300", "2027-06-30", "100123456700003"]


def test_same_trn_is_not_added_twice():
    sheet = FakeSheet()
    save_vendor(VENDOR, sheet, wait=0)
    assert save_vendor(VENDOR, sheet, wait=0) == {"status": "duplicate"}
    assert len(sheet.rows) == 2  # header + one vendor


def test_a_temporary_google_error_is_retried():
    sheet = FakeSheet(fail_times=2)  # fails twice, works on the third try
    assert save_vendor(VENDOR, sheet, wait=0)["status"] == "added"
    assert len(sheet.rows) == 2


def test_gives_up_after_three_tries_and_says_failed():
    sheet = FakeSheet(fail_times=99)
    result = save_vendor(VENDOR, sheet, wait=0)
    assert result["status"] == "failed"
    assert sheet.calls == 3
    assert len(sheet.rows) == 1  # nothing was written
