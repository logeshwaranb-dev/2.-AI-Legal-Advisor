
# ============================================================
# PROJECT: AI LEGAL ADVISOR
# MODULE: Clause Splitter
# PURPOSE: Split agreement text into clauses while preserving
#          multiple categories, page numbers, and source metadata.
# ============================================================

import re


HEADING_PATTERNS = {
    "PARTIES": [
        r"PARTIES",
        r"PARTIES TO THE AGREEMENT",
        r"PARTIES AND EFFECTIVE DATE"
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
        r"DURATION OF AGREEMENT",
        r"TERM AND TERMINATION"
    ],

    "RENEWAL": [
        r"RENEWAL",
        r"AUTOMATIC RENEWAL"
    ],

    "TERMINATION": [
        r"TERMINATION",
        r"TERMINATION OF AGREEMENT",
        r"TERM AND TERMINATION"
    ],

    "ACCEPTANCE": [
        r"ACCEPTANCE",
        r"ACCEPTANCE AND SUPPORT"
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
        r"RESOLUTION OF DISPUTES",
        r"GOVERNING LAW AND DISPUTES"
    ],

    "GOVERNING LAW": [
        r"GOVERNING LAW",
        r"APPLICABLE LAW",
        r"GOVERNING LAW AND DISPUTES"
    ],

    "CONFIDENTIALITY": [
        r"CONFIDENTIALITY",
        r"CONFIDENTIAL INFORMATION",
        r"NON-DISCLOSURE"
    ],

    "INTELLECTUAL PROPERTY": [
        r"INTELLECTUAL PROPERTY"
    ],

    "DATA PROTECTION": [
        r"DATA PROTECTION AND SECURITY",
        r"DATA PROTECTION",
        r"DATA SECURITY"
    ],

    "WARRANTIES": [
        r"WARRANTIES AND DISCLAIMERS",
        r"WARRANTIES",
        r"DISCLAIMERS"
    ],

    "NOTICES": [
        r"NOTICES AND GENERAL TERMS",
        r"NOTICES"
    ],

    "SIGNATURES": [
        r"SIGNATURES",
        r"SIGNATURE"
    ],

    "SERVICES": [
        r"SERVICES AND DELIVERABLES",
        r"SERVICES"
    ]
}


# USE CASE: Remove section numbering and punctuation from a heading.
def clean_heading(line: str) -> str:

    cleaned_line = line.strip()

    cleaned_line = re.sub(
        r"^\d+(?:\.\d+)*[.)]?\s*",
        "",
        cleaned_line
    )

    cleaned_line = cleaned_line.rstrip(" .:-")

    return cleaned_line.upper()


# USE CASE: Find every recognized category represented by a legal heading.
def get_heading_categories(line: str) -> list[str]:

    normalized_line = clean_heading(line)

    categories = []

    for category, patterns in HEADING_PATTERNS.items():

        for pattern in patterns:

            if re.fullmatch(
                pattern,
                normalized_line,
                re.IGNORECASE
            ):

                categories.append(category)

                # Avoid adding the same category more than once.
                break

    return categories


# USE CASE: Return the primary category for backward compatibility.
def normalize_heading(line: str) -> str | None:

    categories = get_heading_categories(line)

    if categories:
        return categories[0]

    # Numbered headings without a specific category are general clauses.
    if re.match(
        r"^\d+(?:\.\d+)*[.)]?\s+\S",
        line.strip()
    ):
        return "GENERAL"

    return None


# USE CASE: Identify whether a line represents a legal clause heading.
def is_clause_heading(line: str) -> bool:

    return normalize_heading(line) is not None


# USE CASE: Save a clause with all recognized categories and source metadata.
def create_clause(
    clause_lines: list[str],
    page_number: int | None,
    source: str,
    clause_id: int
) -> dict:

    heading = clause_lines[0]

    clause_types = get_heading_categories(heading)

    if not clause_types:
        clause_types = ["GENERAL"]

    return {
        "clause_id": f"clause_{clause_id:03d}",
        "clause_type": clause_types[0],
        "clause_types": clause_types,
        "text": "\n".join(clause_lines),
        "page_number": page_number,
        "source": source
    }


# USE CASE: Split extracted agreement pages into clauses while preserving page continuations and multiple categories.
def split_into_clauses(pages: list[dict]) -> list[dict]:

    clauses = []

    current_clause = []
    current_page_number = None
    current_source = None

    for page in pages:

        page_number = page["page_number"]
        source = page["source"]
        text = page["text"]

        # Finish the previous clause if the document source changes.
        if current_clause and source != current_source:

            clauses.append(
                create_clause(
                    clause_lines=current_clause,
                    page_number=current_page_number,
                    source=current_source,
                    clause_id=len(clauses) + 1
                )
            )

            current_clause = []
            current_page_number = None
            current_source = None

        for line in text.splitlines():

            line = line.strip()

            if not line:
                continue

            if is_clause_heading(line):

                # Save the previous clause before starting a new heading.
                if current_clause:

                    clauses.append(
                        create_clause(
                            clause_lines=current_clause,
                            page_number=current_page_number,
                            source=current_source,
                            clause_id=len(clauses) + 1
                        )
                    )

                current_clause = [line]
                current_page_number = page_number
                current_source = source

            else:

                # Preserve text that continues onto another page.
                if current_clause:

                    current_clause.append(line)

                else:

                    # Preserve introductory text before the first heading.
                    current_clause = [line]
                    current_page_number = page_number
                    current_source = source

    # Save the final clause after processing all pages.
    if current_clause:

        clauses.append(
            create_clause(
                clause_lines=current_clause,
                page_number=current_page_number,
                source=current_source,
                clause_id=len(clauses) + 1
            )
        )

    return clauses
