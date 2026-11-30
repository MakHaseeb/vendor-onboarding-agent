# Step 4: exact rule checks in plain Python. No AI here, on purpose.
# Rule 1: licence valid for at least 30 more days. Rule 2: TRN is exactly 15 digits.
import re
from datetime import date

from app.schema import VendorDocument

MIN_DAYS = 30

TRN_PATTERN = re.compile(r"[0-9]{15}")

# Matches text that is made only of the digits 0 to 9 (an empty text also matches).
DIGITS_ONLY = re.compile(r"[0-9]*")


# Writes a number of days nicely: "1 day" or "12 days".
def _days(n: int) -> str:
    return f"{n} day" if n == 1 else f"{n} days"


# Writes a clear message for a bad TRN: a different one for stray characters
# (letters, spaces, dashes) than for the wrong number of digits.
def _trn_message(trn: str) -> str:
    if not DIGITS_ONLY.fullmatch(trn):
        return "TRN must be exactly 15 digits (0 to 9) with no letters, spaces or symbols."
    return f"TRN must be exactly 15 digits, but got {_digits(len(trn))}."


# Writes a number of digits nicely: "1 digit" or "14 digits".
def _digits(n: int) -> str:
    return f"{n} digit" if n == 1 else f"{n} digits"


# Checks one vendor against both rules and returns passed or not, plus a list
# of problems. It gets "today" as an input so tests give the same answer every day.
def check_rules(vendor: VendorDocument, today: date) -> dict:
    problems = []
    days_left = (vendor.licence_expiry - today).days

    if days_left < 0:
        problems.append({
            "code": "licence_expired",
            "message": f"Licence expired {_days(-days_left)} ago. "
                       f"Policy requires at least {MIN_DAYS} days of validity.",
        })
    elif days_left < MIN_DAYS:
        problems.append({
            "code": "licence_expires_soon",
            "message": f"Licence expires in {_days(days_left)}. "
                       f"Policy requires at least {MIN_DAYS} days of validity.",
        })

    if not TRN_PATTERN.fullmatch(vendor.trn):
        problems.append({
            "code": "trn_invalid",
            "message": _trn_message(vendor.trn),
        })

    return {"passed": not problems, "days_left": days_left, "problems": problems}
