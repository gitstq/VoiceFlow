"""Aliyun TTS adapter.

Provides integration with Aliyun Intelligent Speech Interaction (NLS) for TTS.
"""

from typing import Any, Dict, List, Optional

import httpx

from voiceflow.models.base import BaseTTS, TTSConfig, TTSResult


class AliyunTTS(BaseTTS):
    """TTS adapter for Aliyun NLS (Natural Language Service)."""

    DEFAULT_APP_KEY = ""

    def __init__(
        self,
        voice: str = "zhixiaoxia",
        api_key: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        """Initialize the Aliyun TTS adapter.

        Args:
            voice: Voice identifier (e.g. 'zhixiaoxia', 'zhiyan').
            api_key: Aliyun API key / AccessKey ID.
            **kwargs: Additional parameters (app_key, access_key_secret, region).
        """
        super().__init__(voice=voice, api_key=api_key, **kwargs)
        self.app_key = kwargs.get("app_key", self.DEFAULT_APP_KEY)
        self.access_key_secret = kwargs.get("access_key_secret", "")
        self.region = kwargs.get("region", "cn-shanghai")
        self.timeout = kwargs.get("timeout", 30)

    @property
    def provider_name(self) -> str:
        """Return the provider name.

        Returns:
            'aliyun' string.
        """
        return "aliyun"

    async def synthesize(self, text: str, config: Optional[TTSConfig] = None) -> TTSResult:
        """Synthesize speech from text using Aliyun NLS.

        Note: This is a simplified implementation. For production use,
        consider using the official aliyun-python-sdk-nls package which
        handles WebSocket-based real-time streaming properly.

        Args:
            text: Text to synthesize.
            config: Optional TTS configuration overrides.

        Returns:
            TTSResult with audio data.
        """
        voice = (config.voice if config else None) or self.voice
        format_str = "wav"
        sample_rate = 16000

        # Use the REST API for simple synthesis
        url = f"https://nls-gateway-cn-shanghai.aliyuncs.com/stream/v1/tts"

        params = {
            "appkey": self.app_key,
            "token": self.api_key,
            "text": text,
            "format": format_str,
            "sample_rate": sample_rate,
            "voice": voice,
        }

        if config:
            if config.speed != 1.0:
                params["speech_rate"] = int(config.speed * 100)
            if config.pitch != 1.0:
                params["pitch_rate"] = int(config.pitch * 100)

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(url, params=params)
            if response.status_code != 200:
                raise RuntimeError(
                    f"Aliyun TTS synthesis failed: {response.status_code} - {response.text}"
                )
            audio_data = response.content

        duration_ms = len(audio_data) // (sample_rate * 2) * 1000

        return TTSResult(
            audio_data=audio_data,
            duration_ms=duration_ms,
            format=format_str,
        )

    def list_voices(self) -> List[Dict[str, str]]:
        """List available Aliyun TTS voices.

        Returns:
            List of voice dictionaries with 'id' and 'name' keys.
        """
        return [
            {"id": "zhixiaoxia", "name": "Xiaoxia (Female, zh)"},
            {"id": "zhiyan", "name": "Zhiyan (Female, zh)"},
            {"id": "zhimi", "name": "Zhimi (Female, zh)"},
            {"id": "zhiyan_emo", "name": "Zhiyan Emotional (Female, zh)"},
            {"id": "zhida", "name": "Zhida (Male, zh)"},
            {"id": "zhimiao_emo", "name": "Zhimiao Emotional (Female, zh)"},
        ]
