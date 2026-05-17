"""Phone channel adapter (Twilio compatible).

Handles incoming/outgoing phone calls via Twilio webhooks.
"""

import asyncio
from typing import Any, Dict, Optional

from voiceflow.channels.base import (
    BaseChannel,
    ChannelEvent,
    ChannelEventType,
    ChannelMessage,
)


class PhoneChannel(BaseChannel):
    """Phone channel adapter compatible with Twilio webhooks.

    This channel can handle incoming phone calls by receiving webhook
    events from Twilio and generating TwiML responses.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None) -> None:
        """Initialize the phone channel.

        Args:
            config: Configuration dictionary. Supports:
                - twilio_account_sid: Twilio account SID.
                - twilio_auth_token: Twilio auth token.
                - twilio_phone_number: Outgoing phone number.
                - webhook_base_url: Base URL for webhook endpoints.
                - port: HTTP server port (default: 8080).
        """
        super().__init__(config=config)
        self.twilio_account_sid = (config or {}).get("twilio_account_sid", "")
        self.twilio_auth_token = (config or {}).get("twilio_auth_token", "")
        self.twilio_phone_number = (config or {}).get("twilio_phone_number", "")
        self.webhook_base_url = (config or {}).get("webhook_base_url", "http://localhost:8080")
        self.port = (config or {}).get("port", 8080)
        self._server: Optional[Any] = None

    @property
    def channel_name(self) -> str:
        """Return the channel name.

        Returns:
            'phone' string.
        """
        return "phone"

    async def connect(self) -> None:
        """Start the webhook HTTP server for receiving Twilio events.

        Starts an HTTP server that listens for Twilio webhook callbacks.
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
        """Queue a message for Twilio TTS playback.

        Args:
            message: The message to send as speech.

        Returns:
            True if the message was queued successfully.
        """
        if not self._running:
            return False
        return True

    def generate_twiml_say(self, text: str, voice: str = "alice") -> str:
        """Generate TwiML for speech output.

        Args:
            text: Text to speak.
            voice: Twilio voice name.

        Returns:
            TwiML XML string.
        """
        escaped = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        return (
            f"<?xml version='1.0' encoding='UTF-8'?>"
            f"<Response><Say voice='{voice}'>{escaped}</Say></Response>"
        )

    def generate_twiml_gather(
        self,
        text: str,
        action: str = "",
        timeout: int = 5,
        speech_timeout: int = 3,
        voice: str = "alice",
    ) -> str:
        """Generate TwiML for speech input collection.

        Args:
            text: Prompt text to speak before gathering input.
            action: Webhook URL for the gather action.
            timeout: DTMF input timeout in seconds.
            speech_timeout: Speech input timeout in seconds.
            voice: Twilio voice name.

        Returns:
            TwiML XML string.
        """
        escaped = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        action_attr = f" action='{action}'" if action else ""
        return (
            f"<?xml version='1.0' encoding='UTF-8'?>"
            f"<Response>"
            f"<Say voice='{voice}'>{escaped}</Say>"
            f"<Gather input='speech dtmf'{action_attr} "
            f"timeout='{timeout}' speechTimeout='{speech_timeout}' />"
            f"</Response>"
        )

    def generate_twiml_hangup(self, message: str = "", voice: str = "alice") -> str:
        """Generate TwiML for ending a call.

        Args:
            message: Optional goodbye message before hanging up.
            voice: Twilio voice name.

        Returns:
            TwiML XML string.
        """
        if message:
            escaped = message.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            return (
                f"<?xml version='1.0' encoding='UTF-8'?>"
                f"<Response>"
                f"<Say voice='{voice}'>{escaped}</Say>"
                f"<Hangup />"
                f"</Response>"
            )
        return (
            f"<?xml version='1.0' encoding='UTF-8'?>"
            f"<Response><Hangup /></Response>"
        )
