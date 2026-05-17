"""Tests for the VoiceFlow flow parser and validator."""

import pytest
from pathlib import Path

from voiceflow.flow import (
    FlowDefinition,
    FlowNode,
    FlowParser,
    FlowSettings,
    FlowValidationError,
)


class TestFlowParser:
    """Tests for FlowParser."""

    def test_parse_basic_flow(self) -> None:
        """Test parsing a basic valid flow definition."""
        data = {
            "name": "Test Agent",
            "version": "1.0",
            "flow": [
                {"id": "start", "type": "greeting", "message": "Hi", "next": "end"},
                {"id": "end", "type": "hangup", "message": "Bye"},
            ],
        }
        parser = FlowParser()
        result = parser.parse_dict(data)
        assert result.name == "Test Agent"
        assert len(result.flow) == 2
        assert result.flow[0].id == "start"
        assert result.flow[1].id == "end"

    def test_parse_with_settings(self) -> None:
        """Test parsing flow with settings."""
        data = {
            "name": "Agent",
            "version": "2.0",
            "description": "Test",
            "settings": {
                "llm": {"provider": "openai", "model": "gpt-4"},
                "tts": {"provider": "edge", "voice": "zh-CN-XiaoxiaoNeural"},
                "max_duration": 600,
                "language": "en-US",
            },
            "flow": [
                {"id": "start", "type": "greeting", "message": "Hello", "next": "end"},
                {"id": "end", "type": "hangup", "message": "Goodbye"},
            ],
        }
        parser = FlowParser()
        result = parser.parse_dict(data)
        assert result.settings.llm["provider"] == "openai"
        assert result.settings.max_duration == 600
        assert result.settings.language == "en-US"

    def test_parse_intent_node(self) -> None:
        """Test parsing intent nodes with patterns."""
        data = {
            "name": "Intent Test",
            "flow": [
                {
                    "id": "start",
                    "type": "greeting",
                    "message": "Hi",
                    "next": "intent",
                },
                {
                    "id": "intent",
                    "type": "intent",
                    "intents": [
                        {"name": "yes", "patterns": ["yes", "ok"], "next": "positive"},
                        {"name": "no", "patterns": ["no"], "next": "negative"},
                        {"name": "default", "next": "unknown"},
                    ],
                },
                {"id": "positive", "type": "hangup", "message": "Great!"},
                {"id": "negative", "type": "hangup", "message": "Sorry!"},
                {"id": "unknown", "type": "hangup", "message": "Hmm"},
            ],
        }
        parser = FlowParser()
        result = parser.parse_dict(data)
        intent_node = result.flow[1]
        assert intent_node.type == "intent"
        assert len(intent_node.intents) == 3
        assert intent_node.intents[0].name == "yes"
        assert intent_node.intents[0].patterns == ["yes", "ok"]

    def test_parse_response_node(self) -> None:
        """Test parsing response nodes with LLM prompt."""
        data = {
            "name": "Response Test",
            "flow": [
                {"id": "start", "type": "greeting", "message": "Hi", "next": "resp"},
                {
                    "id": "resp",
                    "type": "response",
                    "llm_prompt": "Reply to: {user_input}",
                    "next": "end",
                },
                {"id": "end", "type": "hangup", "message": "Bye"},
            ],
        }
        parser = FlowParser()
        result = parser.parse_dict(data)
        resp_node = result.flow[1]
        assert resp_node.type == "response"
        assert "{user_input}" in resp_node.llm_prompt

    def test_parse_transfer_node(self) -> None:
        """Test parsing transfer nodes."""
        data = {
            "name": "Transfer Test",
            "flow": [
                {"id": "start", "type": "greeting", "message": "Hi", "next": "xfer"},
                {
                    "id": "xfer",
                    "type": "transfer",
                    "message": "Transferring...",
                    "transfer_to": "human-agent",
                },
            ],
        }
        parser = FlowParser()
        result = parser.parse_dict(data)
        xfer_node = result.flow[1]
        assert xfer_node.type == "transfer"
        assert xfer_node.transfer_to == "human-agent"

    def test_parse_collect_input_node(self) -> None:
        """Test parsing collect_input nodes."""
        data = {
            "name": "Collect Test",
            "flow": [
                {
                    "id": "start",
                    "type": "collect_input",
                    "message": "Say something",
                    "timeout": 15,
                    "no_input_message": "Still there?",
                    "no_input_retries": 3,
                    "next": "end",
                },
                {"id": "end", "type": "hangup", "message": "Bye"},
            ],
        }
        parser = FlowParser()
        result = parser.parse_dict(data)
        collect_node = result.flow[0]
        assert collect_node.type == "collect_input"
        assert collect_node.timeout == 15
        assert collect_node.no_input_retries == 3

    def test_error_empty_flow(self) -> None:
        """Test that empty flow raises validation error."""
        data = {"name": "Empty", "flow": []}
        parser = FlowParser()
        with pytest.raises(FlowValidationError):
            parser.parse_dict(data)

    def test_error_duplicate_node_ids(self) -> None:
        """Test that duplicate node IDs raise validation error."""
        data = {
            "name": "Dup",
            "flow": [
                {"id": "same", "type": "greeting", "message": "Hi", "next": "end"},
                {"id": "same", "type": "hangup", "message": "Bye"},
            ],
        }
        parser = FlowParser()
        with pytest.raises(FlowValidationError):
            parser.parse_dict(data)

    def test_error_invalid_node_type(self) -> None:
        """Test that invalid node type raises validation error."""
        data = {
            "name": "Bad Type",
            "flow": [
                {"id": "x", "type": "invalid_type", "message": "Hi"},
            ],
        }
        parser = FlowParser()
        with pytest.raises(FlowValidationError):
            parser.parse_dict(data)

    def test_error_missing_intents(self) -> None:
        """Test that intent node without intents raises error."""
        data = {
            "name": "No Intents",
            "flow": [
                {"id": "x", "type": "intent"},
            ],
        }
        parser = FlowParser()
        with pytest.raises(FlowValidationError):
            parser.parse_dict(data)

    def test_error_missing_llm_prompt(self) -> None:
        """Test that response node without llm_prompt raises error."""
        data = {
            "name": "No Prompt",
            "flow": [
                {"id": "x", "type": "response"},
            ],
        }
        parser = FlowParser()
        with pytest.raises(FlowValidationError):
            parser.parse_dict(data)

    def test_error_missing_transfer_to(self) -> None:
        """Test that transfer node without transfer_to raises error."""
        data = {
            "name": "No Transfer",
            "flow": [
                {"id": "x", "type": "transfer"},
            ],
        }
        parser = FlowParser()
        with pytest.raises(FlowValidationError):
            parser.parse_dict(data)

    def test_error_unknown_next_reference(self) -> None:
        """Test that unknown next node reference raises error."""
        data = {
            "name": "Bad Ref",
            "flow": [
                {"id": "start", "type": "greeting", "message": "Hi", "next": "nonexistent"},
            ],
        }
        parser = FlowParser()
        with pytest.raises(FlowValidationError):
            parser.parse_dict(data)

    def test_error_bad_start_node_type(self) -> None:
        """Test that non-greeting/collect_input first node raises error."""
        data = {
            "name": "Bad Start",
            "flow": [
                {"id": "start", "type": "response", "llm_prompt": "Hi {user_input}"},
            ],
        }
        parser = FlowParser()
        with pytest.raises(FlowValidationError):
            parser.parse_dict(data)

    def test_validate_no_errors(self) -> None:
        """Test validation passes for a well-formed flow."""
        data = {
            "name": "Valid",
            "flow": [
                {"id": "start", "type": "greeting", "message": "Hi", "next": "end"},
                {"id": "end", "type": "hangup", "message": "Bye"},
            ],
        }
        parser = FlowParser()
        parser.parse_dict(data)
        is_valid, errors = parser.validate()
        assert is_valid
        assert len(errors) == 0

    def test_validate_unreachable_node(self) -> None:
        """Test validation detects unreachable nodes."""
        data = {
            "name": "Unreachable",
            "flow": [
                {"id": "start", "type": "greeting", "message": "Hi", "next": "end"},
                {"id": "end", "type": "hangup", "message": "Bye"},
                {"id": "orphan", "type": "hangup", "message": "Lost"},
            ],
        }
        parser = FlowParser()
        parser.parse_dict(data)
        is_valid, errors = parser.validate()
        assert not is_valid
        assert any("orphan" in e for e in errors)

    def test_get_node(self) -> None:
        """Test getting a node by ID."""
        data = {
            "name": "Get Node",
            "flow": [
                {"id": "start", "type": "greeting", "message": "Hi", "next": "end"},
                {"id": "end", "type": "hangup", "message": "Bye"},
            ],
        }
        parser = FlowParser()
        parser.parse_dict(data)
        node = parser.get_node("start")
        assert node is not None
        assert node.id == "start"
        assert parser.get_node("nonexistent") is None

    def test_get_node_map(self) -> None:
        """Test getting the node map."""
        data = {
            "name": "Map",
            "flow": [
                {"id": "a", "type": "greeting", "message": "Hi", "next": "b"},
                {"id": "b", "type": "hangup", "message": "Bye"},
            ],
        }
        parser = FlowParser()
        parser.parse_dict(data)
        node_map = parser.get_node_map()
        assert "a" in node_map
        assert "b" in node_map
        assert len(node_map) == 2

    def test_parse_file_not_found(self) -> None:
        """Test that parsing non-existent file raises error."""
        parser = FlowParser()
        with pytest.raises(FlowValidationError, match="not found"):
            parser.parse_file(Path("/nonexistent/file.yaml"))
