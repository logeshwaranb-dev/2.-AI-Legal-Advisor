
# ============================================================
# PROJECT: AI LEGAL ADVISOR
# MODULE: Risk Analyzer
# PURPOSE: Detect missing and potentially risky contract clauses.
# ============================================================

import re


# Required clause headings recognized by the clause splitter.
REQUIRED_CLAUSES = {
    "payment": [
        "PAYMENT",
        "PAYMENT TERMS",
        "RENT",
        "RENTAL TERMS"
    ],
    "termination": [
        "TERMINATION"
    ],
    "liability": [
        "LIABILITY",
        "INDEMNITY"
    ],
    "confidentiality": [
        "CONFIDENTIALITY"
    ],
    "dispute_resolution": [
        "DISPUTE",
        "DISPUTE RESOLUTION"
    ],
    "contract_duration": [
        "TERM",
        "DURATION"
    ]
}


# USE CASE: Get all categories assigned to a clause, supporting both old and new clause formats.
def get_clause_categories(clause: dict) -> set[str]:

    categories = set()

    clause_type = clause.get("clause_type")

    if clause_type:
        categories.add(str(clause_type).strip().upper())

    clause_types = clause.get("clause_types", [])

    if isinstance(clause_types, list):

        categories.update(
            str(category).strip().upper()
            for category in clause_types
            if category
        )

    return categories


# USE CASE: Identify required contract clauses by checking all recognized clause categories.
def detect_missing_clauses(clauses: list[dict]) -> list[dict]:

    detected_headings = set()

    for clause in clauses:
        detected_headings.update(
            get_clause_categories(clause)
        )

    missing_clauses = []

    for clause_name, accepted_headings in REQUIRED_CLAUSES.items():

        if not any(
            heading in detected_headings
            for heading in accepted_headings
        ):

            missing_clauses.append({
                "type": "missing_clause",
                "clause": clause_name,
                "risk_level": "medium",
                "description": (
                    f"No recognized {clause_name.replace('_', ' ')} "
                    "heading was detected."
                ),
                "evidence": None,
                "source": None,
                "page_number": None
            })

    return missing_clauses


# USE CASE: Detect potentially risky wording involving liability and termination.
def detect_risky_clauses(clauses: list[dict]) -> list[dict]:

    risk_patterns = [
        {
            "pattern": r"unlimited liability",
            "clause": "liability",
            "risk_level": "high",
            "description": (
                "The agreement contains unlimited liability wording."
            )
        },
        {
            "pattern": r"without any liability",
            "clause": "liability",
            "risk_level": "high",
            "description": (
                "The agreement may exclude liability broadly."
            )
        },
        {
            "pattern": r"sole discretion",
            "clause": "general",
            "risk_level": "medium",
            "description": (
                "A party may have broad discretionary powers."
            )
        },
        {
            "pattern": r"terminate.*without notice",
            "clause": "termination",
            "risk_level": "high",
            "description": (
                "The agreement contains termination without notice wording."
            )
        },
        {
            "pattern": r"automatic renewal",
            "clause": "renewal",
            "risk_level": "medium",
            "description": (
                "The agreement contains automatic renewal wording. "
                "Check the renewal conditions and cancellation deadline."
            )
        }
    ]

    findings = []

    for clause in clauses:

        clause_text = str(clause.get("text", ""))

        for rule in risk_patterns:

            if re.search(
                rule["pattern"],
                clause_text,
                re.IGNORECASE
            ):

                findings.append({
                    "type": "risky_clause",
                    "clause": rule["clause"],
                    "risk_level": rule["risk_level"],
                    "description": rule["description"],
                    "evidence": clause_text,
                    "source": clause.get("source"),
                    "page_number": clause.get("page_number")
                })

    return findings


# USE CASE: Extract deadlines that are explicitly connected to payment obligations.
def extract_payment_deadlines(clause: dict) -> list[dict]:

    clause_text = str(clause.get("text", ""))

    payment_patterns = [
        r"\bpayment\b.{0,80}?\bwithin\s+(\d+)\s+days?\b",
        r"\bpay(?:ment)?\b.{0,80}?\bwithin\s+(\d+)\s+days?\b",
        r"\bwithin\s+(\d+)\s+days?\b.{0,80}?\bpayment\b",
        r"\bwithin\s+(\d+)\s+days?\b.{0,80}?\bpay\b"
    ]

    deadlines = []

    for pattern in payment_patterns:

        matches = re.finditer(
            pattern,
            clause_text,
            re.IGNORECASE
        )

        for match in matches:

            deadlines.append({
                "days": int(match.group(1)),
                "text": clause_text,
                "source": clause.get("source"),
                "page_number": clause.get("page_number")
            })

    return deadlines


# USE CASE: Identify different payment deadlines and report them for manual review.
def detect_payment_contradictions(clauses: list[dict]) -> list[dict]:

    payment_deadlines = []

    for clause in clauses:

        payment_deadlines.extend(
            extract_payment_deadlines(clause)
        )

    # Remove duplicate detections from overlapping patterns.
    unique_records = {}

    for item in payment_deadlines:

        key = (
            item["days"],
            item["text"],
            item["source"],
            item["page_number"]
        )

        unique_records[key] = item

    payment_deadlines = list(unique_records.values())

    unique_deadlines = {
        item["days"]
        for item in payment_deadlines
    }

    if len(unique_deadlines) <= 1:
        return []

    evidence = []

    for item in payment_deadlines:

        evidence.append({
            "quote": item["text"],
            "source": item["source"],
            "page_number": item["page_number"]
        })

    return [
        {
            "type": "potential_inconsistency",
            "clause": "payment_deadline",
            "risk_level": "medium",
            "description": (
                "Different payment deadlines were detected. "
                "These may refer to conflicting payment obligations. "
                "Manual review is required to confirm whether they conflict."
            ),
            "detected_deadlines_days": sorted(unique_deadlines),
            "evidence": evidence,
            "review_required": True
        }
    ]


# USE CASE: Run all available rule-based checks and return a consolidated contract risk report.
def analyze_contract_risks(clauses: list[dict]) -> dict:

    if not isinstance(clauses, list):
        raise TypeError("Clauses must be provided as a list.")

    if not clauses:
        return {
            "status": "no_content",
            "total_findings": 0,
            "missing_clauses": [],
            "risky_clauses": [],
            "contradictions": []
        }

    for clause in clauses:

        if not isinstance(clause, dict):
            raise TypeError("Each clause must be a dictionary.")

    missing = detect_missing_clauses(clauses)

    risky = detect_risky_clauses(clauses)

    contradictions = detect_payment_contradictions(clauses)

    total_findings = (
        len(missing)
        + len(risky)
        + len(contradictions)
    )

    return {
        "status": "success",
        "total_findings": total_findings,
        "missing_clauses": missing,
        "risky_clauses": risky,
        "contradictions": contradictions
    }
