
# ============================================================
# PROJECT: AI LEGAL ADVISOR
# MODULE: Contract Processor
# PURPOSE: Connect document extraction, clause splitting,
#          vector database storage, and risk analysis.
# ============================================================

from pathlib import Path

from app.services.document_loader import extract_document
from app.services.clause_splitter import split_into_clauses
from app.database.vector_store import store_clauses
from app.services.risk_analyzer import analyze_contract_risks


# USE CASE: Process an uploaded agreement, store searchable clauses, and identify potential contract risks.
def process_contract(file_path: str) -> dict:

    path = Path(file_path)

    # Step 1: Extract text from the uploaded document.
    pages = extract_document(str(path))

    # Step 2: Split extracted text into clauses.
    clauses = split_into_clauses(pages)

    if not clauses:
        raise ValueError("No clauses found in the agreement.")

    # Step 3: Store clauses and generate embeddings.
    stored_count = store_clauses(
        clauses=clauses,
        source=path.name
    )

    # Step 4: Analyze the extracted clauses for potential risks.
    risk_report = analyze_contract_risks(clauses)

    # Step 5: Return processing information and risk findings.
    return {
        "filename": path.name,
        "total_pages": len(pages),
        "total_clauses": len(clauses),
        "stored_clauses": stored_count,
        "risk_report": risk_report,
        "status": "success"
    }
