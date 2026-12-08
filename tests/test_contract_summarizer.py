
# ============================================================
# PROJECT: AI LEGAL ADVISOR
# MODULE: Contract Summarizer Tests
# PURPOSE: Test contract summary filtering, preparation, and generation.
# ============================================================

from unittest.mock import patch

from app.services.contract_summarizer import (
    get_clauses_by_category,
    prepare_contract_summary,
    generate_contract_summary
)


# USE CASE: Verify that only clauses matching the requested category are returned.
def test_get_clauses_by_category():

    clauses = [
        {
            "clause_id": "clause_001",
            "clause_type": "PAYMENT",
            "text": "Monthly rent is INR 12000.",
            "page_number": 1,
            "source": "rental.pdf"
        },
        {
            "clause_id": "clause_002",
            "clause_type": "TERM",
            "text": "Agreement duration is 11 months.",
            "page_number": 1,
            "source": "rental.pdf"
        },
        {
            "clause_id": "clause_003",
            "clause_type": "TERMINATION",
            "text": "Either party must provide 30 days notice.",
            "page_number": 2,
            "source": "rental.pdf"
        }
    ]

    result = get_clauses_by_category(
        clauses=clauses,
        category="PAYMENT"
    )

    assert len(result) == 1
    assert result[0]["clause_type"] == "PAYMENT"
    assert "INR 12000" in result[0]["text"]


# USE CASE: Verify that an unavailable category returns an empty list.
def test_get_clauses_by_category_not_found():

    clauses = [
        {
            "clause_id": "clause_001",
            "clause_type": "PAYMENT",
            "text": "Monthly rent is INR 12000.",
            "page_number": 1,
            "source": "rental.pdf"
        }
    ]

    result = get_clauses_by_category(
        clauses=clauses,
        category="RENEWAL"
    )

    assert result == []


# USE CASE: Verify that an empty contract produces no matching clauses.
def test_get_clauses_by_category_empty_input():

    result = get_clauses_by_category(
        clauses=[],
        category="PAYMENT"
    )

    assert result == []


# USE CASE: Verify that summary preparation includes all seven required categories.
def test_prepare_contract_summary_includes_all_categories():

    result = prepare_contract_summary(clauses=[])

    expected_categories = [
        "PARTIES",
        "PAYMENT",
        "TERM",
        "RENEWAL",
        "TERMINATION",
        "LIABILITY",
        "DISPUTE"
    ]

    assert list(result.keys()) == expected_categories


# USE CASE: Verify that matching clauses are marked as found with original evidence.
def test_prepare_contract_summary_found_clause():

    clauses = [
        {
            "clause_id": "clause_001",
            "clause_type": "PAYMENT",
            "text": "Monthly rent is INR 12000.",
            "page_number": 1,
            "source": "rental.pdf"
        }
    ]

    result = prepare_contract_summary(clauses=clauses)

    assert result["PAYMENT"]["status"] == "found"
    assert result["PAYMENT"]["evidence"] == [clauses[0]]


# USE CASE: Verify that missing categories are marked as not found with empty evidence.
def test_prepare_contract_summary_missing_clause():

    clauses = [
        {
            "clause_id": "clause_001",
            "clause_type": "PAYMENT",
            "text": "Monthly rent is INR 12000.",
            "page_number": 1,
            "source": "rental.pdf"
        }
    ]

    result = prepare_contract_summary(clauses=clauses)

    assert result["RENEWAL"]["status"] == "not_found"
    assert result["RENEWAL"]["evidence"] == []


# USE CASE: Verify that mock mode generates summaries without calling Gemini.
def test_generate_contract_summary_mock_mode(monkeypatch):

    monkeypatch.setenv("LLM_MODE", "mock")

    clauses = [
        {
            "clause_id": "clause_001",
            "clause_type": "PAYMENT",
            "text": "Monthly rent is INR 12000.",
            "page_number": 1,
            "source": "rental.pdf"
        }
    ]

    result = generate_contract_summary(clauses=clauses)

    assert result["PAYMENT"]["status"] == "mock"
    assert "Mock response" in result["PAYMENT"]["answer"]
    assert len(result["PAYMENT"]["evidence"]) == 1

    assert result["RENEWAL"]["status"] == "not_found"
    assert result["RENEWAL"]["evidence"] == []


# USE CASE: Verify that an empty contract does not generate unnecessary LLM requests.
def test_generate_contract_summary_empty_contract(monkeypatch):

    monkeypatch.setenv("LLM_MODE", "mock")

    result = generate_contract_summary(clauses=[])

    assert len(result) == 7

    for category in result:

        assert result[category]["status"] == "not_found"
        assert result[category]["answer"] == "Not found in the agreement."
        assert result[category]["evidence"] == []


# USE CASE: Verify that Gemini mode uses the Gemini service and preserves its answer and evidence.
def test_generate_contract_summary_gemini_mode(monkeypatch):

    monkeypatch.setenv("LLM_MODE", "gemini")

    mock_result = {
        "question": "Summarize the payment terms.",
        "answer": "Monthly rent is INR 12000.",
        "evidence": [
            {
                "clause_type": "PAYMENT",
                "quote": "Monthly rent is INR 12000.",
                "source": "rental.pdf",
                "page_number": 1
            }
        ],
        "status": "success"
    }

    with patch(
        "app.services.contract_summarizer.generate_gemini_answer",
        return_value=mock_result
    ) as mock_gemini:

        clauses = [
            {
                "clause_id": "clause_001",
                "clause_type": "PAYMENT",
                "text": "Monthly rent is INR 12000.",
                "page_number": 1,
                "source": "rental.pdf"
            }
        ]

        result = generate_contract_summary(clauses=clauses)

    assert result["PAYMENT"]["answer"] == "Monthly rent is INR 12000."
    assert result["PAYMENT"]["status"] == "success"
    assert result["PAYMENT"]["evidence"] == mock_result["evidence"]

    mock_gemini.assert_called_once()
