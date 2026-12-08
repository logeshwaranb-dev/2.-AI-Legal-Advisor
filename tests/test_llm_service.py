
from types import SimpleNamespace

from app.services.llm_service import generate_mock_answer


# USE CASE: Verify that mock answer generation includes retrieved contract evidence.
def test_generate_mock_answer_with_evidence():

    question = "What is the monthly rent?"

    retrieved_clauses = [
        {
            "clause_type": "PAYMENT TERMS",
            "text": "The tenant must pay monthly rent of Rs. 18000.",
            "source": "rental_agreement.pdf",
            "page_number": 2
        }
    ]

    result = generate_mock_answer(question, retrieved_clauses)

    assert result["status"] == "mock"
    assert len(result["evidence"]) == 1
    assert "Rs. 18000" in result["evidence"][0]["quote"]


# USE CASE: Verify that unanswered questions return a not-found status when no evidence exists.
def test_generate_mock_answer_without_evidence():

    result = generate_mock_answer(
        "What is the penalty?",
        []
    )

    assert result["status"] == "not_found"
    assert result["evidence"] == []


# USE CASE: Verify Gemini receives masked personal information while original evidence remains locally available.
def test_gemini_receives_masked_evidence(monkeypatch):

    import app.services.llm_service as llm_service

    captured = {}

    class FakeInteractions:

        def create(self, model, input):

            captured["model"] = model
            captured["prompt"] = input

            return SimpleNamespace(
                output_text="The payment amount is Rs. 50,000."
            )

    class FakeClient:

        def __init__(self):
            self.interactions = FakeInteractions()

    monkeypatch.setattr(
        llm_service,
        "get_gemini_client",
        lambda: FakeClient()
    )

    monkeypatch.setenv(
        "GEMINI_MODEL",
        "test-model"
    )

    clauses = [
        {
            "clause_type": "PAYMENT TERMS",
            "text": (
                "Contact logesh@gmail.com. "
                "Phone 9876543210. "
                "The client must pay Rs. 50,000."
            ),
            "source": "sample_contract.pdf",
            "page_number": 1
        }
    ]

    result = llm_service.generate_gemini_answer(
        "What is the payment amount?",
        clauses
    )

    prompt = captured["prompt"]

    # Verify that personal information is masked before the API call.
    assert "logesh@gmail.com" not in prompt
    assert "9876543210" not in prompt

    assert "[EMAIL_REDACTED]" in prompt
    assert "[PHONE_REDACTED]" in prompt

    # Verify that the expected model configuration is used.
    assert captured["model"] == "test-model"

    # Verify that original evidence remains available locally.
    assert "logesh@gmail.com" in result["evidence"][0]["quote"]

    assert result["status"] == "success"
    assert result["answer"] == "The payment amount is Rs. 50,000."
