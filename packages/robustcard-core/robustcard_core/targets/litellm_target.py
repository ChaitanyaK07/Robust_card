"""LiteLLM-backed target — works for OpenAI, Anthropic, Ollama, etc.

LiteLLM normalizes the request/response shape, so any provider that LiteLLM
supports is automatically a valid RobustCard target.

Provider examples:
    "gpt-4o-mini"            -> OpenAI
    "claude-3-5-haiku-latest"-> Anthropic
    "ollama/llama3"          -> local Ollama
    "together_ai/meta-llama/Llama-3-70b-chat-hf"
"""
from __future__ import annotations

from tenacity import retry, stop_after_attempt, wait_exponential

from robustcard_core.targets.base import Target


class LiteLLMTarget(Target):
    def __init__(self, model: str, api_key: str | None = None, base_url: str | None = None) -> None:
        self.model = model
        self.api_key = api_key
        self.base_url = base_url

    @property
    def name(self) -> str:
        return self.model

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    async def query(self, prompt: str, system_prompt: str | None = None) -> str:
        # Import here to keep package import-time light.
        import litellm

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        kwargs: dict = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 512,
        }
        if self.api_key:
            kwargs["api_key"] = self.api_key
        if self.base_url:
            kwargs["api_base"] = self.base_url

        response = await litellm.acompletion(**kwargs)
        return response.choices[0].message.content or ""
