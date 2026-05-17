"""OpenAI-compatible LLM adapter.

Works with OpenAI, DeepSeek, and any OpenAI-compatible API.
"""

import json
from typing import Any, AsyncIterator, Dict, List, Optional

import httpx

from voiceflow.models.base import BaseLLM, LLMMessage, LLMResponse


class OpenAILLM(BaseLLM):
    """LLM adapter for OpenAI-compatible APIs.

    Supports OpenAI, DeepSeek, and any service implementing the
    OpenAI chat completions API format.
    """

    def __init__(
        self,
        model: str = "gpt-4o-mini",
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        """Initialize the OpenAI-compatible LLM adapter.

        Args:
            model: Model identifier (e.g. 'gpt-4o-mini', 'deepseek-chat').
            api_key: API key for authentication.
            base_url: Base URL. Defaults to OpenAI API.
            **kwargs: Additional parameters (timeout, etc.).
        """
        super().__init__(model=model, api_key=api_key, base_url=base_url, **kwargs)
        self.base_url = (base_url or "https://api.openai.com/v1").rstrip("/")
        self.timeout = kwargs.get("timeout", 60)

    @property
    def provider_name(self) -> str:
        """Return the provider name.

        Returns:
            'openai' string.
        """
        return "openai"

    def _build_headers(self) -> Dict[str, str]:
        """Build request headers.

        Returns:
            Dictionary of HTTP headers.
        """
        headers = {
            "Content-Type": "application/json",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def _build_body(
        self,
        messages: List[LLMMessage],
        temperature: float,
        max_tokens: int,
        stream: bool = False,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Build the request body.

        Args:
            messages: Conversation messages.
            temperature: Sampling temperature.
            max_tokens: Maximum tokens to generate.
            stream: Whether to stream the response.
            **kwargs: Additional parameters.

        Returns:
            Request body dictionary.
        """
        return {
            "model": self.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": stream,
            **kwargs,
        }

    async def generate(
        self,
        messages: List[LLMMessage],
        temperature: float = 0.7,
        max_tokens: int = 1024,
        **kwargs: Any,
    ) -> LLMResponse:
        """Generate a response from the OpenAI-compatible API.

        Args:
            messages: List of conversation messages.
            temperature: Sampling temperature (0.0 - 2.0).
            max_tokens: Maximum tokens to generate.
            **kwargs: Additional generation parameters.

        Returns:
            LLMResponse with generated content.
        """
        url = f"{self.base_url}/chat/completions"
        body = self._build_body(messages, temperature, max_tokens, stream=False, **kwargs)

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                url, headers=self._build_headers(), json=body
            )
            response.raise_for_status()
            data = response.json()

        choice = data["choices"][0]
        usage = data.get("usage", {})
        return LLMResponse(
            content=choice["message"]["content"],
            finish_reason=choice.get("finish_reason", "stop"),
            usage={
                "prompt_tokens": usage.get("prompt_tokens", 0),
                "completion_tokens": usage.get("completion_tokens", 0),
                "total_tokens": usage.get("total_tokens", 0),
            },
            model=data.get("model", self.model),
        )

    async def stream(
        self,
        messages: List[LLMMessage],
        temperature: float = 0.7,
        max_tokens: int = 1024,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        """Stream a response from the OpenAI-compatible API.

        Args:
            messages: List of conversation messages.
            temperature: Sampling temperature (0.0 - 2.0).
            max_tokens: Maximum tokens to generate.
            **kwargs: Additional generation parameters.

        Yields:
            Chunks of generated text.
        """
        url = f"{self.base_url}/chat/completions"
        body = self._build_body(messages, temperature, max_tokens, stream=True, **kwargs)

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream(
                "POST", url, headers=self._build_headers(), json=body
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    data_str = line[6:]
                    if data_str.strip() == "[DONE]":
                        break
                    try:
                        data = json.loads(data_str)
                        delta = data["choices"][0].get("delta", {})
                        content = delta.get("content", "")
                        if content:
                            yield content
                    except (json.JSONDecodeError, KeyError, IndexError):
                        continue

    def list_models(self) -> List[str]:
        """List known OpenAI-compatible models.

        Returns:
            List of model identifier strings.
        """
        return [
            "gpt-4o",
            "gpt-4o-mini",
            "gpt-4-turbo",
            "gpt-3.5-turbo",
            "deepseek-chat",
            "deepseek-reasoner",
        ]
