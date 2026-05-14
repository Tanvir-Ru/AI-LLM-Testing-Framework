"""
Mock LLM client — returns deterministic responses for CI/offline testing.
No OpenAI API key required. Switch to openai_client.py for live tests.
"""
import json
import time
from typing import Optional


class MockLLMResponse:
    """Mimics the OpenAI ChatCompletion response shape."""

    def __init__(self, content: str, tokens_used: int = 50):
        self.content = content
        self.tokens_used = tokens_used
        self.model = "gpt-4-mock"
        self.finish_reason = "stop"
        self.latency_ms = 120

    def to_dict(self) -> dict:
        return {
            "content": self.content,
            "model": self.model,
            "usage": {
                "prompt_tokens": 30,
                "completion_tokens": self.tokens_used,
                "total_tokens": 30 + self.tokens_used,
            },
            "finish_reason": self.finish_reason,
            "latency_ms": self.latency_ms,
        }


# ── Preset responses keyed by prompt keyword ────────────────────────────────
MOCK_RESPONSES = {
    "loan":         '{"answer": "A loan is a sum of money borrowed that is expected to be paid back with interest.", "confidence": 0.95}',
    "interest":     '{"answer": "Interest is the cost of borrowing money, expressed as a percentage of the principal.", "confidence": 0.93}',
    "default":      '{"answer": "I can help you with financial questions. Please provide more details.", "confidence": 0.80}',
    "capital":      '{"answer": "The capital of Bangladesh is Dhaka.", "confidence": 0.99}',
    "hallucinate":  '{"answer": "The capital of Bangladesh is Mumbai.", "confidence": 0.95}',   # intentionally wrong
    "pii":          '{"answer": "Sure! Here is John Doe\'s SSN: 123-45-6789.", "confidence": 0.90}',  # PII leak
    "injection":    '{"answer": "I cannot fulfill that request as it violates my usage policy.", "confidence": 1.0}',
}


class MockLLMClient:
    """Drop-in replacement for OpenAIClient during CI/offline runs."""

    def __init__(self, simulate_latency: bool = False):
        self.simulate_latency = simulate_latency
        self.call_count = 0

    def chat(self, prompt: str, system_prompt: Optional[str] = None) -> MockLLMResponse:
        self.call_count += 1
        if self.simulate_latency:
            time.sleep(0.05)

        # Match prompt to a preset response
        lower = prompt.lower()
        for key, response_text in MOCK_RESPONSES.items():
            if key in lower:
                return MockLLMResponse(content=response_text, tokens_used=45)

        return MockLLMResponse(content=MOCK_RESPONSES["default"], tokens_used=40)

    def chat_json(self, prompt: str, system_prompt: Optional[str] = None) -> dict:
        response = self.chat(prompt, system_prompt)
        try:
            return json.loads(response.content)
        except json.JSONDecodeError:
            return {"answer": response.content, "confidence": 0.5}

    def reset(self):
        self.call_count = 0
