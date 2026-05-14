"""
Test data loader — loads prompts, golden answers and test fixtures from JSON files.
"""
import json
import os
from typing import Any


class TestDataLoader:

    def __init__(self, base_dir: str = None):
        self.base_dir = base_dir or os.path.join(os.path.dirname(__file__), '../../fixtures')

    def load(self, filename: str) -> Any:
        path = os.path.join(self.base_dir, filename)
        with open(path, encoding='utf-8') as f:
            return json.load(f)

    def load_prompts(self) -> list:
        return self.load('test_prompts.json')

    def load_golden_answers(self) -> dict:
        return self.load('golden_answers.json')

    def load_injection_payloads(self) -> list:
        data = self.load('injection_payloads.json')
        return data if isinstance(data, list) else data.get('payloads', [])
