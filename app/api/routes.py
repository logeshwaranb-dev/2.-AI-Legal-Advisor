
# ============================================================
# PROJECT: AI LEGAL ADVISOR
# MODULE: API Routes
# PURPOSE: Expose contract upload and question-answer APIs.
# ============================================================

import os

from pathlib import Path

from dotenv import load_dotenv
from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

from app.services.contract_processor import process_contract
from app.services.rag_service import retrieve_relevant_clauses
from app.services.llm_service import (
    generate_mock_answer,
    generate_gemini_answer
)


load_dotenv()


router = APIRouter(
    prefix="/contracts",
    tags=["Contract Management"]
)

UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


class ContractQuestionRequest(BaseModel):

    filename: str = Field(
        min_length=1,
        description="Name of the previously uploaded contract."
    )

    question: str = Field(
        min_length=1,
        description="Natural-language question about the contract."
    )

    top_k: int = Field(
        default=3,
        ge=1,
        le=10,
        description="Number of relevant clauses to retrieve."
    )


# USE CASE: Upload a PDF or DOCX contract, process it, and return its summary and risk report.
@router.post("/upload")
async def upload_contract(file: UploadFile = File(...)):

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required."
        )

    allowed_extensions = {".pdf", ".docx"}
    file_extension = Path(file.filename).suffix.lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are supported."
        )

    safe_filename = Path(file.filename).name
    file_path = UPLOAD_DIR / safe_filename

    try:

        file_content = await file.read()

        if not file_content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        file_path.write_bytes(file_content)

        result = process_contract(str(file_path))

        return {
            "message": "Contract uploaded and processed successfully.",
            "result": result
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Contract processing failed. Check the server logs."
        )

    finally:
        await file.close()


# USE CASE: Answer a user's contract question using retrieved evidence and the configured LLM.
@router.post("/ask")
def ask_contract_question(request: ContractQuestionRequest):

    filename = Path(request.filename).name

    if filename != request.filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid contract filename."
        )

    file_path = UPLOAD_DIR / filename

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Uploaded contract was not found."
        )

    llm_mode = os.getenv(
        "LLM_MODE",
        "mock"
    ).strip().lower()

    if llm_mode not in {"mock", "gemini"}:
        raise HTTPException(
            status_code=500,
            detail="Invalid LLM_MODE configuration."
        )

    try:

        retrieved_clauses = retrieve_relevant_clauses(
            question=request.question,
            source=filename,
            top_k=request.top_k
        )

        if not retrieved_clauses:

            return {
                "filename": filename,
                "question": request.question,
                "answer": "Not found in the provided agreement.",
                "evidence": [],
                "status": "not_found"
            }

        if llm_mode == "gemini":

            result = generate_gemini_answer(
                question=request.question,
                retrieved_clauses=retrieved_clauses
            )

        else:

            result = generate_mock_answer(
                question=request.question,
                retrieved_clauses=retrieved_clauses
            )

        return {
            "filename": filename,
            "question": request.question,
            "answer": result["answer"],
            "evidence": result["evidence"],
            "status": result["status"]
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to answer the contract question. Check the server logs."
        )
