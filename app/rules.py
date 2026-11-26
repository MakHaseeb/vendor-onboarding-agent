# Step 4: exact rule checks in plain Python. No AI here, on purpose.
# Rule 1: licence valid for at least 30 more days. Rule 2: TRN is exactly 15 digits.
import re
from datetime import date

from app.schema import VendorDocument

MIN_DAYS = 30

TRN_PATTERN = re.compile(r"[0-9]{15}")


# Writes a number of days nicely: "1 day" or "12 days".
def _days(n: int) -> str:
    return f"{n} day" if n == 1 else f"{n} days"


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
            "message": f"TRN must be exactly 15 digits, but got {len(vendor.trn)} characters.",
        })

    return {"passed": not problems, "days_left": days_left, "problems": problems}
