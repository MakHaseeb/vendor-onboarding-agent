"""Step 4: exact rule checks in plain Python. No AI here, on purpose.

Code never guesses: the same input always gives the same answer.
"""
import re
from datetime import date

from app.schema import VendorDocument

MIN_DAYS = 30  # policy: licence must be valid for at least 30 more days

# Exactly 15 characters, each one a digit 0-9. fullmatch() = the WHOLE text must match.
# (We avoid .isdigit() because it also accepts odd characters like superscript digits.)
TRN_PATTERN = re.compile(r"[0-9]{15}")


def _days(n: int) -> str:
    return f"{n} day" if n == 1 else f"{n} days"


def check_rules(vendor: VendorDocument, today: date) -> dict:
    """Check one vendor. `today` is passed in (not read from the clock),
    so tests give the same answer every time.

    Returns {"passed": bool, "days_left": int, "problems": [{"code", "message"}]}.
    Both rules always run, so the vendor hears about every problem at once.
    """
    problems = []
    days_left = (vendor.licence_expiry - today).days

    # Rule 1: licence valid for at least 30 more days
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

    # Rule 2: TRN is exactly 15 digits
    if not TRN_PATTERN.fullmatch(vendor.trn):
        problems.append({
            "code": "trn_invalid",
            "message": f"TRN must be exactly 15 digits, but got {len(vendor.trn)} characters.",
        })

    return {"passed": not problems, "days_left": days_left, "problems": problems}
