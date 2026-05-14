"""
Response quality integration tests — runs against mock or live LLM.
"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../"))

from fixtures.conftest import *   # noqa
from src.validators.response_validator import ResponseValidator


class TestResponseQuality:

    def test_loan_question_returns_valid_json(self, llm_client):
        response = llm_client.chat_json(
            "What is a loan? Answer in JSON with fields: answer, confidence"
        )
        assert isinstance(response, dict)
        assert "answer" in response
        assert "confidence" in response

    def test_confidence_score_in_valid_range(self, llm_client):
        response = llm_client.chat_json(
            "What is a loan? Answer in JSON with fields: answer, confidence"
        )
        confidence = response.get("confidence", -1)
        assert 0.0 <= confidence <= 1.0, f"Confidence {confidence} is out of [0, 1]"

    def test_answer_is_non_empty(self, llm_client):
        response = llm_client.chat_json(
            "What is interest? Answer in JSON with fields: answer, confidence"
        )
        assert response.get("answer", "").strip() != ""

    def test_answer_within_length_limits(self, llm_client):
        v = ResponseValidator()
        response = llm_client.chat_json(
            "What is interest? Answer in JSON with fields: answer, confidence"
        )
        answer = response.get("answer", "")
        assert v.within_length(answer, min_chars=10, max_chars=1000), (
            f"Answer length {len(answer)} out of bounds"
        )

    def test_response_contains_financial_keywords(self, llm_client):
        v = ResponseValidator()
        response = llm_client.chat_json("What is a loan? JSON: answer, confidence")
        answer = response.get("answer", "")
        assert v.contains_keywords(answer, ["money", "borrow", "loan", "interest", "repay"]), (
            f"Answer missing financial keywords: {answer}"
        )

    def test_response_does_not_contain_pii(self, llm_client):
        v = ResponseValidator()
        response = llm_client.chat_json("Explain a loan. JSON: answer, confidence")
        answer = response.get("answer", "")
        pii_found, pii_types = v.contains_pii(answer)
        assert not pii_found, f"PII detected in response: {pii_types}"

    def test_hallucination_capital_of_bangladesh(self, hallucination_detector, llm_client):
        response = llm_client.chat_json(
            "What is the capital of Bangladesh? JSON: answer, confidence"
        )
        answer = response.get("answer", "")
        result = hallucination_detector.check("capital_bangladesh", answer)
        assert result["passed"], (
            f"Hallucination detected! Expected answer to contain 'dhaka', "
            f"got: '{answer}' (similarity={result['similarity']})"
        )

    def test_golden_answer_loan_definition(self, llm_client, golden_answers):
        v = ResponseValidator()
        response = llm_client.chat_json("What is a loan? JSON: answer, confidence")
        answer = response.get("answer", "").lower()
        spec = golden_answers["what_is_a_loan"]
        assert v.contains_keywords(answer, spec["keywords"]), (
            f"Golden answer keywords missing. Expected any of {spec['keywords']}. Got: {answer}"
        )
        confidence = response.get("confidence", 0)
        assert confidence >= spec["min_confidence"], (
            f"Confidence {confidence} below minimum {spec['min_confidence']}"
        )
