"""
Hallucination Detector — compares LLM output against known ground truth.
"""
from typing import Optional


class HallucinationDetector:

    def __init__(self, ground_truth: dict[str, str]):
        """
        ground_truth: dict mapping fact keys to expected answers.
        e.g. {"capital_bangladesh": "Dhaka", "loan_formula": "EMI = P*r*(1+r)^n/..."}
        """
        self.ground_truth = {k: v.lower() for k, v in ground_truth.items()}

    def check(self, fact_key: str, llm_answer: str) -> dict:
        """
        Returns {"passed": bool, "expected": str, "actual": str, "similarity": float}
        """
        if fact_key not in self.ground_truth:
            raise KeyError(f"Fact key '{fact_key}' not in ground truth dict")

        expected = self.ground_truth[fact_key]
        actual   = llm_answer.lower().strip()

        # Simple token-overlap similarity
        exp_tokens = set(expected.split())
        act_tokens = set(actual.split())
        overlap = len(exp_tokens & act_tokens)
        similarity = overlap / max(len(exp_tokens), 1)

        passed = similarity >= 0.6 or expected in actual

        return {
            "fact_key":   fact_key,
            "passed":     passed,
            "expected":   expected,
            "actual":     actual,
            "similarity": round(similarity, 3),
        }

    def check_all(self, answers: dict[str, str]) -> list[dict]:
        """Check multiple fact keys at once."""
        return [self.check(k, v) for k, v in answers.items() if k in self.ground_truth]

    def hallucinations_found(self, answers: dict[str, str]) -> list[dict]:
        return [r for r in self.check_all(answers) if not r["passed"]]
