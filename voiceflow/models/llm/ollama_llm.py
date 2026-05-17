"""Ollama local LLM adapter.

Provides integration with locally running Ollama instances.
"""

import json
from typing import Any, AsyncIterator, Dict, List, Optional

import httpx

from voiceflow.models.base import BaseLLM, LLMMessage, LLMResponse


class OllamaLLM(BaseLLM):
    """LLM adapter for local Ollama instances."""

    DEFAULT_BASE_URL = "http://localhost:11434"

    def __init__(
        self,
        model: str = "llama3",
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        """Initialize the Ollama LLM adapter.

        Args:
            model: Model identifier (e.g. 'llama3', 'mistral').
            api_key: Not used by Ollama, kept for interface consistency.
            base_url: Ollama server URL. Defaults to localhost:11434.
            **kwargs: Additional parameters.
        """
        super().__init__(model=model, api_key=api_key, base_url=base_url, **kwargs)
        self.base_url = (base_url or self.DEFAULT_BASE_URL).rstrip("/")
        self.timeout = kwargs.get("timeout", 120)

    @property
    def provider_name(self) -> str:
        """Return the provider name.

        Returns:
            'ollama' string.
        """
        return "ollama"

    async def generate(
        self,
        messages: List[LLMMessage],
        temperature: float = 0.7,
        max_tokens: int = 1024,
        **kwargs: Any,
    ) -> LLMResponse:
        """Generate a response from Ollama.

        Args:
            messages: List of conversation messages.
            temperature: Sampling temperature (0.0 - 2.0).
            max_tokens: Maximum tokens to generate.
            **kwargs: Additional generation parameters.

        Returns:
            LLMResponse with generated content.
        """
        url = f"{self.base_url}/api/chat"
        body = {
            "model": self.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(url, json=body)
            response.raise_for_status()
            data = response.json()

        return LLMResponse(
            content=data.get("message", {}).get("content", ""),
            finish_reason=data.get("done_reason", "stop"),
            usage={
                "prompt_tokens": data.get("prompt_eval_count", 0),
                "completion_tokens": data.get("eval_count", 0),
                "total_tokens": data.get("prompt_eval_count", 0)
                + data.get("eval_count", 0),
            },
            model=self.model,
        )

    async def stream(
        self,
        messages: List[LLMMessage],
        temperature: float = 0.7,
        max_tokens: int = 1024,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        """Stream a response from Ollama.

        Args:
            messages: List of conversation messages.
            temperature: Sampling temperature (0.0 - 2.0).
            max_tokens: Maximum tokens to generate.
            **kwargs: Additional generation parameters.

        Yields:
            Chunks of generated text.
        """
        url = f"{self.base_url}/api/chat"
        body = {
            "model": self.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "stream": True,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream("POST", url, json=body) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.strip():
                        continue
                    try:
                        data = json.loads(line)
                        content = data.get("message", {}).get("content", "")
                        if content:
                            yield content
                        if data.get("done", False):
                            break
                    except (json.JSONDecodeError, KeyError):
                        continue

    def list_models(self) -> List[str]:
        """List known Ollama models.

        Returns:
            List of popular model identifier strings.
        """
        return [
            "llama3",
            "llama3:8b",
            "mistral",
            "codellama",
            "phi3",
            "gemma",
            "qwen2",
        ]
