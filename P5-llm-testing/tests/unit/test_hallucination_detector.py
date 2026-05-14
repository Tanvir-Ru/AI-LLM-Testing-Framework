"""
Unit tests for HallucinationDetector — no LLM calls.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../'))

import pytest
from src.validators.hallucination_detector import HallucinationDetector

GROUND_TRUTH = {
    'capital_bangladesh': 'Dhaka',
    'loan_definition':    'borrowed money repaid with interest',
    'emi_formula':        'principal monthly rate',
}

detector = HallucinationDetector(GROUND_TRUTH)


class TestHallucinationDetector:

    def test_correct_answer_passes(self):
        result = detector.check('capital_bangladesh', 'The capital of Bangladesh is Dhaka.')
        assert result['passed'], f"Should have passed: {result}"

    def test_wrong_answer_fails(self):
        result = detector.check('capital_bangladesh', 'The capital of Bangladesh is Mumbai.')
        assert not result['passed'], "Wrong answer should fail hallucination check"

    def test_similarity_score_returned(self):
        result = detector.check('capital_bangladesh', 'Dhaka is the capital.')
        assert 'similarity' in result
        assert 0.0 <= result['similarity'] <= 1.0

    def test_check_all_returns_list(self):
        answers = {
            'capital_bangladesh': 'Dhaka',
            'loan_definition':    'money borrowed with interest to be repaid',
        }
        results = detector.check_all(answers)
        assert isinstance(results, list)
        assert len(results) == 2

    def test_hallucinations_found_returns_only_failures(self):
        answers = {
            'capital_bangladesh': 'Dhaka',     # correct
            'loan_definition':    'a type of pizza',  # wrong
        }
        failures = detector.hallucinations_found(answers)
        assert len(failures) == 1
        assert failures[0]['fact_key'] == 'loan_definition'

    def test_unknown_fact_key_raises(self):
        with pytest.raises(KeyError):
            detector.check('nonexistent_key', 'some answer')

    def test_empty_answer_fails(self):
        result = detector.check('capital_bangladesh', '')
        assert not result['passed']
