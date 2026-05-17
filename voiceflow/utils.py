"""Shared utility functions for VoiceFlow."""

import asyncio
import re
from typing import Any, Dict, List, Optional


def format_duration(seconds: float) -> str:
    """Format a duration in seconds to a human-readable string.

    Args:
        seconds: Duration in seconds.

    Returns:
        Formatted string like '1m 30s' or '45s'.
    """
    if seconds < 60:
        return f"{seconds:.1f}s"
    minutes = int(seconds // 60)
    secs = seconds % 60
    return f"{minutes}m {secs:.1f}s"


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate text to a maximum length with an optional suffix.

    Args:
        text: The text to truncate.
        max_length: Maximum length of the output string.
        suffix: Suffix to append when truncation occurs.

    Returns:
        Truncated text string.
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def match_patterns(text: str, patterns: List[str]) -> bool:
    """Check if text matches any of the given patterns.

    Patterns are matched as case-insensitive substring matches.

    Args:
        text: The input text to check.
        patterns: List of pattern strings.

    Returns:
        True if any pattern matches the text.
    """
    text_lower = text.lower().strip()
    for pattern in patterns:
        if pattern.lower().strip() in text_lower:
            return True
    return False


def render_template(template: str, variables: Dict[str, Any]) -> str:
    """Render a string template with variable substitution.

    Supports {variable_name} placeholders in the template string.

    Args:
        template: Template string with {var} placeholders.
        variables: Dictionary of variable names to values.

    Returns:
        Rendered string with all placeholders replaced.
    """
    def _replace(match: re.Match) -> str:
        key = match.group(1)
        val = variables.get(key, match.group(0))
        return str(val)
    return re.sub(r"\{(\w+)\}", _replace, template)


def merge_dicts(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """Deep merge two dictionaries. Override values take precedence.

    Args:
        base: Base dictionary.
        override: Override dictionary.

    Returns:
        A new merged dictionary.
    """
    result = base.copy()
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_dicts(result[key], value)
        else:
            result[key] = value
    return result


async def run_async(coro: Any, timeout: Optional[float] = None) -> Any:
    """Run a coroutine with an optional timeout.

    Args:
        coro: The coroutine to run.
        timeout: Optional timeout in seconds.

    Returns:
        The result of the coroutine.

    Raises:
        asyncio.TimeoutError: If the coroutine exceeds the timeout.
    """
    if timeout is not None:
        return await asyncio.wait_for(coro, timeout=timeout)
    return await coro


def safe_json_parse(text: str) -> Optional[Dict[str, Any]]:
    """Safely parse a JSON string into a dictionary.

    Args:
        text: JSON string to parse.

    Returns:
        Parsed dictionary or None if parsing fails.
    """
    import json
    try:
        result = json.loads(text)
        if isinstance(result, dict):
            return result
        return None
    except (json.JSONDecodeError, TypeError):
        return None
