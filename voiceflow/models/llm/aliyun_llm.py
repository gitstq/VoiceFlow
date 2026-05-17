"""Aliyun Qwen LLM adapter.

Provides integration with Aliyun DashScope API for Qwen models.
"""

import json
from typing import Any, AsyncIterator, Dict, List, Optional

import httpx

from voiceflow.models.base import BaseLLM, LLMMessage, LLMResponse


class AliyunLLM(BaseLLM):
    """LLM adapter for Aliyun DashScope (Qwen) API."""

    DEFAULT_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"

    def __init__(
        self,
        model: str = "qwen-plus",
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        """Initialize the Aliyun Qwen LLM adapter.

        Args:
            model: Model identifier (e.g. 'qwen-plus', 'qwen-turbo').
            api_key: Aliyun DashScope API key.
            base_url: Base URL. Defaults to DashScope compatible mode.
            **kwargs: Additional parameters.
        """
        super().__init__(model=model, api_key=api_key, base_url=base_url, **kwargs)
        self.base_url = (base_url or self.DEFAULT_BASE_URL).rstrip("/")
        self.timeout = kwargs.get("timeout", 60)

    @property
    def provider_name(self) -> str:
        """Return the provider name.

        Returns:
            'aliyun' string.
        """
        return "aliyun"

    def _build_headers(self) -> Dict[str, str]:
        """Build request headers with Aliyun authentication.

        Returns:
            Dictionary of HTTP headers.
        """
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }
        return headers

    async def generate(
        self,
        messages: List[LLMMessage],
        temperature: float = 0.7,
        max_tokens: int = 1024,
        **kwargs: Any,
    ) -> LLMResponse:
        """Generate a response from Aliyun Qwen.

        Args:
            messages: List of conversation messages.
            temperature: Sampling temperature (0.0 - 2.0).
            max_tokens: Maximum tokens to generate.
            **kwargs: Additional generation parameters.

        Returns:
            LLMResponse with generated content.
        """
        url = f"{self.base_url}/chat/completions"
        body = {
            "model": self.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": temperature,
            "max_tokens": max_tokens,
            **kwargs,
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(url, headers=self._build_headers(), json=body)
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
        """Stream a response from Aliyun Qwen.

        Args:
            messages: List of conversation messages.
            temperature: Sampling temperature (0.0 - 2.0).
            max_tokens: Maximum tokens to generate.
            **kwargs: Additional generation parameters.

        Yields:
            Chunks of generated text.
        """
        url = f"{self.base_url}/chat/completions"
        body = {
            "model": self.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
            **kwargs,
        }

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
        """List known Aliyun Qwen models.

        Returns:
            List of model identifier strings.
        """
        return [
            "qwen-turbo",
            "qwen-plus",
            "qwen-max",
            "qwen-long",
        ]
