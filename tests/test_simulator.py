"""Tests for the VoiceFlow simulator."""

import pytest

from voiceflow.flow import FlowParser
from voiceflow.simulator import (
    MockLLM,
    Simulator,
    TestResult,
    TestScript,
    TestStep,
)
from voiceflow.engine import ConversationEngine


@pytest.fixture
def simple_flow() -> dict:
    """Provide a simple flow definition for simulator tests."""
    return {
        "name": "Sim Test",
        "version": "1.0",
        "flow": [
            {"id": "greeting", "type": "greeting", "message": "Hello!", "next": "input"},
            {
                "id": "input",
                "type": "collect_input",
                "message": "What do you need?",
                "next": "intent",
            },
            {
                "id": "intent",
                "type": "intent",
                "intents": [
                    {"name": "bye", "patterns": ["bye"], "next": "end"},
                    {"name": "default", "next": "respond"},
                ],
            },
            {
                "id": "respond",
                "type": "response",
                "llm_prompt": "User: {user_input}. Reply briefly.",
                "next": "input",
            },
            {"id": "end", "type": "hangup", "message": "Goodbye!"},
        ],
    }


@pytest.fixture
def mock_llm() -> MockLLM:
    """Provide a mock LLM with predefined responses."""
    return MockLLM(responses={"hello": "Hi there!", "help": "I can help you!"})


@pytest.fixture
def simulator(simple_flow: dict, mock_llm: MockLLM) -> Simulator:
    """Provide a configured simulator for testing."""
    parser = FlowParser()
    definition = parser.parse_dict(simple_flow)
    engine = ConversationEngine(flow_definition=definition, llm=mock_llm)
    return Simulator(engine)


class TestMockLLM:
    """Tests for MockLLM."""

    @pytest.mark.asyncio
    async def test_generate_default(self) -> None:
        """Test default mock response generation."""
        llm = MockLLM()
        from voiceflow.models.base import LLMMessage
        response = await llm.generate(
            messages=[LLMMessage(role="user", content="hello")]
        )
        assert "hello" in response.content
        assert response.model == "mock"

    @pytest.mark.asyncio
    async def test_generate_pattern_match(self) -> None:
        """Test mock response with pattern matching."""
        llm = MockLLM(responses={"hello": "Hi there!"})
        from voiceflow.models.base import LLMMessage
        response = await llm.generate(
            messages=[LLMMessage(role="user", content="hello world")]
        )
        assert response.content == "Hi there!"

    @pytest.mark.asyncio
    async def test_stream(self) -> None:
        """Test mock streaming response."""
        llm = MockLLM()
        from voiceflow.models.base import LLMMessage
        chunks = []
        async for chunk in llm.stream(
            messages=[LLMMessage(role="user", content="test")]
        ):
            chunks.append(chunk)
        assert len(chunks) == 1

    def test_list_models(self) -> None:
        """Test listing mock models."""
        llm = MockLLM()
        assert "mock" in llm.list_models()

    def test_provider_name(self) -> None:
        """Test provider name."""
        llm = MockLLM()
        assert llm.provider_name == "mock"

    def test_call_count(self) -> None:
        """Test call count tracking."""
        llm = MockLLM()
        assert llm.call_count == 0

    @pytest.mark.asyncio
    async def test_call_count_increments(self) -> None:
        """Test that call count increments after generate."""
        llm = MockLLM()
        from voiceflow.models.base import LLMMessage
        await llm.generate(messages=[LLMMessage(role="user", content="test")])
        assert llm.call_count == 1


class TestSimulator:
    """Tests for Simulator."""

    @pytest.mark.asyncio
    async def test_start(self, simulator: Simulator) -> None:
        """Test starting the simulator."""
        messages = await simulator.start()
        assert len(messages) > 0
        assert "Hello!" in messages[0].text

    @pytest.mark.asyncio
    async def test_send_message(self, simulator: Simulator) -> None:
        """Test sending a message through the simulator."""
        await simulator.start()
        messages = await simulator.send_message("hello")
        assert len(messages) > 0

    @pytest.mark.asyncio
    async def test_send_hangup(self, simulator: Simulator) -> None:
        """Test sending a hangup event."""
        await simulator.start()
        messages = await simulator.send_hangup()
        assert len(messages) > 0

    @pytest.mark.asyncio
    async def test_send_timeout(self, simulator: Simulator) -> None:
        """Test sending a timeout event increments no_input_count."""
        await simulator.start()
        messages = await simulator.send_timeout()
        # The collect_input node in the test flow has no no_input_message,
        # so no messages are returned, but the event is still processed.
        ctx = simulator.engine.get_context(simulator._session_id)
        assert ctx is not None
        assert ctx.no_input_count == 1

    @pytest.mark.asyncio
    async def test_get_active_node(self, simulator: Simulator) -> None:
        """Test getting the active node ID."""
        await simulator.start()
        node = simulator.get_active_node()
        assert node is not None

    @pytest.mark.asyncio
    async def test_get_state(self, simulator: Simulator) -> None:
        """Test getting the conversation state."""
        await simulator.start()
        state = simulator.get_state()
        assert state is not None

    @pytest.mark.asyncio
    async def test_get_variables(self, simulator: Simulator) -> None:
        """Test getting conversation variables."""
        await simulator.start()
        variables = simulator.get_variables()
        assert isinstance(variables, dict)

    @pytest.mark.asyncio
    async def test_get_history(self, simulator: Simulator) -> None:
        """Test getting conversation history."""
        await simulator.start()
        history = simulator.get_history()
        assert isinstance(history, list)

    @pytest.mark.asyncio
    async def test_reset(self, simulator: Simulator) -> None:
        """Test resetting the simulator."""
        await simulator.start()
        await simulator.send_message("test")
        simulator.reset()
        history = simulator.get_history()
        assert len(history) == 0


class TestTestScript:
    """Tests for automated test scripts."""

    @pytest.mark.asyncio
    async def test_run_test_script_pass(self, simulator: Simulator) -> None:
        """Test running a test script that passes."""
        script = TestScript(
            name="Basic Test",
            steps=[
                TestStep(input_text="hello", expected_contains="Hi there"),
            ],
        )
        results = await simulator.run_test_script(script)
        assert len(results) == 1
        assert results[0].passed

    @pytest.mark.asyncio
    async def test_run_test_script_fail(self, simulator: Simulator) -> None:
        """Test running a test script that fails."""
        script = TestScript(
            name="Fail Test",
            steps=[
                TestStep(input_text="hello", expected_contains="NEVER_MATCH_THIS"),
            ],
        )
        results = await simulator.run_test_script(script)
        assert len(results) == 1
        assert not results[0].passed

    @pytest.mark.asyncio
    async def test_run_test_script_multiple_steps(self, simulator: Simulator) -> None:
        """Test running a multi-step test script."""
        script = TestScript(
            name="Multi Step Test",
            steps=[
                TestStep(input_text="hello"),
                TestStep(input_text="bye", expected_contains="Goodbye"),
            ],
        )
        results = await simulator.run_test_script(script)
        assert len(results) == 2
        # First step should pass
        assert results[0].passed
        # Second step should pass (bye triggers hangup with "Goodbye!")
        assert results[1].passed

    @pytest.mark.asyncio
    async def test_test_result_fields(self, simulator: Simulator) -> None:
        """Test that TestResult fields are populated correctly."""
        script = TestScript(
            name="Field Test",
            steps=[TestStep(input_text="hello")],
        )
        results = await simulator.run_test_script(script)
        r = results[0]
        assert r.step_index == 0
        assert r.input_text == "hello"
        assert r.response != ""
        assert r.duration_ms > 0
