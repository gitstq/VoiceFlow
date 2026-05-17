"""Tests for the VoiceFlow conversation engine."""

import pytest

from voiceflow.engine import (
    ConversationEngine,
    ConversationContext,
    ConversationState,
)
from voiceflow.flow import FlowDefinition, FlowNode, FlowParser, FlowSettings
from voiceflow.simulator import MockLLM
from voiceflow.channels.base import ChannelEvent, ChannelEventType


@pytest.fixture
def basic_flow_dict() -> dict:
    """Provide a basic flow definition dictionary for testing."""
    return {
        "name": "Test Agent",
        "version": "1.0",
        "description": "Test agent",
        "settings": {
            "max_duration": 300,
            "language": "zh-CN",
        },
        "flow": [
            {
                "id": "greeting",
                "type": "greeting",
                "message": "Hello!",
                "next": "await_input",
            },
            {
                "id": "await_input",
                "type": "collect_input",
                "timeout": 10,
                "no_input_message": "Still there?",
                "no_input_retries": 3,
                "next": "process",
            },
            {
                "id": "process",
                "type": "intent",
                "intents": [
                    {"name": "bye", "patterns": ["bye", "goodbye"], "next": "end"},
                    {"name": "default", "next": "respond"},
                ],
            },
            {
                "id": "respond",
                "type": "response",
                "llm_prompt": "User said: {user_input}. Reply briefly.",
                "next": "await_input",
            },
            {
                "id": "end",
                "type": "hangup",
                "message": "Goodbye!",
            },
        ],
    }


@pytest.fixture
def basic_flow(basic_flow_dict: dict) -> FlowDefinition:
    """Provide a parsed FlowDefinition for testing."""
    parser = FlowParser()
    return parser.parse_dict(basic_flow_dict)


@pytest.fixture
def mock_llm() -> MockLLM:
    """Provide a mock LLM for testing."""
    return MockLLM(responses={"hello": "Hi there!", "help": "I can help!"})


@pytest.fixture
def engine(basic_flow: FlowDefinition, mock_llm: MockLLM) -> ConversationEngine:
    """Provide a ConversationEngine with mock LLM for testing."""
    return ConversationEngine(
        flow_definition=basic_flow,
        llm=mock_llm,
        max_duration=300,
    )


class TestConversationContext:
    """Tests for ConversationContext."""

    def test_initial_state(self) -> None:
        """Test that context initializes with correct defaults."""
        ctx = ConversationContext(session_id="test-1", caller_id="user-1")
        assert ctx.session_id == "test-1"
        assert ctx.caller_id == "user-1"
        assert ctx.state == ConversationState.IDLE
        assert ctx.turn_count == 0
        assert ctx.no_input_count == 0
        assert ctx.variables == {}
        assert ctx.history == []

    def test_duration(self) -> None:
        """Test that duration returns a positive float."""
        import time
        ctx = ConversationContext()
        time.sleep(0.01)
        assert ctx.duration > 0


class TestConversationEngine:
    """Tests for ConversationEngine."""

    @pytest.mark.asyncio
    async def test_start_conversation(self, engine: ConversationEngine) -> None:
        """Test starting a conversation returns greeting."""
        messages = await engine.start_conversation("session-1", "user-1")
        assert len(messages) > 0
        assert "Hello!" in messages[0].text

    @pytest.mark.asyncio
    async def test_process_message(self, engine: ConversationEngine) -> None:
        """Test processing a user message."""
        # Start conversation first
        await engine.start_conversation("session-1", "user-1")

        # Send a message
        event = ChannelEvent(
            event_type=ChannelEventType.MESSAGE,
            data={"text": "hello"},
            caller_id="user-1",
            session_id="session-1",
        )
        messages = await engine.process_event(event)
        assert len(messages) > 0

    @pytest.mark.asyncio
    async def test_farewell_intent(self, engine: ConversationEngine) -> None:
        """Test that farewell intent triggers hangup."""
        await engine.start_conversation("session-2", "user-2")

        # Send farewell
        event = ChannelEvent(
            event_type=ChannelEventType.MESSAGE,
            data={"text": "bye"},
            caller_id="user-2",
            session_id="session-2",
        )
        messages = await engine.process_event(event)
        assert len(messages) > 0
        assert any("Goodbye" in m.text for m in messages)

    @pytest.mark.asyncio
    async def test_hangup_event(self, engine: ConversationEngine) -> None:
        """Test processing a hangup event."""
        await engine.start_conversation("session-3", "user-3")

        event = ChannelEvent(
            event_type=ChannelEventType.HANGUP,
            data={},
            caller_id="user-3",
            session_id="session-3",
        )
        messages = await engine.process_event(event)
        assert len(messages) > 0

    @pytest.mark.asyncio
    async def test_timeout_event(self, engine: ConversationEngine) -> None:
        """Test processing a timeout event."""
        await engine.start_conversation("session-4", "user-4")

        event = ChannelEvent(
            event_type=ChannelEventType.TIMEOUT,
            data={},
            caller_id="user-4",
            session_id="session-4",
        )
        messages = await engine.process_event(event)
        assert len(messages) > 0

    @pytest.mark.asyncio
    async def test_get_context(self, engine: ConversationEngine) -> None:
        """Test getting conversation context."""
        await engine.start_conversation("session-5", "user-5")
        ctx = engine.get_context("session-5")
        assert ctx is not None
        assert ctx.session_id == "session-5"

    @pytest.mark.asyncio
    async def test_end_conversation(self, engine: ConversationEngine) -> None:
        """Test ending a conversation."""
        await engine.start_conversation("session-6", "user-6")
        engine.end_conversation("session-6")
        ctx = engine.get_context("session-6")
        assert ctx is None

    @pytest.mark.asyncio
    async def test_list_sessions(self, engine: ConversationEngine) -> None:
        """Test listing active sessions."""
        await engine.start_conversation("s1", "u1")
        await engine.start_conversation("s2", "u2")
        sessions = engine.list_sessions()
        assert "s1" in sessions
        assert "s2" in sessions

    @pytest.mark.asyncio
    async def test_no_input_count(self, engine: ConversationEngine) -> None:
        """Test that empty input increments no_input_count."""
        await engine.start_conversation("session-7", "user-7")

        event = ChannelEvent(
            event_type=ChannelEventType.MESSAGE,
            data={"text": ""},
            caller_id="user-7",
            session_id="session-7",
        )
        messages = await engine.process_event(event)
        ctx = engine.get_context("session-7")
        assert ctx is not None
        assert ctx.no_input_count == 1

    @pytest.mark.asyncio
    async def test_variables_updated(self, engine: ConversationEngine) -> None:
        """Test that user input is stored in variables."""
        await engine.start_conversation("session-8", "user-8")

        event = ChannelEvent(
            event_type=ChannelEventType.MESSAGE,
            data={"text": "test message"},
            caller_id="user-8",
            session_id="session-8",
        )
        await engine.process_event(event)
        ctx = engine.get_context("session-8")
        assert ctx is not None
        assert ctx.variables.get("user_input") == "test message"
