# Step 8: saves approved vendors to a Google Sheet. The TRN is the key, so the
# same vendor is never added twice. Temporary Google errors are retried.
import os
import time

from dotenv import load_dotenv

from app.schema import VendorDocument

load_dotenv()

HEADER = ["company_name", "licence_number", "licence_expiry", "trn"]
TRN_COLUMN = 4  # the TRN is the 4th column of the sheet
TRIES = 3
WAIT_SECONDS = 2


# Opens the first tab of the real Google Sheet. It uses the key file and the
# sheet id from .env, and writes the header row if the sheet is empty.
def open_worksheet():
    import gspread

    key_file = os.getenv("GOOGLE_CREDENTIALS", "credentials.json")
    sheet_id = os.getenv("GOOGLE_SHEET_ID", "")
    worksheet = gspread.service_account(filename=key_file).open_by_key(sheet_id).sheet1
    if not worksheet.row_values(1):
        worksheet.append_row(HEADER, value_input_option="RAW")
    return worksheet


# Adds one approved vendor, unless its TRN is already in the sheet. Tries up to
# 3 times if Google fails, and returns "added", "duplicate" or "failed".
def save_vendor(vendor: VendorDocument, worksheet, tries: int = TRIES, wait: float = WAIT_SECONDS) -> dict:
    last_problem = None

    for attempt in range(tries):
        if attempt > 0:
            time.sleep(wait)
        try:
            existing = [value.strip() for value in worksheet.col_values(TRN_COLUMN)]
            if vendor.trn in existing:
                return {"status": "duplicate"}

            # RAW keeps the TRN as text, so Sheets does not turn it into a number
            worksheet.append_row(
                [vendor.company_name, vendor.licence_number, str(vendor.licence_expiry), vendor.trn],
                value_input_option="RAW",
            )
            return {"status": "added"}
        except Exception as error:
            last_problem = f"Google Sheets call failed: {type(error).__name__}"

    return {"status": "failed", "reason": last_problem}
