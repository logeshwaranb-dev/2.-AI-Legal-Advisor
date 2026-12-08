
from app.database.vector_store import (
    initialize_vector_store,
    store_clauses
)

# USE CASE: Verify that contract clauses can be embedded and stored.
def test_store_contract_clauses():

    sample_clauses = [
        {
            "clause_id": "clause_001",
            "clause_type": "PAYMENT",
            "text": "The tenant must pay monthly rent of Rs. 12000.",
            "page_number": 1,
            "source": "sample_agreement.pdf"
        },
        {
            "clause_id": "clause_002",
            "clause_type": "TERMINATION",
            "text": "Either party may terminate this agreement by giving 30 days written notice.",
            "page_number": 2,
            "source": "sample_agreement.pdf"
        }
    ]

    stored_count = store_clauses(
        sample_clauses,
        "sample_agreement.pdf"
    )

    print("Clauses stored:", stored_count)

    assert stored_count == 2


# USE CASE: Verify that natural-language questions retrieve relevant contract clauses.
def test_search_contract_clauses():

    collection = initialize_vector_store()

    results = collection.query(
        query_texts=["How much rent must the tenant pay?"],
        n_results=1
    )

    print("Search results:", results["documents"])

    assert results["documents"]
    assert "12000" in results["documents"][0][0]
