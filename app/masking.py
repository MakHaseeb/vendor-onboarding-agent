# Step 10: hides personal data (Emirates ID, email, UAE mobile number) before it
# reaches a log or, later, Langfuse. The TRN and company names are NOT personal data.
import logging
import re

# Emirates ID: 784, a birth year (19xx or 20xx), 7 digits, 1 check digit.
# Needing the year stops a plain 15-digit TRN from being mistaken for an ID.
EMIRATES_ID = re.compile(r"\b784[- ]?(?:19|20)\d{2}[- ]?\d{7}[- ]?\d\b")

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")

# UAE mobile: +971 / 00971 / 0, then 5X and 7 more digits, with optional spaces or dashes.
PHONE = re.compile(r"(?<!\d)(?:\+971|00971|0)[\s-]?5\d[\s-]?\d{3}[\s-]?\d{4}(?!\d)")


# Replaces every Emirates ID, email and UAE mobile number in the text with a placeholder.
def mask_text(text: str) -> str:
    text = EMIRATES_ID.sub("[EMIRATES_ID]", text)
    text = PHONE.sub("[PHONE]", text)
    return EMAIL.sub("[EMAIL]", text)


# Masks every piece of text inside a dictionary or list, however deeply nested.
# Dates, numbers and empty values are left as they are.
def mask_data(data):
    if isinstance(data, str):
        return mask_text(data)
    if isinstance(data, dict):
        return {key: mask_data(value) for key, value in data.items()}
    if isinstance(data, (list, tuple)):
        return [mask_data(item) for item in data]
    return data


# A logging filter: cleans every log message just before it is written.
class MaskingFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        record.msg = mask_text(record.getMessage())
        record.args = ()
        return True


# Gives out our logger. Anything written through it is masked first.
def get_logger(name: str = "vendor_agent") -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.addFilter(MaskingFilter())
        logger.addHandler(logging.StreamHandler())
        logger.setLevel(logging.INFO)
        logger.propagate = False
    return logger
