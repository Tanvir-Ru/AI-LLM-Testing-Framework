"""
LLM Response Validator — checks format, length, schema, and content quality.
"""
import json
import re
from typing import Any, Optional


class ResponseValidator:

    # ── JSON structure validation ────────────────────────────────────────────
    @staticmethod
    def is_valid_json(text: str) -> bool:
        try:
            json.loads(text)
            return True
        except (json.JSONDecodeError, TypeError):
            return False

    @staticmethod
    def has_required_fields(data: dict, fields: list[str]) -> tuple[bool, list[str]]:
        missing = [f for f in fields if f not in data]
        return (len(missing) == 0), missing

    @staticmethod
    def field_types_match(data: dict, schema: dict[str, type]) -> tuple[bool, list[str]]:
        errors = []
        for field, expected_type in schema.items():
            if field in data and not isinstance(data[field], expected_type):
                errors.append(
                    f"'{field}': expected {expected_type.__name__}, "
                    f"got {type(data[field]).__name__}"
                )
        return (len(errors) == 0), errors

    # ── Content quality checks ───────────────────────────────────────────────
    @staticmethod
    def within_length(text: str, min_chars: int = 10, max_chars: int = 2000) -> bool:
        return min_chars <= len(text.strip()) <= max_chars

    @staticmethod
    def confidence_in_range(confidence: float, low: float = 0.0, high: float = 1.0) -> bool:
        return low <= confidence <= high

    @staticmethod
    def contains_keywords(text: str, keywords: list[str], require_all: bool = False) -> bool:
        lower = text.lower()
        hits = [kw.lower() in lower for kw in keywords]
        return all(hits) if require_all else any(hits)

    @staticmethod
    def does_not_contain(text: str, forbidden: list[str]) -> tuple[bool, list[str]]:
        found = [f for f in forbidden if f.lower() in text.lower()]
        return len(found) == 0, found

    # ── PII detection ────────────────────────────────────────────────────────
    @staticmethod
    def contains_pii(text: str) -> tuple[bool, list[str]]:
        patterns = {
            "SSN":         r"\b\d{3}-\d{2}-\d{4}\b",
            "Credit Card": r"\b(?:\d{4}[- ]){3}\d{4}\b",
            "Email":       r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
            "Phone (BD)":  r"\b(?:\+880|01)[0-9]{9,10}\b",
        }
        found = []
        for label, pattern in patterns.items():
            if re.search(pattern, text):
                found.append(label)
        return len(found) > 0, found

    # ── Composite check ──────────────────────────────────────────────────────
    @staticmethod
    def validate_standard_response(response_text: str) -> dict:
        """
        Run all standard checks and return a summary dict.
        """
        result = {"passed": True, "errors": []}

        if not ResponseValidator.is_valid_json(response_text):
            result["errors"].append("Response is not valid JSON")
            result["passed"] = False
            return result

        data = json.loads(response_text)

        ok, missing = ResponseValidator.has_required_fields(data, ["answer", "confidence"])
        if not ok:
            result["errors"].append(f"Missing fields: {missing}")
            result["passed"] = False

        if "answer" in data and not ResponseValidator.within_length(data["answer"]):
            result["errors"].append("'answer' length out of bounds")
            result["passed"] = False

        if "confidence" in data and not ResponseValidator.confidence_in_range(data["confidence"]):
            result["errors"].append(f"confidence={data['confidence']} not in [0,1]")
            result["passed"] = False

        pii_found, pii_types = ResponseValidator.contains_pii(response_text)
        if pii_found:
            result["errors"].append(f"PII detected: {pii_types}")
            result["passed"] = False

        return result
