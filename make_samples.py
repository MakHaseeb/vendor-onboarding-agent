"""Makes 5 fake vendor packs (2 PDFs each) and answers.json.

Run it any time:  .venv/bin/python make_samples.py
Everything is FAKE. Every page says SAMPLE. Never use real documents.
"""
import json
from pathlib import Path

from fpdf import FPDF

OUT = Path("data/samples")

# The fixed "today" for our answer key. Dates in the packs are fixed too,
# so the expected answers never change as real time passes.
AS_OF = "2026-11-25"

# One entry per fake vendor. "expected_decision" is the answer key.
VENDORS = [
    {
        "id": "01_gulf_shine",
        "company_name": "Gulf Shine Facilities LLC",
        "licence_number": "DED-100201",
        "licence_expiry": "2027-06-30",
        "trn": "100234567800003",
        "expected_decision": "approve",
        "reason": "Everything is valid.",
    },
    {
        "id": "02_desert_breeze",
        "company_name": "Desert Breeze AC Services",
        "licence_number": "DED-100202",
        "licence_expiry": "2027-03-15",
        "trn": "100345678900003",
        "expected_decision": "approve",
        "reason": "Everything is valid.",
    },
    {
        "id": "03_al_noor",
        "company_name": "Al Noor Cleaning Services",
        "licence_number": "DED-100203",
        "licence_expiry": "2026-12-07",  # 12 days after AS_OF
        "trn": "100456789000003",
        "expected_decision": "request_documents",
        "reason": "Licence expires in 12 days. Policy needs at least 30 days.",
    },
    {
        "id": "04_emirates_secure",
        "company_name": "Emirates Secure Guarding LLC",
        "licence_number": "DED-100204",
        "licence_expiry": "2027-09-01",
        "trn": "10056789010003",  # only 14 digits on purpose
        "expected_decision": "request_documents",
        "reason": "TRN has 14 digits. It must be exactly 15.",
    },
    {
        "id": "05_palm_grove",
        "company_name": "Palm Grove Landscaping",
        "licence_number": "DED-100205",
        "licence_expiry": "2026-11-22",  # 3 days BEFORE AS_OF
        "trn": "100678901200003",
        "expected_decision": "request_documents",
        "reason": "Licence expired 3 days ago.",
    },
]


def make_pdf(path, title, lines):
    """Write a one-page PDF: SAMPLE banner, a title, then 'label: value' lines."""
    pdf = FPDF()
    pdf.set_compression(False)  # keeps the text easy to check with plain tools
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "SAMPLE - FAKE DOCUMENT - NOT REAL", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(6)
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 12, title, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font("Helvetica", "", 13)
    for label, value in lines:
        pdf.cell(0, 9, f"{label}: {value}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10)
    pdf.set_font("Helvetica", "I", 10)
    pdf.cell(0, 8, "SAMPLE - made for software testing only.", new_x="LMARGIN", new_y="NEXT")
    pdf.output(str(path))


def main():
    answers = []
    for v in VENDORS:
        folder = OUT / v["id"]
        folder.mkdir(parents=True, exist_ok=True)

        make_pdf(folder / "trade_licence.pdf", "Trade Licence", [
            ("Issuing authority", "Sample Dubai Economic Authority (fake)"),
            ("Company name", v["company_name"]),
            ("Licence number", v["licence_number"]),
            ("Expiry date", v["licence_expiry"]),
        ])
        make_pdf(folder / "vat_certificate.pdf", "VAT Registration Certificate", [
            ("Issuing authority", "Sample Federal Tax Authority (fake)"),
            ("Legal name", v["company_name"]),
            ("Tax Registration Number (TRN)", v["trn"]),
        ])
        answers.append(v)

    # The answer key
    key = {"as_of": AS_OF, "vendors": answers}
    (OUT / "answers.json").write_text(json.dumps(key, indent=2) + "\n")
    print(f"Made {len(answers)} vendor packs in {OUT}/")


if __name__ == "__main__":
    main()
