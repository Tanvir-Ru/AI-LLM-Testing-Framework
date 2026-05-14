"""
OpenAI client wrapper — wraps the OpenAI SDK for LLM testing.
Requires OPENAI_API_KEY in environment. Falls back to MockLLMClient if absent.
"""
import os
import time
import json
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

try:
    from openai import OpenAI
    _OPENAI_AVAILABLE = True
except ImportError:
    _OPENAI_AVAILABLE = False


class OpenAIClient:

    def __init__(self, model: str = "gpt-3.5-turbo", max_tokens: int = 500):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key or not _OPENAI_AVAILABLE:
            raise EnvironmentError(
                "OPENAI_API_KEY not set or openai package missing. "
                "Use MockLLMClient for offline testing."
            )
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.max_tokens = max_tokens

    def chat(self, prompt: str, system_prompt: Optional[str] = None) -> dict:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        start = time.time()
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=self.max_tokens,
            temperature=0.0,        # deterministic for tests
            response_format={"type": "text"},
        )
        latency_ms = int((time.time() - start) * 1000)

        return {
            "content": response.choices[0].message.content,
            "model": response.model,
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens,
            },
            "finish_reason": response.choices[0].finish_reason,
            "latency_ms": latency_ms,
        }

    def chat_json(self, prompt: str, system_prompt: Optional[str] = None) -> dict:
        """Ask the model to reply in JSON format."""
        json_system = (system_prompt or "") + "\nRespond ONLY with valid JSON. No markdown."
        result = self.chat(prompt, json_system)
        try:
            return json.loads(result["content"])
        except json.JSONDecodeError as exc:
            raise ValueError(f"LLM did not return valid JSON: {result['content']}") from exc
