
# ============================================================
# PROJECT: AI LEGAL ADVISOR
# MODULE: Risk Analyzer Tests
# PURPOSE: Test missing clauses, risky wording, and contradictions.
# ============================================================

from app.services.risk_analyzer import analyze_contract_risks


# USE CASE: Verify that missing required clauses are detected in a contract.
def test_detect_missing_clauses():

    clauses = [
        {
            "clause_type": "PAYMENT",
            "text": "The client must pay Rs. 50000 within 30 days.",
            "source": "sample.pdf",
            "page_number": 1
        }
    ]

    result = analyze_contract_risks(clauses)

    missing_names = [
        item["clause"]
        for item in result["missing_clauses"]
    ]

    assert result["status"] == "success"
    assert "confidentiality" in missing_names
    assert "dispute_resolution" in missing_names
    assert "contract_duration" in missing_names


# USE CASE: Verify that unlimited liability and termination without notice are flagged as risky.
def test_detect_risky_clauses():

    clauses = [
        {
            "clause_type": "LIABILITY",
            "text": "The provider accepts unlimited liability.",
            "source": "sample.pdf",
            "page_number": 2
        },
        {
            "clause_type": "TERMINATION",
            "text": "The provider may terminate the agreement without notice.",
            "source": "sample.pdf",
            "page_number": 3
        }
    ]

    result = analyze_contract_risks(clauses)

    risky_names = [
        item["clause"]
        for item in result["risky_clauses"]
    ]

    assert "liability" in risky_names
    assert "termination" in risky_names


# USE CASE: Verify that different payment deadlines are flagged for manual review.
def test_detect_payment_contradictions():

    clauses = [
        {
            "clause_type": "PAYMENT",
            "text": "The client must pay within 15 days of invoice.",
            "source": "sample.pdf",
            "page_number": 1
        },
        {
            "clause_type": "PAYMENT",
            "text": "The client must pay within 30 days of invoice.",
            "source": "sample.pdf",
            "page_number": 2
        }
    ]

    result = analyze_contract_risks(clauses)

    assert len(result["contradictions"]) == 1

    contradiction = result["contradictions"][0]

    assert contradiction["clause"] == "payment_deadline"
    assert contradiction["detected_deadlines_days"] == [15, 30]


# USE CASE: Verify that payment and invoice submission deadlines are not automatically treated as contradictions.
def test_different_obligations_are_not_payment_contradictions():

    clauses = [
        {
            "clause_type": "PAYMENT",
            "text": "The client must pay within 15 days.",
            "source": "sample.pdf",
            "page_number": 1
        },
        {
            "clause_type": "PAYMENT",
            "text": "Invoices must be submitted within 30 days.",
            "source": "sample.pdf",
            "page_number": 2
        }
    ]

    result = analyze_contract_risks(clauses)

    assert result["contradictions"] == []


# USE CASE: Verify that an empty contract returns no risk findings.
def test_empty_contract():

    result = analyze_contract_risks([])

    assert result["status"] == "no_content"
    assert result["total_findings"] == 0
    assert result["missing_clauses"] == []
    assert result["risky_clauses"] == []
    assert result["contradictions"] == []


# USE CASE: Verify that invalid clause input is rejected instead of silently analyzed.
def test_invalid_clause_input():

    try:
        analyze_contract_risks("invalid input")
    except TypeError as error:
        assert "list" in str(error)
    else:
        raise AssertionError("Expected TypeError was not raised.")


# USE CASE: Verify that every detected risk is counted in the consolidated report.
def test_total_findings_count():

    clauses = [
        {
            "clause_type": "PAYMENT",
            "text": (
                "Pay within 15 days. "
                "The provider has unlimited liability."
            ),
            "source": "sample.pdf",
            "page_number": 1
        },
        {
            "clause_type": "PAYMENT",
            "text": "Pay within 30 days.",
            "source": "sample.pdf",
            "page_number": 2
        }
    ]

    result = analyze_contract_risks(clauses)

    expected_total = (
        len(result["missing_clauses"])
        + len(result["risky_clauses"])
        + len(result["contradictions"])
    )

    assert result["total_findings"] == expected_total
