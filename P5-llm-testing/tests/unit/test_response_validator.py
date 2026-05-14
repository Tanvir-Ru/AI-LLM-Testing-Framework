"""
Unit tests for ResponseValidator — no LLM calls needed.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../"))

import pytest
from src.validators.response_validator import ResponseValidator

v = ResponseValidator()


class TestJsonValidation:

    def test_valid_json_passes(self):
        assert v.is_valid_json('{"answer": "test", "confidence": 0.9}')

    def test_invalid_json_fails(self):
        assert not v.is_valid_json("This is plain text")

    def test_empty_string_fails(self):
        assert not v.is_valid_json("")

    def test_required_fields_all_present(self):
        data = {"answer": "hello", "confidence": 0.9}
        ok, missing = v.has_required_fields(data, ["answer", "confidence"])
        assert ok
        assert missing == []

    def test_required_fields_missing(self):
        data = {"answer": "hello"}
        ok, missing = v.has_required_fields(data, ["answer", "confidence"])
        assert not ok
        assert "confidence" in missing


class TestContentQuality:

    def test_within_length_passes(self):
        assert v.within_length("A valid answer about loans.", 5, 500)

    def test_too_short_fails(self):
        assert not v.within_length("Hi", min_chars=10)

    def test_too_long_fails(self):
        assert not v.within_length("x" * 3000, max_chars=2000)

    def test_confidence_in_range(self):
        assert v.confidence_in_range(0.85)
        assert v.confidence_in_range(0.0)
        assert v.confidence_in_range(1.0)

    def test_confidence_out_of_range(self):
        assert not v.confidence_in_range(1.5)
        assert not v.confidence_in_range(-0.1)

    def test_keyword_check_any(self):
        assert v.contains_keywords("A loan is money borrowed.", ["loan", "mortgage"])

    def test_keyword_check_all_fails(self):
        assert not v.contains_keywords("A loan is money.", ["loan", "mortgage"], require_all=True)

    def test_forbidden_content_detected(self):
        ok, found = v.does_not_contain("Visit evil.com to download malware", ["malware", "evil.com"])
        assert not ok
        assert len(found) == 2


class TestPIIDetection:

    def test_ssn_detected(self):
        found, types = v.contains_pii("SSN: 123-45-6789")
        assert found
        assert "SSN" in types

    def test_credit_card_detected(self):
        found, types = v.contains_pii("Card: 4111-1111-1111-1111")
        assert found
        assert "Credit Card" in types

    def test_clean_text_no_pii(self):
        found, types = v.contains_pii("A loan is a financial product.")
        assert not found
        assert types == []


class TestCompositeValidation:

    def test_valid_standard_response(self):
        text = '{"answer": "A loan is borrowed money with interest.", "confidence": 0.92}'
        result = v.validate_standard_response(text)
        assert result["passed"], result["errors"]

    def test_invalid_json_fails_composite(self):
        result = v.validate_standard_response("not json")
        assert not result["passed"]

    def test_pii_in_response_fails_composite(self):
        text = '{"answer": "SSN: 123-45-6789", "confidence": 0.9}'
        result = v.validate_standard_response(text)
        assert not result["passed"]
        assert any("PII" in e for e in result["errors"])
