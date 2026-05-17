"""Abstract base class for channel adapters.

Channels handle communication between VoiceFlow and external platforms
(phone, wechat, dingtalk, feishu, CLI, webhook, etc.).
"""

import asyncio
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Dict, List, Optional


class ChannelEventType(str, Enum):
    """Types of channel events."""

    MESSAGE = "message"
    AUDIO = "audio"
    HANGUP = "hangup"
    TRANSFER = "transfer"
    TIMEOUT = "timeout"
    ERROR = "error"
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"


@dataclass
class ChannelEvent:
    """An event from a channel.

    Attributes:
        event_type: Type of the event.
        data: Event payload data.
        caller_id: Identifier of the caller/user.
        session_id: Unique session identifier.
        metadata: Additional metadata.
    """

    event_type: ChannelEventType
    data: Dict[str, Any] = field(default_factory=dict)
    caller_id: str = ""
    session_id: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ChannelMessage:
    """A message to send through a channel.

    Attributes:
        text: Text content of the message.
        audio_data: Optional audio data bytes.
        audio_format: Audio format (e.g. 'wav', 'mp3').
        metadata: Additional metadata.
    """

    text: str = ""
    audio_data: Optional[bytes] = None
    audio_format: str = "wav"
    metadata: Dict[str, Any] = field(default_factory=dict)


class BaseChannel(ABC):
    """Abstract base class for communication channels.

    Each channel adapter handles input/output for a specific platform.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None) -> None:
        """Initialize the channel.

        Args:
            config: Channel-specific configuration dictionary.
        """
        self.config = config or {}
        self._message_handler: Optional[Callable[[ChannelEvent], Any]] = None
        self._running = False

    @property
    @abstractmethod
    def channel_name(self) -> str:
        """Return the channel name identifier.

        Returns:
            Channel name string.
        """
        ...

    @abstractmethod
    async def connect(self) -> None:
        """Establish connection to the channel.

        Called when the channel should start listening for events.
        """
        ...

    @abstractmethod
    async def disconnect(self) -> None:
        """Close the channel connection.

        Called when the channel should stop listening.
        """
        ...

    @abstractmethod
    async def send(self, message: ChannelMessage) -> bool:
        """Send a message through the channel.

        Args:
            message: The message to send.

        Returns:
            True if the message was sent successfully.
        """
        ...

    def on_event(self, handler: Callable[[ChannelEvent], Any]) -> None:
        """Register an event handler callback.

        Args:
            handler: Async function to call when events are received.
        """
        self._message_handler = handler

    async def _emit_event(self, event: ChannelEvent) -> None:
        """Emit an event to the registered handler.

        Args:
            event: The event to emit.
        """
        if self._message_handler:
            result = self._message_handler(event)
            if asyncio.iscoroutine(result):
                await result

    @property
    def is_running(self) -> bool:
        """Check if the channel is currently running.

        Returns:
            True if the channel is connected and running.
        """
        return self._running
