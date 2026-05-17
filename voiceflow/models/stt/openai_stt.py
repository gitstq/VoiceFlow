"""OpenAI Whisper STT adapter.

Provides speech-to-text using OpenAI's Whisper API.
"""

from pathlib import Path
from typing import Any, Dict, Optional

import httpx

from voiceflow.models.base import BaseSTT, STTResult


class OpenAISTT(BaseSTT):
    """STT adapter for OpenAI Whisper API."""

    def __init__(
        self,
        model: str = "whisper-1",
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        """Initialize the OpenAI Whisper STT adapter.

        Args:
            model: Model identifier. Defaults to 'whisper-1'.
            api_key: OpenAI API key.
            base_url: Base URL. Defaults to OpenAI API.
            **kwargs: Additional parameters.
        """
        super().__init__(model=model, api_key=api_key, base_url=base_url, **kwargs)
        self.base_url = (base_url or "https://api.openai.com/v1").rstrip("/")
        self.timeout = kwargs.get("timeout", 60)
        self.language = kwargs.get("language", "zh")

    @property
    def provider_name(self) -> str:
        """Return the provider name.

        Returns:
            'openai' string.
        """
        return "openai"

    async def transcribe(self, audio_data: bytes, **kwargs: Any) -> STTResult:
        """Transcribe audio bytes to text using Whisper.

        Args:
            audio_data: Raw audio bytes.
            **kwargs: Additional parameters (language, response_format, etc.).

        Returns:
            STTResult with recognized text.
        """
        url = f"{self.base_url}/audio/transcriptions"

        data: Dict[str, Any] = {
            "model": self.model,
            "language": kwargs.get("language", self.language),
            "response_format": "verbose_json",
        }

        files = {
            "file": ("audio.wav", audio_data, "audio/wav"),
        }

        headers = {}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                url, headers=headers, data=data, files=files
            )
            response.raise_for_status()
            result = response.json()

        return STTResult(
            text=result.get("text", ""),
            confidence=1.0,
            language=result.get("language", self.language),
            duration_ms=int(result.get("duration", 0) * 1000),
        )

    async def transcribe_file(self, file_path: str, **kwargs: Any) -> STTResult:
        """Transcribe an audio file to text using Whisper.

        Args:
            file_path: Path to the audio file.
            **kwargs: Additional transcription parameters.

        Returns:
            STTResult with recognized text.
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Audio file not found: {file_path}")

        # Determine content type from extension
        suffix = path.suffix.lower()
        content_types = {
            ".wav": "audio/wav",
            ".mp3": "audio/mpeg",
            ".ogg": "audio/ogg",
            ".flac": "audio/flac",
            ".m4a": "audio/mp4",
            ".webm": "audio/webm",
        }
        content_type = content_types.get(suffix, "audio/wav")

        audio_data = path.read_bytes()
        return await self.transcribe(audio_data, **kwargs)
