"""Model adapter base classes for VoiceFlow.

Defines abstract interfaces for LLM, TTS, and STT providers.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, AsyncIterator, Dict, List, Optional


@dataclass
class LLMMessage:
    """A single message in an LLM conversation.

    Attributes:
        role: Message role ('system', 'user', 'assistant').
        content: Message content string.
    """

    role: str
    content: str


@dataclass
class LLMResponse:
    """Response from an LLM provider.

    Attributes:
        content: Generated text content.
        finish_reason: Reason for completion ('stop', 'length', etc.).
        usage: Token usage statistics.
        model: Model name used for generation.
    """

    content: str
    finish_reason: str = "stop"
    usage: Dict[str, int] = field(default_factory=dict)
    model: str = ""


class BaseLLM(ABC):
    """Abstract base class for LLM providers.

    All LLM adapters must implement the generate and stream methods.
    """

    def __init__(
        self,
        model: str = "",
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        """Initialize the LLM provider.

        Args:
            model: Model identifier string.
            api_key: API key for authentication.
            base_url: Base URL for the API endpoint.
            **kwargs: Additional provider-specific parameters.
        """
        self.model = model
        self.api_key = api_key
        self.base_url = base_url
        self.extra = kwargs

    @abstractmethod
    async def generate(
        self,
        messages: List[LLMMessage],
        temperature: float = 0.7,
        max_tokens: int = 1024,
        **kwargs: Any,
    ) -> LLMResponse:
        """Generate a response from the LLM.

        Args:
            messages: List of conversation messages.
            temperature: Sampling temperature (0.0 - 2.0).
            max_tokens: Maximum tokens to generate.
            **kwargs: Additional generation parameters.

        Returns:
            LLMResponse with generated content.
        """
        ...

    @abstractmethod
    async def stream(
        self,
        messages: List[LLMMessage],
        temperature: float = 0.7,
        max_tokens: int = 1024,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        """Stream a response from the LLM.

        Args:
            messages: List of conversation messages.
            temperature: Sampling temperature (0.0 - 2.0).
            max_tokens: Maximum tokens to generate.
            **kwargs: Additional generation parameters.

        Yields:
            Chunks of generated text.
        """
        ...

    @abstractmethod
    def list_models(self) -> List[str]:
        """List available models for this provider.

        Returns:
            List of model identifier strings.
        """
        ...

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return the provider name identifier.

        Returns:
            Provider name string.
        """
        ...


@dataclass
class TTSConfig:
    """Configuration for TTS synthesis.

    Attributes:
        voice: Voice identifier string.
        speed: Speech speed multiplier (0.5 - 2.0).
        pitch: Speech pitch adjustment.
        language: Language code.
    """

    voice: str = ""
    speed: float = 1.0
    pitch: float = 1.0
    language: str = "zh-CN"


@dataclass
class TTSResult:
    """Result from TTS synthesis.

    Attributes:
        audio_data: Raw audio bytes (WAV format).
        duration_ms: Audio duration in milliseconds.
        format: Audio format string.
    """

    audio_data: bytes = b""
    duration_ms: int = 0
    format: str = "wav"


class BaseTTS(ABC):
    """Abstract base class for TTS providers."""

    def __init__(
        self,
        voice: str = "",
        api_key: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        """Initialize the TTS provider.

        Args:
            voice: Voice identifier string.
            api_key: API key for authentication.
            **kwargs: Additional provider-specific parameters.
        """
        self.voice = voice
        self.api_key = api_key
        self.extra = kwargs

    @abstractmethod
    async def synthesize(self, text: str, config: Optional[TTSConfig] = None) -> TTSResult:
        """Synthesize speech from text.

        Args:
            text: Text to synthesize.
            config: Optional TTS configuration overrides.

        Returns:
            TTSResult with audio data.
        """
        ...

    @abstractmethod
    def list_voices(self) -> List[Dict[str, str]]:
        """List available voices for this provider.

        Returns:
            List of voice info dictionaries with 'id' and 'name' keys.
        """
        ...

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return the provider name identifier.

        Returns:
            Provider name string.
        """
        ...


@dataclass
class STTResult:
    """Result from STT recognition.

    Attributes:
        text: Recognized text string.
        confidence: Confidence score (0.0 - 1.0).
        language: Detected language code.
        duration_ms: Audio duration in milliseconds.
    """

    text: str = ""
    confidence: float = 0.0
    language: str = ""
    duration_ms: int = 0


class BaseSTT(ABC):
    """Abstract base class for STT providers."""

    def __init__(
        self,
        model: str = "",
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        """Initialize the STT provider.

        Args:
            model: Model identifier string.
            api_key: API key for authentication.
            base_url: Base URL for the API endpoint.
            **kwargs: Additional provider-specific parameters.
        """
        self.model = model
        self.api_key = api_key
        self.base_url = base_url
        self.extra = kwargs

    @abstractmethod
    async def transcribe(self, audio_data: bytes, **kwargs: Any) -> STTResult:
        """Transcribe audio data to text.

        Args:
            audio_data: Raw audio bytes.
            **kwargs: Additional transcription parameters.

        Returns:
            STTResult with recognized text.
        """
        ...

    @abstractmethod
    async def transcribe_file(self, file_path: str, **kwargs: Any) -> STTResult:
        """Transcribe an audio file to text.

        Args:
            file_path: Path to the audio file.
            **kwargs: Additional transcription parameters.

        Returns:
            STTResult with recognized text.
        """
        ...

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return the provider name identifier.

        Returns:
            Provider name string.
        """
        ...
