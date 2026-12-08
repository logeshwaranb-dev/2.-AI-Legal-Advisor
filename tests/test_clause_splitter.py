
# ============================================================
# PROJECT: AI LEGAL ADVISOR
# MODULE: Clause Splitter Tests
# PURPOSE: Test clause splitting, heading recognition,
#          and metadata preservation across PDF pages.
# ============================================================

from app.services.clause_splitter import (
    is_clause_heading,
    normalize_heading,
    split_into_clauses
)


# USE CASE: Verify that common and numbered legal headings are identified.
def test_clause_heading_detection():

    assert is_clause_heading("PAYMENT TERMS") is True
    assert is_clause_heading("TERMINATION") is True
    assert is_clause_heading("LIABILITY") is True
    assert is_clause_heading("1. PAYMENT TERMS") is True
    assert is_clause_heading("2.3 Payment and Fees") is True
    assert is_clause_heading("CONFIDENTIAL INFORMATION") is True
    assert is_clause_heading("Some ordinary sentence") is False


# USE CASE: Verify that recognized headings are normalized into consistent categories.
def test_normalize_heading():

    assert normalize_heading("1. PAYMENT TERMS") == "PAYMENT"
    assert normalize_heading("Payment and Fees") == "PAYMENT"
    assert normalize_heading("TERMINATION OF AGREEMENT") == "TERMINATION"
    assert normalize_heading("CONFIDENTIAL INFORMATION") == "CONFIDENTIALITY"
    assert normalize_heading("Some ordinary sentence") is None


# USE CASE: Verify that agreement text is divided into separate clauses.
def test_split_into_clauses():

    pages = [{
        "page_number": 1,
        "source": "rental_agreement.pdf",
        "text": """
        RENTAL AGREEMENT

        PARTIES
        Owner and Tenant agree to this contract.

        PAYMENT TERMS
        Monthly rent is INR 12000.

        TERMINATION
        Either party can terminate with 30 days notice.
        """
    }]

    result = split_into_clauses(pages)

    assert len(result) == 4

    assert result[0]["clause_type"] == "GENERAL"
    assert result[1]["clause_type"] == "PARTIES"
    assert result[2]["clause_type"] == "PAYMENT"
    assert "12000" in result[2]["text"]
    assert result[3]["clause_type"] == "TERMINATION"


# USE CASE: Verify that source and page metadata are preserved.
def test_clause_metadata():

    pages = [{
        "page_number": 2,
        "source": "service_agreement.pdf",
        "text": """
        LIABILITY
        The service provider is responsible for direct damages.
        """
    }]

    result = split_into_clauses(pages)

    assert result[0]["clause_id"] == "clause_001"
    assert result[0]["clause_type"] == "LIABILITY"
    assert result[0]["page_number"] == 2
    assert result[0]["source"] == "service_agreement.pdf"


# USE CASE: Verify that the final clause is saved.
def test_last_clause_is_saved():

    pages = [{
        "page_number": 1,
        "source": "agreement.pdf",
        "text": """
        PAYMENT TERMS
        Monthly rent is INR 12000.
        """
    }]

    result = split_into_clauses(pages)

    assert len(result) == 1
    assert "12000" in result[0]["text"]


# USE CASE: Verify that empty agreement text returns no clauses.
def test_empty_agreement():

    result = split_into_clauses([])

    assert result == []


# USE CASE: Recognize combined party and effective-date headings.
def test_combined_parties_heading():

    assert normalize_heading(
        "1. PARTIES AND EFFECTIVE DATE"
    ) == "PARTIES"


# USE CASE: Recognize combined contract term and termination headings.
def test_combined_term_termination_heading():

    assert normalize_heading(
        "3. TERM AND TERMINATION"
    ) == "TERM"


# USE CASE: Recognize acceptance, support, and combined dispute headings.
def test_additional_contract_headings():

    assert normalize_heading(
        "5. ACCEPTANCE AND SUPPORT"
    ) == "ACCEPTANCE"

    assert normalize_heading(
        "12. GOVERNING LAW AND DISPUTES"
    ) == "DISPUTE"


# USE CASE: Verify that a clause continuing onto another PDF page remains together.
def test_clause_continues_across_pages():

    pages = [
        {
            "page_number": 1,
            "source": "agreement.pdf",
            "text": """
            CONFIDENTIALITY
            The receiving party must protect confidential information.
            """
        },
        {
            "page_number": 2,
            "source": "agreement.pdf",
            "text": """
            These obligations continue for three years after termination.
            """
        }
    ]

    result = split_into_clauses(pages)

    assert len(result) == 1
    assert result[0]["clause_type"] == "CONFIDENTIALITY"
    assert "three years" in result[0]["text"]
    assert result[0]["page_number"] == 1
