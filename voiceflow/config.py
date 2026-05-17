"""Configuration management for VoiceFlow.

Supports YAML config files, environment variable overrides,
and API key management with display masking.
"""

import os
import re
from pathlib import Path
from typing import Any, Dict, Optional

import yaml


CONFIG_DIR = Path.home() / ".voiceflow"
CONFIG_FILE = CONFIG_DIR / "config.yaml"


def _resolve_env_vars(value: Any) -> Any:
    """Resolve ${ENV_VAR} placeholders in string values with environment variables.

    Args:
        value: The value to resolve. Strings with ${VAR} patterns are replaced.

    Returns:
        The resolved value with environment variables substituted.
    """
    if isinstance(value, str):
        def _replace(match: re.Match) -> str:
            env_name = match.group(1)
            env_val = os.environ.get(env_name, "")
            if not env_val:
                return match.group(0)
            return env_val
        return re.sub(r"\$\{(\w+)\}", _replace, value)
    if isinstance(value, dict):
        return {k: _resolve_env_vars(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_resolve_env_vars(item) for item in value]
    return value


def _mask_api_key(key: Optional[str]) -> str:
    """Mask an API key for safe display.

    Args:
        key: The API key string to mask.

    Returns:
        A masked version like 'sk-****...xyz'.
    """
    if not key:
        return "(not set)"
    if len(key) <= 8:
        return "****"
    return f"{key[:4]}{'*' * (len(key) - 8)}{key[-4:]}"


class VoiceFlowConfig:
    """Manages VoiceFlow configuration from files and environment variables.

    Attributes:
        raw: The raw configuration dictionary after env var resolution.
        config_path: Path to the loaded config file, if any.
    """

    def __init__(self, config_path: Optional[Path] = None) -> None:
        """Initialize configuration.

        Args:
            config_path: Optional path to a specific config file.
                         Defaults to ~/.voiceflow/config.yaml.
        """
        self.config_path = config_path or CONFIG_FILE
        self.raw: Dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        """Load configuration from YAML file if it exists."""
        if self.config_path.exists():
            with open(self.config_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
                if data and isinstance(data, dict):
                    self.raw = _resolve_env_vars(data)

    def save(self) -> None:
        """Save current configuration to the config file."""
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, "w", encoding="utf-8") as f:
            yaml.dump(self.raw, f, default_flow_style=False, allow_unicode=True)

    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value by dot-separated key path.

        Args:
            key: Dot-separated key path, e.g. 'settings.llm.provider'.
            default: Default value if key not found.

        Returns:
            The configuration value or default.
        """
        keys = key.split(".")
        value: Any = self.raw
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        return value

    def set(self, key: str, value: Any) -> None:
        """Set a configuration value by dot-separated key path.

        Args:
            key: Dot-separated key path, e.g. 'settings.llm.provider'.
            value: Value to set.
        """
        keys = key.split(".")
        target: Any = self.raw
        for k in keys[:-1]:
            if k not in target or not isinstance(target[k], dict):
                target[k] = {}
            target = target[k]
        target[keys[-1]] = value

    def get_api_key(self, provider: str) -> Optional[str]:
        """Get API key for a given provider.

        Checks both config and environment variables.

        Args:
            provider: Provider name (e.g. 'openai', 'aliyun').

        Returns:
            The API key string or None if not found.
        """
        env_map = {
            "openai": "OPENAI_API_KEY",
            "deepseek": "DEEPSEEK_API_KEY",
            "aliyun": "ALIYUN_API_KEY",
            "ollama": "OLLAMA_BASE_URL",
        }
        env_var = env_map.get(provider, f"{provider.upper()}_API_KEY")
        env_val = os.environ.get(env_var, "")
        if env_val:
            return env_val
        return self.get(f"providers.{provider}.api_key")

    def display_config(self) -> str:
        """Generate a display-safe representation of the configuration.

        Returns:
            A string with API keys masked.
        """
        import copy
        display = copy.deepcopy(self.raw)
        for provider in ["openai", "deepseek", "aliyun"]:
            key = display.get("providers", {}).get(provider, {}).get("api_key")
            if key:
                display["providers"][provider]["api_key"] = _mask_api_key(key)
        return yaml.dump(display, default_flow_style=False, allow_unicode=True)

    def init_default(self) -> None:
        """Create a default configuration file with template values."""
        self.raw = {
            "providers": {
                "openai": {
                    "api_key": "${OPENAI_API_KEY}",
                    "base_url": "https://api.openai.com/v1",
                    "default_model": "gpt-4o-mini",
                },
                "deepseek": {
                    "api_key": "${DEEPSEEK_API_KEY}",
                    "base_url": "https://api.deepseek.com/v1",
                    "default_model": "deepseek-chat",
                },
                "aliyun": {
                    "api_key": "${ALIYUN_API_KEY}",
                    "region": "cn-shanghai",
                    "default_model": "qwen-plus",
                },
                "ollama": {
                    "base_url": "http://localhost:11434",
                    "default_model": "llama3",
                },
            },
            "defaults": {
                "tts_provider": "edge",
                "stt_provider": "openai",
                "language": "zh-CN",
            },
        }
        self.save()
