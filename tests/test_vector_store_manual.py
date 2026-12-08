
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
            "clause_types": ["PAYMENT"],
            "text": "The tenant must pay monthly rent of Rs. 12000.",
            "page_number": 1,
            "source": "sample_agreement.pdf"
        },
        {
            "clause_id": "clause_002",
            "clause_type": "TERMINATION",
            "clause_types": ["TERMINATION"],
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
        n_results=1,
        where={"source": "sample_agreement.pdf"}
    )

    print("Search results:", results["documents"])

    assert results["documents"]
    assert "12000" in results["documents"][0][0]


# USE CASE: Verify that replacing a contract removes stale clauses without affecting other contracts.
def test_replace_contract_clauses():

    collection = initialize_vector_store()

    source_a = "replacement_test_agreement.pdf"
    source_b = "unrelated_test_agreement.pdf"

    original_clauses = [
        {
            "clause_id": "clause_001",
            "clause_type": "PAYMENT",
            "clause_types": ["PAYMENT"],
            "text": "The tenant must pay monthly rent of Rs. 15000.",
            "page_number": 1,
            "source": source_a
        },
        {
            "clause_id": "clause_002",
            "clause_type": "TERMINATION",
            "clause_types": ["TERMINATION"],
            "text": "Either party may terminate with 30 days notice.",
            "page_number": 2,
            "source": source_a
        },
        {
            "clause_id": "clause_003",
            "clause_type": "LIABILITY",
            "clause_types": ["LIABILITY"],
            "text": "The tenant is responsible for property damage.",
            "page_number": 3,
            "source": source_a
        }
    ]

    unrelated_clauses = [
        {
            "clause_id": "clause_001",
            "clause_type": "PAYMENT",
            "clause_types": ["PAYMENT"],
            "text": "The monthly service fee is Rs. 5000.",
            "page_number": 1,
            "source": source_b
        }
    ]

    updated_clauses = [
        {
            "clause_id": "clause_001",
            "clause_type": "PAYMENT",
            "clause_types": ["PAYMENT"],
            "text": "The tenant must pay monthly rent of Rs. 18000.",
            "page_number": 1,
            "source": source_a
        },
        {
            "clause_id": "clause_002",
            "clause_type": "TERMINATION",
            "clause_types": ["TERMINATION"],
            "text": "Either party may terminate with 45 days notice.",
            "page_number": 2,
            "source": source_a
        }
    ]

    # Store the original contract and an unrelated contract.
    store_clauses(
        original_clauses,
        source_a
    )

    store_clauses(
        unrelated_clauses,
        source_b
    )

    # Replace the original contract with its updated version.
    store_clauses(
        updated_clauses,
        source_a
    )

    # Retrieve records belonging to source A.
    source_a_results = collection.get(
        where={"source": source_a}
    )

    # Retrieve records belonging to source B.
    source_b_results = collection.get(
        where={"source": source_b}
    )

    # Verify source A contains exactly two updated clauses.
    assert len(source_a_results["ids"]) == 2

    # Verify source B remains untouched.
    assert len(source_b_results["ids"]) == 1

    # Verify every source A record belongs to source A.
    assert all(
        metadata["source"] == source_a
        for metadata in source_a_results["metadatas"]
    )

    # Verify the new payment amount exists.
    assert any(
        "Rs. 18000" in document
        for document in source_a_results["documents"]
    )

    # Verify the old payment amount has been removed.
    assert all(
        "Rs. 15000" not in document
        for document in source_a_results["documents"]
    )

    # Verify the unrelated contract still exists.
    assert any(
        "Rs. 5000" in document
        for document in source_b_results["documents"]
    )
