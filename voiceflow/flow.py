"""YAML flow definition parser and validator for VoiceFlow.

Parses YAML flow definitions with schema validation, supporting nodes:
greeting, intent, response, transfer, hangup, collect_input.
Supports conditional branching, loops, variables, and context passing.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import yaml
from pydantic import BaseModel, Field, field_validator, model_validator


class FlowSettings(BaseModel):
    """Settings section of a flow definition.

    Attributes:
        llm: LLM provider configuration.
        tts: TTS provider configuration.
        stt: STT provider configuration.
        max_duration: Maximum conversation duration in seconds.
        language: Default language code.
    """

    llm: Dict[str, Any] = Field(default_factory=dict)
    tts: Dict[str, Any] = Field(default_factory=dict)
    stt: Dict[str, Any] = Field(default_factory=dict)
    max_duration: int = 300
    language: str = "zh-CN"


class IntentDef(BaseModel):
    """Definition of a single intent within an intent node.

    Attributes:
        name: Unique intent identifier.
        patterns: List of pattern strings for matching.
        next: ID of the next node to transition to.
    """

    name: str
    patterns: Optional[List[str]] = None
    next: str


class FlowNode(BaseModel):
    """A single node in the conversation flow.

    Attributes:
        id: Unique node identifier.
        type: Node type (greeting, intent, response, transfer, hangup, collect_input).
        message: Optional message to speak/display.
        next: Optional ID of the next node.
        intents: List of intent definitions (for intent type nodes).
        llm_prompt: LLM prompt template (for response type nodes).
        timeout: Timeout in seconds (for collect_input nodes).
        no_input_message: Message when no input received.
        no_input_retries: Number of retries on no input.
        transfer_to: Target for transfer nodes.
        variables: Variables to set in this node.
        condition: Conditional expression for branching.
    """

    id: str
    type: str
    message: Optional[str] = None
    next: Optional[str] = None
    intents: Optional[List[IntentDef]] = None
    llm_prompt: Optional[str] = None
    timeout: Optional[int] = None
    no_input_message: Optional[str] = None
    no_input_retries: Optional[int] = None
    transfer_to: Optional[str] = None
    variables: Optional[Dict[str, Any]] = None
    condition: Optional[str] = None

    @field_validator("type")
    @classmethod
    def validate_type(cls, v: str) -> str:
        """Validate that the node type is one of the supported types."""
        valid_types = {"greeting", "intent", "response", "transfer", "hangup", "collect_input"}
        if v not in valid_types:
            raise ValueError(f"Invalid node type '{v}'. Must be one of: {valid_types}")
        return v

    @model_validator(mode="after")
    def validate_node_consistency(self) -> "FlowNode":
        """Validate that required fields are present for each node type."""
        if self.type == "intent" and not self.intents:
            raise ValueError(f"Intent node '{self.id}' must have 'intents' defined.")
        if self.type == "response" and not self.llm_prompt:
            raise ValueError(f"Response node '{self.id}' must have 'llm_prompt' defined.")
        if self.type == "transfer" and not self.transfer_to:
            raise ValueError(f"Transfer node '{self.id}' must have 'transfer_to' defined.")
        return self


class FlowDefinition(BaseModel):
    """Top-level flow definition model.

    Attributes:
        name: Agent name.
        version: Flow version string.
        description: Agent description.
        settings: Flow settings.
        flow: Ordered list of flow nodes.
    """

    name: str
    version: str = "1.0"
    description: str = ""
    settings: FlowSettings = FlowSettings()
    flow: List[FlowNode] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_flow(self) -> "FlowDefinition":
        """Validate the flow for completeness and correctness."""
        if not self.flow:
            raise ValueError("Flow must contain at least one node.")
        node_ids = {node.id for node in self.flow}
        if len(node_ids) != len(self.flow):
            raise ValueError("Duplicate node IDs found in flow.")
        self._validate_references(node_ids)
        self._validate_start_node()
        return self

    def _validate_references(self, node_ids: Set[str]) -> None:
        """Validate that all node references point to existing nodes.

        Args:
            node_ids: Set of all defined node IDs.
        """
        for node in self.flow:
            if node.next and node.next not in node_ids:
                raise ValueError(
                    f"Node '{node.id}' references unknown next node '{node.next}'."
                )
            if node.intents:
                for intent in node.intents:
                    if intent.next not in node_ids:
                        raise ValueError(
                            f"Intent '{intent.name}' in node '{node.id}' references "
                            f"unknown next node '{intent.next}'."
                        )

    def _validate_start_node(self) -> None:
        """Validate that the first node is a greeting or collect_input node."""
        first = self.flow[0]
        if first.type not in ("greeting", "collect_input"):
            raise ValueError(
                f"First node must be 'greeting' or 'collect_input', got '{first.type}'."
            )


class FlowValidationError(Exception):
    """Raised when flow validation fails."""


class FlowParser:
    """Parses and validates YAML flow definitions.

    Attributes:
        definition: The parsed FlowDefinition object.
        errors: List of validation error messages.
    """

    def __init__(self) -> None:
        """Initialize the flow parser."""
        self.definition: Optional[FlowDefinition] = None
        self.errors: List[str] = []

    def parse_file(self, file_path: Path) -> FlowDefinition:
        """Parse a YAML flow definition from a file.

        Args:
            file_path: Path to the YAML file.

        Returns:
            The parsed FlowDefinition.

        Raises:
            FlowValidationError: If parsing or validation fails.
        """
        if not file_path.exists():
            raise FlowValidationError(f"Flow file not found: {file_path}")

        with open(file_path, "r", encoding="utf-8") as f:
            raw = yaml.safe_load(f)

        if not isinstance(raw, dict):
            raise FlowValidationError("Flow file must contain a YAML mapping at the top level.")

        return self.parse_dict(raw)

    def parse_dict(self, data: Dict[str, Any]) -> FlowDefinition:
        """Parse a flow definition from a dictionary.

        Args:
            data: Dictionary containing the flow definition.

        Returns:
            The parsed FlowDefinition.

        Raises:
            FlowValidationError: If validation fails.
        """
        self.errors = []
        try:
            self.definition = FlowDefinition(**data)
        except Exception as e:
            self.errors = self._extract_errors(e)
            raise FlowValidationError(
                f"Flow validation failed:\n" + "\n".join(f"  - {err}" for err in self.errors)
            ) from e
        return self.definition

    def validate(self) -> Tuple[bool, List[str]]:
        """Validate the current flow definition.

        Returns:
            Tuple of (is_valid, list_of_error_messages).
        """
        errors: List[str] = []
        if self.definition is None:
            return False, ["No flow definition loaded."]

        node_ids = {node.id for node in self.definition.flow}

        # Check for dead ends (nodes with no 'next' that are not terminal)
        for node in self.definition.flow:
            if node.type not in ("hangup", "transfer") and node.next is None:
                if node.type == "intent":
                    # Intent nodes can branch, so they don't need a default next
                    if node.intents:
                        has_default = any(i.name == "default" for i in node.intents)
                        if not has_default:
                            errors.append(
                                f"Node '{node.id}' (intent) has no default intent."
                            )
                else:
                    errors.append(
                        f"Node '{node.id}' ({node.type}) has no 'next' and is not a "
                        f"terminal node."
                    )

        # Check for unreachable nodes
        reachable = self._find_reachable_nodes(node_ids)
        unreachable = node_ids - reachable
        for uid in unreachable:
            errors.append(f"Node '{uid}' is unreachable from the start node.")

        # Check for cycles
        cycles = self._detect_cycles(node_ids)
        if cycles:
            errors.append(f"Cycle detected involving nodes: {', '.join(cycles)}")

        self.errors = errors
        return len(errors) == 0, errors

    def _find_reachable_nodes(self, node_ids: Set[str]) -> Set[str]:
        """Find all nodes reachable from the first node.

        Args:
            node_ids: Set of all node IDs.

        Returns:
            Set of reachable node IDs.
        """
        if not self.definition or not self.definition.flow:
            return set()

        node_map = {node.id: node for node in self.definition.flow}
        reachable: Set[str] = set()
        queue = [self.definition.flow[0].id]

        while queue:
            current = queue.pop(0)
            if current in reachable:
                continue
            reachable.add(current)
            node = node_map.get(current)
            if not node:
                continue
            if node.next:
                queue.append(node.next)
            if node.intents:
                for intent in node.intents:
                    queue.append(intent.next)

        return reachable

    def _detect_cycles(self, node_ids: Set[str]) -> Optional[List[str]]:
        """Detect problematic cycles in the flow graph using DFS.

        Cycles that include 'greeting', 'collect_input', or 'response' nodes
        are considered intentional conversation loops and are not flagged.

        Args:
            node_ids: Set of all node IDs.

        Returns:
            List of node IDs forming a problematic cycle, or None if none found.
        """
        if not self.definition:
            return None

        node_map = {node.id: node for node in self.definition.flow}
        visited: Set[str] = set()
        rec_stack: Set[str] = set()
        path: List[str] = []

        def _dfs(node_id: str) -> Optional[List[str]]:
            visited.add(node_id)
            rec_stack.add(node_id)
            path.append(node_id)

            node = node_map.get(node_id)
            if node:
                neighbors = []
                if node.next:
                    neighbors.append(node.next)
                if node.intents:
                    for intent in node.intents:
                        neighbors.append(intent.next)
                for neighbor in neighbors:
                    if neighbor not in visited:
                        result = _dfs(neighbor)
                        if result:
                            return result
                    elif neighbor in rec_stack:
                        cycle_start = path.index(neighbor)
                        cycle = path[cycle_start:]
                        # Cycles through greeting/collect_input/response are normal
                        cycle_has_loop_node = any(
                            node_map.get(nid) and node_map[nid].type in ("greeting", "collect_input", "response")
                            for nid in cycle
                        )
                        if not cycle_has_loop_node:
                            return cycle

            path.pop()
            rec_stack.remove(node_id)
            return None

        for node_id in node_ids:
            if node_id not in visited:
                result = _dfs(node_id)
                if result:
                    return result
        return None

    def get_node(self, node_id: str) -> Optional[FlowNode]:
        """Get a flow node by its ID.

        Args:
            node_id: The node ID to look up.

        Returns:
            The FlowNode or None if not found.
        """
        if not self.definition:
            return None
        for node in self.definition.flow:
            if node.id == node_id:
                return node
        return None

    def get_start_node(self) -> Optional[FlowNode]:
        """Get the first node in the flow.

        Returns:
            The first FlowNode or None if no flow is loaded.
        """
        if self.definition and self.definition.flow:
            return self.definition.flow[0]
        return None

    def get_node_map(self) -> Dict[str, FlowNode]:
        """Get a mapping of node IDs to FlowNode objects.

        Returns:
            Dictionary mapping node IDs to their FlowNode objects.
        """
        if not self.definition:
            return {}
        return {node.id: node for node in self.definition.flow}

    @staticmethod
    def _extract_errors(exception: Exception) -> List[str]:
        """Extract user-friendly error messages from a pydantic validation error.

        Args:
            exception: The exception to extract errors from.

        Returns:
            List of error message strings.
        """
        errors: List[str] = []
        if hasattr(exception, "errors"):
            for err in exception.errors():  # type: ignore[attr-defined]
                loc = " -> ".join(str(l) for l in err.get("loc", []))
                msg = err.get("msg", str(err))
                errors.append(f"{loc}: {msg}" if loc else msg)
        else:
            errors.append(str(exception))
        return errors
