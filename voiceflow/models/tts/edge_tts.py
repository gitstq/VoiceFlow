"""Edge TTS adapter.

Uses Microsoft Edge's online TTS service. Free, no API key required.
Implements a minimal HTTP-based approach using the edge-tts compatible API.
"""

import asyncio
import struct
from typing import Any, Dict, List, Optional

import httpx

from voiceflow.models.base import BaseTTS, TTSConfig, TTSResult


class EdgeTTS(BaseTTS):
    """TTS adapter using Microsoft Edge's online TTS service.

    This adapter is free and requires no API key. It uses the same
    backend as the edge-tts Python package but with a minimal implementation.
    """

    VOICE_URL = "https://speech.platform.bing.com/consumer/speech/synthesize/readaloud/edge/v1"
    TRUSTED_TOKEN_URL = "https://edge.microsoft.com/ctrfeservice/v3.1/trustedtoken"

    def __init__(
        self,
        voice: str = "zh-CN-XiaoxiaoNeural",
        api_key: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        """Initialize the Edge TTS adapter.

        Args:
            voice: Voice identifier (e.g. 'zh-CN-XiaoxiaoNeural').
            api_key: Not used, kept for interface consistency.
            **kwargs: Additional parameters.
        """
        super().__init__(voice=voice, api_key=api_key, **kwargs)
        self.timeout = kwargs.get("timeout", 30)

    @property
    def provider_name(self) -> str:
        """Return the provider name.

        Returns:
            'edge' string.
        """
        return "edge"

    def _build_ssml(self, text: str, config: Optional[TTSConfig] = None) -> str:
        """Build SSML request body for the TTS service.

        Args:
            text: Text to synthesize.
            config: Optional TTS configuration overrides.

        Returns:
            SSML string.
        """
        voice = (config.voice if config else None) or self.voice
        rate = "+0%"
        pitch = "+0Hz"
        if config:
            if config.speed != 1.0:
                rate = f"{int((config.speed - 1.0) * 100):+d}%"
            if config.pitch != 1.0:
                pitch = f"{int((config.pitch - 1.0) * 50):+d}Hz"

        return (
            f"<speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' xml:lang='en-US'>"
            f"<voice name='{voice}'><prosody pitch='{pitch}' rate='{rate}'>"
            f"{text}"
            f"</prosody></voice></speak>"
        )

    async def synthesize(self, text: str, config: Optional[TTSConfig] = None) -> TTSResult:
        """Synthesize speech from text using Edge TTS.

        Args:
            text: Text to synthesize.
            config: Optional TTS configuration overrides.

        Returns:
            TTSResult with audio data in MP3 format.
        """
        ssml = self._build_ssml(text, config)
        voice = (config.voice if config else None) or self.voice

        headers = {
            "Content-Type": "application/ssml+xml",
            "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "*/*",
        }

        params = {
            "trustedclienttoken": "6A5AA1D4EAFF4E9FB37E23D68491D6F4",
            "ConnectionId": "TestConnectionId",
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                self.VOICE_URL,
                headers=headers,
                params=params,
                content=ssml.encode("utf-8"),
            )

            if response.status_code != 200:
                raise RuntimeError(
                    f"Edge TTS synthesis failed: {response.status_code} - {response.text}"
                )

            audio_data = response.content

        # Estimate duration: ~16 bytes per ms for 24khz MP3
        duration_ms = len(audio_data) // 16

        return TTSResult(
            audio_data=audio_data,
            duration_ms=duration_ms,
            format="mp3",
        )

    def list_voices(self) -> List[Dict[str, str]]:
        """List available Edge TTS voices.

        Returns:
            List of popular voice dictionaries with 'id' and 'name' keys.
        """
        return [
            {"id": "zh-CN-XiaoxiaoNeural", "name": "Xiaoxiao (Female, zh-CN)"},
            {"id": "zh-CN-YunxiNeural", "name": "Yunxi (Male, zh-CN)"},
            {"id": "zh-CN-YunjianNeural", "name": "Yunjian (Male, zh-CN)"},
            {"id": "zh-CN-XiaoyiNeural", "name": "Xiaoyi (Female, zh-CN)"},
            {"id": "en-US-JennyNeural", "name": "Jenny (Female, en-US)"},
            {"id": "en-US-GuyNeural", "name": "Guy (Male, en-US)"},
            {"id": "ja-JP-NanamiNeural", "name": "Nanami (Female, ja-JP)"},
        ]
