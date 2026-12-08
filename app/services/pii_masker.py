
# ============================================================
# PROJECT: AI LEGAL ADVISOR
# MODULE: PII Masker
# PURPOSE: Mask common personal information before API calls.
# ============================================================

import re


# USE CASE: Replace email addresses with a placeholder to reduce exposure of personal data.
def mask_emails(text: str) -> str:

    pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"

    return re.sub(pattern, "[EMAIL_REDACTED]", text)


# USE CASE: Replace common Indian mobile numbers with a placeholder.
def mask_phone_numbers(text: str) -> str:

    pattern = r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)"

    return re.sub(pattern, "[PHONE_REDACTED]", text)


# USE CASE: Replace Indian PAN identifiers with a placeholder.
def mask_pan_numbers(text: str) -> str:

    pattern = r"\b[A-Z]{5}[0-9]{4}[A-Z]\b"

    return re.sub(pattern, "[PAN_REDACTED]", text)


# USE CASE: Replace 12-digit Aadhaar-like numbers with a placeholder.
def mask_aadhaar_numbers(text: str) -> str:

    pattern = r"(?<!\d)\d{4}[\s-]?\d{4}[\s-]?\d{4}(?!\d)"

    return re.sub(pattern, "[AADHAAR_REDACTED]", text)


# USE CASE: Apply all supported PII masking rules to contract text.
def mask_pii(text: str) -> str:

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    text = mask_emails(text)
    text = mask_phone_numbers(text)
    text = mask_pan_numbers(text)
    text = mask_aadhaar_numbers(text)

    return text
