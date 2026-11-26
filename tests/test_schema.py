from datetime import date

import pytest
from pydantic import ValidationError

from app.schema import VendorDocument

# A good example we reuse. Fake company, fake numbers.
GOOD = {
    "company_name": "Al Noor Cleaning Services",
    "licence_number": "DED-123456",
    "licence_expiry": "2027-03-15",
    "trn": "100123456700003",
}


def test_valid_vendor_is_accepted():
    vendor = VendorDocument(**GOOD)
    # The text date became a real date
    assert vendor.licence_expiry == date(2027, 3, 15)


def test_spaces_around_text_are_removed():
    vendor = VendorDocument(**{**GOOD, "company_name": "  Al Noor Cleaning Services  "})
    assert vendor.company_name == "Al Noor Cleaning Services"


def test_missing_field_is_rejected():
    bad = {k: v for k, v in GOOD.items() if k != "trn"}  # remove the TRN
    with pytest.raises(ValidationError):
        VendorDocument(**bad)


def test_empty_text_is_rejected():
    with pytest.raises(ValidationError):
        VendorDocument(**{**GOOD, "licence_number": ""})


def test_bad_date_is_rejected():
    with pytest.raises(ValidationError):
        VendorDocument(**{**GOOD, "licence_expiry": "soon"})
