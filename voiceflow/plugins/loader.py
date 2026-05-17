"""Plugin discovery and loader for VoiceFlow.

Provides a registry-based plugin system for model adapters and channel adapters.
Plugins can be registered programmatically or discovered from entry points.
"""

import importlib
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Type

from voiceflow.channels.base import BaseChannel
from voiceflow.models.base import BaseLLM, BaseSTT, BaseTTS


class PluginRegistry:
    """Registry for VoiceFlow plugins.

    Manages registration and lookup of model and channel adapters.
    """

    def __init__(self) -> None:
        """Initialize the plugin registry."""
        self._llm_providers: Dict[str, Type[BaseLLM]] = {}
        self._tts_providers: Dict[str, Type[BaseTTS]] = {}
        self._stt_providers: Dict[str, Type[BaseSTT]] = {}
        self._channel_providers: Dict[str, Type[BaseChannel]] = {}

    def register_llm(self, name: str, cls: Type[BaseLLM]) -> None:
        """Register an LLM provider class.

        Args:
            name: Provider name identifier (e.g. 'openai').
            cls: The LLM adapter class.
        """
        self._llm_providers[name.lower()] = cls

    def register_tts(self, name: str, cls: Type[BaseTTS]) -> None:
        """Register a TTS provider class.

        Args:
            name: Provider name identifier (e.g. 'edge').
            cls: The TTS adapter class.
        """
        self._tts_providers[name.lower()] = cls

    def register_stt(self, name: str, cls: Type[BaseSTT]) -> None:
        """Register an STT provider class.

        Args:
            name: Provider name identifier (e.g. 'openai').
            cls: The STT adapter class.
        """
        self._stt_providers[name.lower()] = cls

    def register_channel(self, name: str, cls: Type[BaseChannel]) -> None:
        """Register a channel adapter class.

        Args:
            name: Channel name identifier (e.g. 'phone').
            cls: The channel adapter class.
        """
        self._channel_providers[name.lower()] = cls

    def get_llm(self, name: str) -> Optional[Type[BaseLLM]]:
        """Get a registered LLM provider class.

        Args:
            name: Provider name identifier.

        Returns:
            The LLM class or None if not found.
        """
        return self._llm_providers.get(name.lower())

    def get_tts(self, name: str) -> Optional[Type[BaseTTS]]:
        """Get a registered TTS provider class.

        Args:
            name: Provider name identifier.

        Returns:
            The TTS class or None if not found.
        """
        return self._tts_providers.get(name.lower())

    def get_stt(self, name: str) -> Optional[Type[BaseSTT]]:
        """Get a registered STT provider class.

        Args:
            name: Provider name identifier.

        Returns:
            The STT class or None if not found.
        """
        return self._stt_providers.get(name.lower())

    def get_channel(self, name: str) -> Optional[Type[BaseChannel]]:
        """Get a registered channel adapter class.

        Args:
            name: Channel name identifier.

        Returns:
            The channel class or None if not found.
        """
        return self._channel_providers.get(name.lower())

    def list_llm_providers(self) -> List[str]:
        """List all registered LLM provider names.

        Returns:
            Sorted list of provider name strings.
        """
        return sorted(self._llm_providers.keys())

    def list_tts_providers(self) -> List[str]:
        """List all registered TTS provider names.

        Returns:
            Sorted list of provider name strings.
        """
        return sorted(self._tts_providers.keys())

    def list_stt_providers(self) -> List[str]:
        """List all registered STT provider names.

        Returns:
            Sorted list of provider name strings.
        """
        return sorted(self._stt_providers.keys())

    def list_channel_providers(self) -> List[str]:
        """List all registered channel adapter names.

        Returns:
            Sorted list of channel name strings.
        """
        return sorted(self._channel_providers.keys())


class PluginLoader:
    """Discovers and loads VoiceFlow plugins.

    Handles built-in plugin registration and optional external plugin discovery.
    """

    _registry: Optional[PluginRegistry] = None

    @classmethod
    def get_registry(cls) -> PluginRegistry:
        """Get the global plugin registry, initializing if needed.

        Returns:
            The global PluginRegistry instance.
        """
        if cls._registry is None:
            cls._registry = PluginRegistry()
            cls._register_builtins(cls._registry)
        return cls._registry

    @classmethod
    def _register_builtins(cls, registry: PluginRegistry) -> None:
        """Register all built-in model and channel adapters.

        Args:
            registry: The registry to register builtins into.
        """
        # LLM providers
        from voiceflow.models.llm.openai_llm import OpenAILLM
        from voiceflow.models.llm.aliyun_llm import AliyunLLM
        from voiceflow.models.llm.ollama_llm import OllamaLLM

        registry.register_llm("openai", OpenAILLM)
        registry.register_llm("deepseek", OpenAILLM)
        registry.register_llm("aliyun", AliyunLLM)
        registry.register_llm("ollama", OllamaLLM)

        # TTS providers
        from voiceflow.models.tts.edge_tts import EdgeTTS
        from voiceflow.models.tts.aliyun_tts import AliyunTTS

        registry.register_tts("edge", EdgeTTS)
        registry.register_tts("aliyun", AliyunTTS)

        # STT providers
        from voiceflow.models.stt.openai_stt import OpenAISTT
        from voiceflow.models.stt.aliyun_stt import AliyunSTT

        registry.register_stt("openai", OpenAISTT)
        registry.register_stt("aliyun", AliyunSTT)

        # Channel providers
        from voiceflow.channels.cli_channel import CLIChannel
        from voiceflow.channels.phone_channel import PhoneChannel
        from voiceflow.channels.webhook_channel import WebhookChannel

        registry.register_channel("cli", CLIChannel)
        registry.register_channel("phone", PhoneChannel)
        registry.register_channel("webhook", WebhookChannel)

    @classmethod
    def create_llm(
        cls,
        provider: str,
        model: str = "",
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        **kwargs: Any,
    ) -> BaseLLM:
        """Create an LLM adapter instance.

        Args:
            provider: Provider name (e.g. 'openai', 'aliyun', 'ollama').
            model: Model identifier.
            api_key: API key for authentication.
            base_url: Optional base URL override.
            **kwargs: Additional provider-specific parameters.

        Returns:
            An instance of the requested LLM adapter.

        Raises:
            ValueError: If the provider is not registered.
        """
        registry = cls.get_registry()
        llm_cls = registry.get_llm(provider)
        if not llm_cls:
            available = ", ".join(registry.list_llm_providers())
            raise ValueError(
                f"Unknown LLM provider '{provider}'. Available: {available}"
            )
        return llm_cls(model=model, api_key=api_key, base_url=base_url, **kwargs)

    @classmethod
    def create_tts(
        cls,
        provider: str,
        voice: str = "",
        api_key: Optional[str] = None,
        **kwargs: Any,
    ) -> BaseTTS:
        """Create a TTS adapter instance.

        Args:
            provider: Provider name (e.g. 'edge', 'aliyun').
            voice: Voice identifier.
            api_key: API key for authentication.
            **kwargs: Additional provider-specific parameters.

        Returns:
            An instance of the requested TTS adapter.

        Raises:
            ValueError: If the provider is not registered.
        """
        registry = cls.get_registry()
        tts_cls = registry.get_tts(provider)
        if not tts_cls:
            available = ", ".join(registry.list_tts_providers())
            raise ValueError(
                f"Unknown TTS provider '{provider}'. Available: {available}"
            )
        return tts_cls(voice=voice, api_key=api_key, **kwargs)

    @classmethod
    def create_stt(
        cls,
        provider: str,
        model: str = "",
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        **kwargs: Any,
    ) -> BaseSTT:
        """Create an STT adapter instance.

        Args:
            provider: Provider name (e.g. 'openai', 'aliyun').
            model: Model identifier.
            api_key: API key for authentication.
            base_url: Optional base URL override.
            **kwargs: Additional provider-specific parameters.

        Returns:
            An instance of the requested STT adapter.

        Raises:
            ValueError: If the provider is not registered.
        """
        registry = cls.get_registry()
        stt_cls = registry.get_stt(provider)
        if not stt_cls:
            available = ", ".join(registry.list_stt_providers())
            raise ValueError(
                f"Unknown STT provider '{provider}'. Available: {available}"
            )
        return stt_cls(model=model, api_key=api_key, base_url=base_url, **kwargs)

    @classmethod
    def create_channel(
        cls,
        name: str,
        config: Optional[Dict[str, Any]] = None,
    ) -> BaseChannel:
        """Create a channel adapter instance.

        Args:
            name: Channel name (e.g. 'cli', 'phone', 'webhook').
            config: Channel-specific configuration.

        Returns:
            An instance of the requested channel adapter.

        Raises:
            ValueError: If the channel is not registered.
        """
        registry = cls.get_registry()
        channel_cls = registry.get_channel(name)
        if not channel_cls:
            available = ", ".join(registry.list_channel_providers())
            raise ValueError(
                f"Unknown channel '{name}'. Available: {available}"
            )
        return channel_cls(config=config)
