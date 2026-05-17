"""CLI channel adapter for local testing.

Provides a text-based terminal interface for testing voice agents
without requiring actual phone or messaging platform connections.
"""

import asyncio
from typing import Any, Callable, Dict, Optional

from voiceflow.channels.base import (
    BaseChannel,
    ChannelEvent,
    ChannelEventType,
    ChannelMessage,
)


class CLIChannel(BaseChannel):
    """Terminal/CLI channel for local testing and development.

    Allows testing conversation flows by typing messages in the terminal
    and receiving AI responses as text output.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None) -> None:
        """Initialize the CLI channel.

        Args:
            config: Optional configuration. Supports 'prompt_prefix' and
                    'show_metadata' keys.
        """
        super().__init__(config=config)
        self._input_queue: asyncio.Queue[ChannelEvent] = asyncio.Queue()
        self._output_queue: asyncio.Queue[ChannelMessage] = asyncio.Queue()
        self._session_id = "cli-session"
        self._caller_id = "cli-user"
        self.prompt_prefix = config.get("prompt_prefix", "You: ") if config else "You: "
        self.show_metadata = config.get("show_metadata", False) if config else False

    @property
    def channel_name(self) -> str:
        """Return the channel name.

        Returns:
            'cli' string.
        """
        return "cli"

    async def connect(self) -> None:
        """Mark the CLI channel as connected.

        The CLI channel is always "connected" since it uses stdin/stdout.
        """
        self._running = True

    async def disconnect(self) -> None:
        """Mark the CLI channel as disconnected."""
        self._running = False

    async def send(self, message: ChannelMessage) -> bool:
        """Send a message to the CLI output.

        Args:
            message: The message to display.

        Returns:
            True always (CLI output always succeeds).
        """
        self._output_queue.put_nowait(message)
        return True

    async def get_output(self) -> Optional[ChannelMessage]:
        """Get the next output message from the queue.

        Returns:
            The next ChannelMessage or None if queue is empty.
        """
        try:
            return self._output_queue.get_nowait()
        except asyncio.QueueEmpty:
            return None

    async def send_text_input(self, text: str) -> None:
        """Simulate user text input.

        Args:
            text: The text input to process.
        """
        event = ChannelEvent(
            event_type=ChannelEventType.MESSAGE,
            data={"text": text, "type": "text"},
            caller_id=self._caller_id,
            session_id=self._session_id,
        )
        await self._emit_event(event)

    async def send_hangup(self) -> None:
        """Simulate a hangup event."""
        event = ChannelEvent(
            event_type=ChannelEventType.HANGUP,
            data={},
            caller_id=self._caller_id,
            session_id=self._session_id,
        )
        await self._emit_event(event)

    def set_session(self, session_id: str, caller_id: str = "cli-user") -> None:
        """Set the session identifiers.

        Args:
            session_id: Unique session identifier.
            caller_id: Caller/user identifier.
        """
        self._session_id = session_id
        self._caller_id = caller_id
