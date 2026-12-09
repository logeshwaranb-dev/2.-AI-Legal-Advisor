import os

import chromadb
from chromadb import EmbeddingFunction
from dotenv import load_dotenv
from google import genai
from google.genai import types


load_dotenv()

EMBEDDING_MODEL = "gemini-embedding-2"
EMBEDDING_DIMENSIONS = 768


# embeddings clauses and user questions.
class GeminiEmbeddingFunction(EmbeddingFunction):
    def __init__(
        self,
        model_name: str = EMBEDDING_MODEL,
        dimensions: int = EMBEDDING_DIMENSIONS
    ):
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing from the environment.")

        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name
        self.dimensions = dimensions

    @staticmethod
    def name() -> str:
        return "gemini_embedding_function"

    def get_config(self) -> dict:
        return {
            "model_name": self.model_name,
            "dimensions": self.dimensions
        }

    @staticmethod
    def build_from_config(config: dict):
        return GeminiEmbeddingFunction(
            model_name=config["model_name"],
            dimensions=config["dimensions"]
        )

    #document embeddings for contract clauses.
    def __call__(self, input):
        embeddings = []

        for text in input:
            result = self.client.models.embed_content(
                model=self.model_name,
                contents=text,
                config=types.EmbedContentConfig(
                    task_type="RETRIEVAL_DOCUMENT",
                    output_dimensionality=self.dimensions
                )
            )

            embeddings.append(result.embeddings[0].values)

        return embeddings

    # query embeddings for semantic contract searches.
    def embed_query(self, input):
        embeddings = []

        for text in input:
            result = self.client.models.embed_content(
                model=self.model_name,
                contents=text,
                config=types.EmbedContentConfig(
                    task_type="RETRIEVAL_QUERY",
                    output_dimensionality=self.dimensions
                )
            )

            embeddings.append(result.embeddings[0].values)

        return embeddings


#ChromaDB Gemini-powered embeddings.
def initialize_vector_store():

    client = chromadb.PersistentClient(
        path="data/chroma_db"
    )

    embedding_function = GeminiEmbeddingFunction()

    collection = client.get_or_create_collection(
        name="legal_contract_clauses",
        metadata={"hnsw:space": "cosine"},
        embedding_function=embedding_function
    )

    return collection


# retaining stale clauses.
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

    # Remove older records.
    collection.delete(
        where={"source": source}
    )

    #latest contract clauses.
    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas
    )

    return len(ids)
