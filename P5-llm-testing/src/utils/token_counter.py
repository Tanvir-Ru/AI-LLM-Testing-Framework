"""
Token counter — estimates token usage and cost for LLM API calls.
Uses tiktoken for OpenAI-compatible models.
"""
try:
    import tiktoken
    _TIKTOKEN = True
except ImportError:
    _TIKTOKEN = False


COST_PER_1K_TOKENS = {
    'gpt-4':           {'input': 0.03,   'output': 0.06},
    'gpt-4-turbo':     {'input': 0.01,   'output': 0.03},
    'gpt-3.5-turbo':   {'input': 0.0005, 'output': 0.0015},
    'claude-3-sonnet': {'input': 0.003,  'output': 0.015},
}


class TokenCounter:

    def __init__(self, model: str = 'gpt-3.5-turbo'):
        self.model = model
        if _TIKTOKEN:
            try:
                self.enc = tiktoken.encoding_for_model(model)
            except KeyError:
                self.enc = tiktoken.get_encoding('cl100k_base')
        else:
            self.enc = None

    def count(self, text: str) -> int:
        """Count tokens in a string."""
        if self.enc:
            return len(self.enc.encode(text))
        # Rough estimate: ~4 chars per token
        return len(text) // 4

    def estimate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """Estimate cost in USD for given token counts."""
        rates = COST_PER_1K_TOKENS.get(self.model, {'input': 0.002, 'output': 0.002})
        return (input_tokens * rates['input'] + output_tokens * rates['output']) / 1000

    def assert_under_budget(self, text: str, max_tokens: int = 500):
        """Assert a response is within token budget — raises AssertionError if exceeded."""
        count = self.count(text)
        assert count <= max_tokens, (
            f"Response used {count} tokens, exceeds budget of {max_tokens}. "
            f"Snippet: {text[:100]}..."
        )
        return count
