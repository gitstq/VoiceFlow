"""Conversation flow simulator and tester for VoiceFlow.

Provides an interactive terminal-based conversation simulator and
support for pre-defined test scripts for automated testing.
"""

import asyncio
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from voiceflow.channels.base import ChannelEvent, ChannelEventType, ChannelMessage
from voiceflow.channels.cli_channel import CLIChannel
from voiceflow.engine import ConversationEngine, ConversationState
from voiceflow.flow import FlowDefinition, FlowNode
from voiceflow.models.base import BaseLLM, LLMMessage, LLMResponse


@dataclass
class TestStep:
    """A single step in an automated test script.

    Attributes:
        input_text: Text input to send.
        expected_contains: Optional text that should be in the response.
        expected_node: Optional expected active node ID after this step.
        max_wait: Maximum wait time in seconds.
    """

    input_text: str
    expected_contains: Optional[str] = None
    expected_node: Optional[str] = None
    max_wait: float = 10.0


@dataclass
class TestResult:
    """Result of a single test step.

    Attributes:
        step_index: Zero-based step index.
        input_text: The input that was sent.
        response: The response text received.
        passed: Whether the step passed.
        expected_contains: Expected text (if any).
        expected_node: Expected node ID (if any).
        actual_node: Actual active node ID.
        error_message: Error message if the step failed.
        duration_ms: Step execution time in milliseconds.
    """

    step_index: int
    input_text: str
    response: str
    passed: bool
    expected_contains: Optional[str] = None
    expected_node: Optional[str] = None
    actual_node: str = ""
    error_message: str = ""
    duration_ms: float = 0.0


@dataclass
class TestScript:
    """A complete automated test script.

    Attributes:
        name: Test script name.
        description: Test description.
        steps: List of test steps to execute.
    """

    name: str
    description: str = ""
    steps: List[TestStep] = field(default_factory=list)


class MockLLM(BaseLLM):
    """Mock LLM adapter for testing without real API calls.

    Returns predefined responses for testing purposes.
    """

    def __init__(
        self,
        model: str = "mock",
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        """Initialize the mock LLM.

        Args:
            model: Model identifier.
            api_key: Not used.
            base_url: Not used.
            **kwargs: Optional 'responses' dict mapping input patterns to responses.
        """
        super().__init__(model=model, api_key=api_key, base_url=base_url, **kwargs)
        self._responses: Dict[str, str] = kwargs.get("responses", {})
        self._call_count = 0
        self._last_messages: List[LLMMessage] = []

    @property
    def provider_name(self) -> str:
        """Return the provider name.

        Returns:
            'mock' string.
        """
        return "mock"

    async def generate(
        self,
        messages: List[LLMMessage],
        temperature: float = 0.7,
        max_tokens: int = 1024,
        **kwargs: Any,
    ) -> LLMResponse:
        """Generate a mock response.

        If a matching pattern is found in self._responses, returns that.
        Otherwise returns a generic response based on the last user message.

        Args:
            messages: List of conversation messages.
            temperature: Sampling temperature (ignored).
            max_tokens: Maximum tokens (ignored).
            **kwargs: Additional parameters (ignored).

        Returns:
            LLMResponse with mock content.
        """
        self._call_count += 1
        self._last_messages = messages

        # Find the last user message
        user_msg = ""
        for msg in reversed(messages):
            if msg.role == "user":
                user_msg = msg.content
                break

        # Check for pattern matches
        for pattern, response in self._responses.items():
            if pattern.lower() in user_msg.lower():
                return LLMResponse(
                    content=response,
                    model=self.model,
                )

        # Default response
        return LLMResponse(
            content=f"[Mock Response] 收到您的消息：{user_msg}",
            model=self.model,
        )

    async def stream(
        self,
        messages: List[LLMMessage],
        temperature: float = 0.7,
        max_tokens: int = 1024,
        **kwargs: Any,
    ):
        """Stream a mock response.

        Yields the full response as a single chunk.

        Args:
            messages: List of conversation messages.
            temperature: Sampling temperature (ignored).
            max_tokens: Maximum tokens (ignored).
            **kwargs: Additional parameters (ignored).

        Yields:
            Single chunk of mock response text.
        """
        response = await self.generate(messages, temperature, max_tokens, **kwargs)
        yield response.content

    def list_models(self) -> List[str]:
        """List available mock models.

        Returns:
            List containing 'mock'.
        """
        return ["mock"]

    @property
    def call_count(self) -> int:
        """Get the number of times generate was called.

        Returns:
            Call count integer.
        """
        return self._call_count

    @property
    def last_messages(self) -> List[LLMMessage]:
        """Get the last messages passed to generate.

        Returns:
            List of LLMMessage objects.
        """
        return self._last_messages


class Simulator:
    """Interactive conversation flow simulator.

    Allows testing conversation flows by sending messages and
    observing the engine's responses and state changes.
    """

    def __init__(
        self,
        engine: ConversationEngine,
        channel: Optional[CLIChannel] = None,
    ) -> None:
        """Initialize the simulator.

        Args:
            engine: The conversation engine to simulate.
            channel: Optional CLI channel. Creates a default one if not provided.
        """
        self.engine = engine
        self.channel = channel or CLIChannel()
        self._conversation_history: List[Tuple[str, str, str]] = []
        self._session_id = "sim-session"
        self._caller_id = "sim-user"

    async def start(self) -> List[ChannelMessage]:
        """Start the simulation by beginning a conversation.

        Returns:
            List of initial messages from the engine.
        """
        self.channel.set_session(self._session_id, self._caller_id)
        return await self.engine.start_conversation(self._session_id, self._caller_id)

    async def send_message(self, text: str) -> List[ChannelMessage]:
        """Send a text message to the engine.

        Args:
            text: The text message to send.

        Returns:
            List of response messages from the engine.
        """
        event = ChannelEvent(
            event_type=ChannelEventType.MESSAGE,
            data={"text": text},
            caller_id=self._caller_id,
            session_id=self._session_id,
        )

        start_time = time.time()
        responses = await self.engine.process_event(event)
        duration = (time.time() - start_time) * 1000

        for resp in responses:
            self._conversation_history.append(("user", text, resp.text))

        return responses

    async def send_hangup(self) -> List[ChannelMessage]:
        """Simulate a hangup event.

        Returns:
            List of response messages from the engine.
        """
        event = ChannelEvent(
            event_type=ChannelEventType.HANGUP,
            data={},
            caller_id=self._caller_id,
            session_id=self._session_id,
        )
        return await self.engine.process_event(event)

    async def send_timeout(self) -> List[ChannelMessage]:
        """Simulate a timeout event (no input).

        Returns:
            List of response messages from the engine.
        """
        event = ChannelEvent(
            event_type=ChannelEventType.TIMEOUT,
            data={},
            caller_id=self._caller_id,
            session_id=self._session_id,
        )
        return await self.engine.process_event(event)

    def get_active_node(self) -> Optional[str]:
        """Get the currently active flow node ID.

        Returns:
            Current node ID string or None.
        """
        ctx = self.engine.get_context(self._session_id)
        if ctx:
            return ctx.current_node_id
        return None

    def get_state(self) -> Optional[ConversationState]:
        """Get the current conversation state.

        Returns:
            ConversationState enum value or None.
        """
        ctx = self.engine.get_context(self._session_id)
        if ctx:
            return ctx.state
        return None

    def get_variables(self) -> Dict[str, Any]:
        """Get the current conversation variables.

        Returns:
            Dictionary of variable names to values.
        """
        ctx = self.engine.get_context(self._session_id)
        if ctx:
            return ctx.variables.copy()
        return {}

    def get_history(self) -> List[Tuple[str, str, str]]:
        """Get the conversation history.

        Returns:
            List of (role, input, response) tuples.
        """
        return list(self._conversation_history)

    def reset(self) -> None:
        """Reset the simulator for a new conversation."""
        self.engine.end_conversation(self._session_id)
        self._conversation_history.clear()
        self._session_id = f"sim-session-{int(time.time())}"

    async def run_test_script(self, script: TestScript) -> List[TestResult]:
        """Run an automated test script.

        Args:
            script: The test script to execute.

        Returns:
            List of test results for each step.
        """
        self.reset()
        results: List[TestResult] = []

        # Start conversation
        start_messages = await self.start()

        for i, step in enumerate(script.steps):
            start_time = time.time()
            responses = await self.send_message(step.input_text)
            duration = (time.time() - start_time) * 1000

            response_text = " ".join(r.text for r in responses)
            actual_node = self.get_active_node() or ""
            passed = True
            error_message = ""

            # Check expected contains
            if step.expected_contains and step.expected_contains not in response_text:
                passed = False
                error_message = (
                    f"Expected response to contain '{step.expected_contains}', "
                    f"but got: {response_text[:200]}"
                )

            # Check expected node
            if step.expected_node and actual_node != step.expected_node:
                passed = False
                node_error = (
                    f"Expected node '{step.expected_node}', "
                    f"but got '{actual_node}'."
                )
                error_message = f"{error_message} {node_error}" if error_message else node_error

            results.append(
                TestResult(
                    step_index=i,
                    input_text=step.input_text,
                    response=response_text,
                    passed=passed,
                    expected_contains=step.expected_contains,
                    expected_node=step.expected_node,
                    actual_node=actual_node,
                    error_message=error_message,
                    duration_ms=duration,
                )
            )

        return results
