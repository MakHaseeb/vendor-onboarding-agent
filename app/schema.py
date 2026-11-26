from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class VendorDocument(BaseModel):
    """The four facts we need from a vendor's two PDFs.

    Pydantic checks the SHAPE of the data (right type, not empty).
    It does NOT check policy rules like "30 days left" - that is Step 3.
    """

    # Remove spaces around text, so " Al Noor " becomes "Al Noor"
    model_config = ConfigDict(str_strip_whitespace=True)

    # min_length=1 means an empty string "" is rejected as missing
    company_name: str = Field(min_length=1)
    licence_number: str = Field(min_length=1)
    # Pydantic turns "2026-12-05" into a real date, and rejects "soon"
    licence_expiry: date
    # Kept as text (not a number) so leading zeros and formats are never lost
    trn: str = Field(min_length=1)
