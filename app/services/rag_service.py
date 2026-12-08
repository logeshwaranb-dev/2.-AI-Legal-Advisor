
# ============================================================
# PROJECT: AI LEGAL ADVISOR
# MODULE: RAG Service
# PURPOSE: Retrieve relevant contract clauses using semantic search.
# ============================================================

from app.database.vector_store import initialize_vector_store


# USE CASE: Retrieve relevant clauses from a contract using a natural-language question.
def retrieve_relevant_clauses(
    question: str,
    source: str,
    top_k: int = 3
) -> list[dict]:

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    if not source.strip():
        raise ValueError("Contract source cannot be empty.")

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    collection = initialize_vector_store()

    results = collection.query(
        query_texts=[question],
        n_results=top_k,
        where={"source": source}
    )

    retrieved_clauses = []

    if not results["documents"] or not results["documents"][0]:
        return retrieved_clauses

    for index, document in enumerate(results["documents"][0]):

        metadata = results["metadatas"][0][index]

        retrieved_clauses.append({
            "text": document,
            "clause_type": metadata.get("clause_type"),
            "page_number": metadata.get("page_number"),
            "source": metadata.get("source")
        })

    return retrieved_clauses
