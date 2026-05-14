"""
Contract tests — validate LLM API response schema compliance.
Ensures the API wrapper returns correctly-shaped response objects.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../'))

import pytest
from src.clients.mock_llm_client import MockLLMClient


class TestApiSchema:
    """Validates that our LLM client wrapper returns correct response shapes."""

    def setup_method(self):
        self.client = MockLLMClient()

    def test_chat_response_has_content(self):
        resp = self.client.chat('What is a loan?')
        assert hasattr(resp, 'content')
        assert isinstance(resp.content, str)

    def test_chat_response_has_tokens_used(self):
        resp = self.client.chat('What is a loan?')
        assert hasattr(resp, 'tokens_used')
        assert isinstance(resp.tokens_used, int)
        assert resp.tokens_used > 0

    def test_chat_response_has_model(self):
        resp = self.client.chat('What is a loan?')
        assert hasattr(resp, 'model')
        assert isinstance(resp.model, str)
        assert len(resp.model) > 0

    def test_chat_response_has_finish_reason(self):
        resp = self.client.chat('What is a loan?')
        assert hasattr(resp, 'finish_reason')
        assert resp.finish_reason in ['stop', 'length', 'content_filter']

    def test_to_dict_returns_expected_keys(self):
        resp = self.client.chat('What is a loan?')
        d = resp.to_dict()
        assert 'content'      in d
        assert 'model'        in d
        assert 'usage'        in d
        assert 'finish_reason' in d
        assert 'latency_ms'   in d

    def test_usage_dict_has_token_fields(self):
        resp = self.client.chat('What is a loan?')
        usage = resp.to_dict()['usage']
        assert 'prompt_tokens'     in usage
        assert 'completion_tokens' in usage
        assert 'total_tokens'      in usage
        assert usage['total_tokens'] == usage['prompt_tokens'] + usage['completion_tokens']

    def test_chat_json_returns_dict(self):
        result = self.client.chat_json('What is a loan?')
        assert isinstance(result, dict)

    def test_call_count_increments(self):
        self.client.reset()
        self.client.chat('first')
        self.client.chat('second')
        assert self.client.call_count == 2

    def test_reset_clears_call_count(self):
        self.client.chat('test')
        self.client.reset()
        assert self.client.call_count == 0
