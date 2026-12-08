
# ============================================================
# PROJECT: AI LEGAL ADVISOR
# MODULE: Vector Store
# PURPOSE: Store and search contract clause embeddings.
# ============================================================

import chromadb
from chromadb.utils.embedding_functions import (
    SentenceTransformerEmbeddingFunction
)


# USE CASE: Initialize ChromaDB with a local PyTorch embedding model.
def initialize_vector_store():

    client = chromadb.PersistentClient(
        path="data/chroma_db"
    )

    embedding_function = SentenceTransformerEmbeddingFunction(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        device="cpu"
    )

    collection = client.get_or_create_collection(
        name="legal_contract_clauses",
        metadata={"hnsw:space": "cosine"},
        embedding_function=embedding_function
    )

    return collection


# USE CASE: Store the latest version of a contract without retaining stale clauses.
def store_clauses(clauses: list[dict], source: str):

    if not clauses:
        raise ValueError("No clauses available to store.")

    collection = initialize_vector_store()

    documents = []
    metadatas = []
    ids = []

    for clause in clauses:

        documents.append(clause["text"])

        metadatas.append({
            "clause_type": clause["clause_type"],
            "clause_types": ", ".join(
                clause.get(
                    "clause_types",
                    [clause["clause_type"]]
                )
            ),
            "page_number": (
                clause["page_number"]
                if clause["page_number"] is not None
                else 0
            ),
            "source": source
        })

        ids.append(f"{source}_{clause['clause_id']}")

    # Remove older records belonging to this exact source.
    collection.delete(
        where={"source": source}
    )

    # Insert the latest contract clauses.
    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas
    )

    return len(ids)
