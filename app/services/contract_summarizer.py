
# ============================================================
# PROJECT: AI LEGAL ADVISOR
# MODULE: Contract Summarizer
# PURPOSE: Organize and summarize contract clauses using RAG.
# ============================================================

import os

from app.services.llm_service import (
    generate_mock_answer,
    generate_gemini_answer
)


SUMMARY_CATEGORIES = [
    "PARTIES",
    "PAYMENT",
    "TERM",
    "RENEWAL",
    "TERMINATION",
    "LIABILITY",
    "DISPUTE"
]


# USE CASE: Get all categories assigned to a clause while supporting old and new clause formats.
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


# USE CASE: Retrieve only the clauses relevant to a requested contract summary category.
def get_clauses_by_category(
    clauses: list[dict],
    category: str
) -> list[dict]:

    matching_clauses = []

    normalized_category = category.strip().upper()

    for clause in clauses:

        categories = get_clause_categories(clause)

        if normalized_category in categories:
            matching_clauses.append(clause)

    return matching_clauses


# USE CASE: Organize contract clauses into summary categories while preserving existing metadata.
def prepare_contract_summary(clauses: list[dict]) -> dict:

    summary = {}

    for category in SUMMARY_CATEGORIES:

        matching_clauses = get_clauses_by_category(
            clauses=clauses,
            category=category
        )

        if matching_clauses:

            evidence = []

            for clause in matching_clauses:

                clause_evidence = clause.copy()

                clause_evidence["clause_type"] = category

                if isinstance(clause.get("clause_types"), list):

                    clause_evidence["clause_types"] = sorted(
                        get_clause_categories(clause)
                    )

                evidence.append(clause_evidence)

            summary[category] = {
                "status": "found",
                "evidence": evidence
            }

        else:

            summary[category] = {
                "status": "not_found",
                "evidence": []
            }

    return summary


# USE CASE: Generate an evidence-grounded summary for each available contract category.
def generate_contract_summary(clauses: list[dict]) -> dict:

    prepared_summary = prepare_contract_summary(clauses)

    llm_mode = os.getenv(
        "LLM_MODE",
        "mock"
    ).strip().lower()

    if llm_mode not in {"mock", "gemini"}:

        raise ValueError(
            "Invalid LLM_MODE. Choose 'mock' or 'gemini'."
        )

    final_summary = {}

    for category, details in prepared_summary.items():

        if details["status"] == "not_found":

            final_summary[category] = {
                "answer": "Not found in the agreement.",
                "evidence": [],
                "status": "not_found"
            }

            continue

        question = (
            f"Summarize the {category.lower()} terms "
            "using only the supplied contract clauses. "
            "Do not add information that is not present in the evidence. "
            "If the evidence does not contain information about this "
            "category, clearly state that it is not specified."
        )

        if llm_mode == "gemini":

            result = generate_gemini_answer(
                question=question,
                retrieved_clauses=details["evidence"]
            )

        else:

            result = generate_mock_answer(
                question=question,
                retrieved_clauses=details["evidence"]
            )

        final_summary[category] = {
            "answer": result["answer"],
            "evidence": result["evidence"],
            "status": result["status"]
        }

    return final_summary
