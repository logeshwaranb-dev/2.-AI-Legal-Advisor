
from docx import Document

from app.services.contract_processor import process_contract
from app.services.rag_service import retrieve_relevant_clauses


# USE CASE: Verify that RAG retrieves the correct evidence for a rent question.
def test_retrieve_rent_clause(tmp_path):

    file_path = tmp_path / "rag_test_agreement.docx"

    document = Document()
    document.add_paragraph("RENTAL AGREEMENT")
    document.add_paragraph("PAYMENT TERMS")
    document.add_paragraph(
        "The tenant must pay monthly rent of Rs. 18000."
    )
    document.add_paragraph("TERMINATION")
    document.add_paragraph(
        "Either party may terminate this agreement with 30 days notice."
    )

    document.save(file_path)

    process_contract(str(file_path))

    results = retrieve_relevant_clauses(
        question="What is the monthly rent?",
        source="rag_test_agreement.docx",
        top_k=2
    )

    print("\nRetrieved clauses:", results)

    assert len(results) > 0
    assert any("18000" in clause["text"] for clause in results)
    assert all(
        clause["source"] == "rag_test_agreement.docx"
        for clause in results
    )
