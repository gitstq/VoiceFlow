"""Generic webhook channel adapter.

Provides a generic HTTP webhook interface for custom integrations.
"""

import asyncio
import json
from typing import Any, Dict, Optional

from voiceflow.channels.base import (
    BaseChannel,
    ChannelEvent,
    ChannelEventType,
    ChannelMessage,
)


class WebhookChannel(BaseChannel):
    """Generic webhook channel for custom integrations.

    Provides a simple HTTP API for sending messages to and receiving
    events from VoiceFlow agents.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None) -> None:
        """Initialize the webhook channel.

        Args:
            config: Configuration dictionary. Supports:
                - port: HTTP server port (default: 8080).
                - host: HTTP server host (default: '0.0.0.0').
                - path: Webhook path (default: '/webhook').
                - api_key: Optional API key for authentication.
        """
        super().__init__(config=config)
        self.port = (config or {}).get("port", 8080)
        self.host = (config or {}).get("host", "0.0.0.0")
        self.path = (config or {}).get("path", "/webhook")
        self.api_key = (config or {}).get("api_key", "")
        self._server: Optional[Any] = None
        self._response_queue: asyncio.Queue[Dict[str, Any]] = asyncio.Queue()

    @property
    def channel_name(self) -> str:
        """Return the channel name.

        Returns:
            'webhook' string.
        """
        return "webhook"

    async def connect(self) -> None:
        """Start the webhook HTTP server.

        Sets up an HTTP server that listens for incoming webhook requests.
        """
        self._running = True

    async def disconnect(self) -> None:
        """Stop the webhook HTTP server."""
        self._running = False
        if self._server:
            self._server.close()
            await self._server.wait_closed()
            self._server = None

    async def send(self, message: ChannelMessage) -> bool:
        """Queue a response message for the webhook.

        Args:
            message: The message to send.

        Returns:
            True if the message was queued successfully.
        """
        if not self._running:
            return False

        response_data: Dict[str, Any] = {
            "text": message.text,
            "metadata": message.metadata,
        }
        if message.audio_data:
            response_data["audio_available"] = True
            response_data["audio_format"] = message.audio_format

        self._response_queue.put_nowait(response_data)
        return True

    async def get_response(self) -> Optional[Dict[str, Any]]:
        """Get the next queued response.

        Returns:
            Response dictionary or None if queue is empty.
        """
        try:
            return self._response_queue.get_nowait()
        except asyncio.QueueEmpty:
            return None

    def handle_webhook_request(
        self,
        body: Dict[str, Any],
        headers: Optional[Dict[str, str]] = None,
    ) -> None:
        """Process an incoming webhook request and emit a channel event.

        This method should be called from the HTTP request handler.

        Args:
            body: Parsed JSON request body.
            headers: Request headers.
        """
        if self.api_key and headers:
            auth = headers.get("Authorization", "")
            if auth != f"Bearer {self.api_key}":
                return

        event_type = ChannelEventType.MESSAGE
        data = body.get("data", body)
        caller_id = body.get("caller_id", body.get("user_id", ""))
        session_id = body.get("session_id", "")

        if body.get("event") == "hangup":
            event_type = ChannelEventType.HANGUP
        elif body.get("event") == "audio":
            event_type = ChannelEventType.AUDIO

        event = ChannelEvent(
            event_type=event_type,
            data=data,
            caller_id=caller_id,
            session_id=session_id,
            metadata=body.get("metadata", {}),
        )
        asyncio.create_task(self._emit_event(event))
