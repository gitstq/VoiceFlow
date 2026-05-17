"""Aliyun ASR (Automatic Speech Recognition) adapter.

Provides speech-to-text using Aliyun Intelligent Speech Interaction (NLS).
"""

from pathlib import Path
from typing import Any, Dict, Optional

import httpx

from voiceflow.models.base import BaseSTT, STTResult


class AliyunSTT(BaseSTT):
    """STT adapter for Aliyun NLS (Natural Language Service)."""

    def __init__(
        self,
        model: str = "paraformer-v2",
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        """Initialize the Aliyun ASR adapter.

        Args:
            model: Model identifier (e.g. 'paraformer-v2').
            api_key: Aliyun API key / token.
            base_url: Not used, kept for interface consistency.
            **kwargs: Additional parameters (app_key, access_key_secret, region).
        """
        super().__init__(model=model, api_key=api_key, base_url=base_url, **kwargs)
        self.app_key = kwargs.get("app_key", "")
        self.access_key_secret = kwargs.get("access_key_secret", "")
        self.region = kwargs.get("region", "cn-shanghai")
        self.timeout = kwargs.get("timeout", 60)
        self.language = kwargs.get("language", "zh")

    @property
    def provider_name(self) -> str:
        """Return the provider name.

        Returns:
            'aliyun' string.
        """
        return "aliyun"

    async def transcribe(self, audio_data: bytes, **kwargs: Any) -> STTResult:
        """Transcribe audio bytes to text using Aliyun NLS.

        Note: This is a simplified REST API implementation. For production
        real-time transcription, use the WebSocket-based approach with
        the official aliyun-python-sdk-nls package.

        Args:
            audio_data: Raw audio bytes.
            **kwargs: Additional parameters (language, format, sample_rate).

        Returns:
            STTResult with recognized text.
        """
        url = "https://nls-gateway-cn-shanghai.aliyuncs.com/stream/v1/asr"

        data: Dict[str, Any] = {
            "appkey": self.app_key,
            "token": self.api_key,
            "format": kwargs.get("format", "wav"),
            "sample_rate": kwargs.get("sample_rate", 16000),
            "language": kwargs.get("language", self.language),
        }

        files = {
            "file": ("audio.wav", audio_data, "audio/wav"),
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(url, data=data, files=files)
            if response.status_code != 200:
                raise RuntimeError(
                    f"Aliyun ASR failed: {response.status_code} - {response.text}"
                )
            result = response.json()

        return STTResult(
            text=result.get("result", ""),
            confidence=result.get("confidence", 0.0),
            language=self.language,
            duration_ms=int(result.get("duration", 0) * 1000),
        )

    async def transcribe_file(self, file_path: str, **kwargs: Any) -> STTResult:
        """Transcribe an audio file to text using Aliyun NLS.

        Args:
            file_path: Path to the audio file.
            **kwargs: Additional transcription parameters.

        Returns:
            STTResult with recognized text.
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Audio file not found: {file_path}")

        audio_data = path.read_bytes()
        return await self.transcribe(audio_data, **kwargs)
