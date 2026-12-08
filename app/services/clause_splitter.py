
# ============================================================
# PROJECT: AI LEGAL ADVISOR
# MODULE: Clause Splitter
# PURPOSE: Split agreement text and preserve source metadata.
# ============================================================

import re


HEADING_PATTERNS = {
    "PARTIES": [
        r"PARTIES",
        r"PARTIES TO THE AGREEMENT"
    ],
    "PAYMENT": [
        r"PAYMENT",
        r"PAYMENT TERMS",
        r"PAYMENT AND FEES",
        r"FEES AND PAYMENT",
        r"RENT",
        r"RENTAL TERMS"
    ],
    "TERM": [
        r"TERM",
        r"DURATION",
        r"CONTRACT DURATION",
        r"TERM OF AGREEMENT",
        r"DURATION OF AGREEMENT"
    ],
    "RENEWAL": [
        r"RENEWAL",
        r"AUTOMATIC RENEWAL"
    ],
    "TERMINATION": [
        r"TERMINATION",
        r"TERMINATION OF AGREEMENT"
    ],
    "LIABILITY": [
        r"LIABILITY",
        r"LIMITATION OF LIABILITY"
    ],
    "INDEMNITY": [
        r"INDEMNITY",
        r"INDEMNIFICATION"
    ],
    "DISPUTE": [
        r"DISPUTE",
        r"DISPUTE RESOLUTION",
        r"RESOLUTION OF DISPUTES"
    ],
    "GOVERNING LAW": [
        r"GOVERNING LAW",
        r"APPLICABLE LAW"
    ],
    "CONFIDENTIALITY": [
        r"CONFIDENTIALITY",
        r"CONFIDENTIAL INFORMATION",
        r"NON-DISCLOSURE"
    ]
}


# USE CASE: Convert a recognized heading into a consistent clause category.
def normalize_heading(line: str) -> str | None:

    cleaned_line = line.strip()

    # Remove numbering such as 1. or 2.3.
    cleaned_line = re.sub(
        r"^\d+(?:\.\d+)*[.)]?\s*",
        "",
        cleaned_line
    )

    # Remove trailing punctuation.
    cleaned_line = cleaned_line.rstrip(" .:-")

    normalized_line = cleaned_line.upper()

    for category, patterns in HEADING_PATTERNS.items():

        for pattern in patterns:

            if re.fullmatch(
                pattern,
                normalized_line,
                re.IGNORECASE
            ):
                return category

    return None


# USE CASE: Identify whether a line is a recognized legal clause heading.
def is_clause_heading(line: str) -> bool:

    return normalize_heading(line) is not None


# USE CASE: Save a clause chunk with its text and source metadata.
def create_clause(
    clause_lines: list[str],
    page_number: int | None,
    source: str,
    clause_id: int
) -> dict:

    clause_type = normalize_heading(clause_lines[0])

    if clause_type is None:
        clause_type = "GENERAL"

    return {
        "clause_id": f"clause_{clause_id:03d}",
        "clause_type": clause_type,
        "text": "\n".join(clause_lines),
        "page_number": page_number,
        "source": source
    }


# USE CASE: Convert extracted page text into clause chunks with source metadata.
def split_into_clauses(pages: list[dict]) -> list[dict]:

    clauses = []

    for page in pages:

        page_number = page["page_number"]
        source = page["source"]
        text = page["text"]

        current_clause = []

        for line in text.splitlines():

            line = line.strip()

            if not line:
                continue

            # Start a new clause when a recognized heading is found.
            if is_clause_heading(line):

                if current_clause:

                    clause = create_clause(
                        clause_lines=current_clause,
                        page_number=page_number,
                        source=source,
                        clause_id=len(clauses) + 1
                    )

                    clauses.append(clause)

                current_clause = [line]

            else:
                current_clause.append(line)

        # Save the final clause from the current page.
        if current_clause:

            clause = create_clause(
                clause_lines=current_clause,
                page_number=page_number,
                source=source,
                clause_id=len(clauses) + 1
            )

            clauses.append(clause)

    return clauses
