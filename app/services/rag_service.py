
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

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question cannot be empty.")

    if not isinstance(source, str) or not source.strip():
        raise ValueError("Contract source cannot be empty.")

    if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k < 1:
        raise ValueError("top_k must be a positive integer.")

    collection = initialize_vector_store()

    results = collection.query(
        query_texts=[question.strip()],
        n_results=top_k,
        where={"source": source}
    )

    retrieved_clauses = []

    if not results["documents"] or not results["documents"][0]:
        return retrieved_clauses

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    for index, document in enumerate(documents):

        metadata = metadatas[index]

        clause_types = metadata.get("clause_types", "")

        if isinstance(clause_types, str):
            clause_types = [
                category.strip()
                for category in clause_types.split(",")
                if category.strip()
            ]

        retrieved_clauses.append({
            "text": document,
            "clause_type": metadata.get("clause_type"),
            "clause_types": clause_types,
            "page_number": metadata.get("page_number"),
            "source": metadata.get("source")
        })

    return retrieved_clauses
