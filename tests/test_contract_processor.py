
from docx import Document

from app.services.contract_processor import process_contract


# USE CASE: Verify that a DOCX agreement is extracted, split, stored, and analyzed for potential risks.
def test_process_contract(tmp_path):

    # Create a sample agreement.
    file_path = tmp_path / "integration_agreement.docx"

    document = Document()
    document.add_paragraph("RENTAL AGREEMENT")
    document.add_paragraph("PARTIES")
    document.add_paragraph(
        "This agreement is between the owner and the tenant."
    )
    document.add_paragraph("PAYMENT TERMS")
    document.add_paragraph(
        "The tenant must pay monthly rent of Rs. 15000."
    )
    document.add_paragraph("TERMINATION")
    document.add_paragraph(
        "Either party may terminate this agreement with 30 days notice."
    )

    document.save(file_path)

    # Process the agreement using our pipeline.
    result = process_contract(str(file_path))

    print("\nContract processing result:", result)

    # Verify the document-processing result.
    assert result["filename"] == "integration_agreement.docx"
    assert result["total_pages"] == 1
    assert result["total_clauses"] >= 3
    assert result["stored_clauses"] == result["total_clauses"]
    assert result["status"] == "success"

    # Verify that the risk report is included.
    assert "risk_report" in result

    risk_report = result["risk_report"]

    assert risk_report["status"] == "success"
    assert isinstance(risk_report["total_findings"], int)

    # Verify that all risk categories are returned.
    assert isinstance(risk_report["missing_clauses"], list)
    assert isinstance(risk_report["risky_clauses"], list)
    assert isinstance(risk_report["contradictions"], list)

    # Verify that the total matches the number of reported findings.
    expected_total = (
        len(risk_report["missing_clauses"])
        + len(risk_report["risky_clauses"])
        + len(risk_report["contradictions"])
    )

    assert risk_report["total_findings"] == expected_total
