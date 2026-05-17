"""Core conversation engine for VoiceFlow.

Processes the audio/text input -> STT -> LLM reasoning -> TTS -> audio/text output pipeline.
Manages conversation state, context, history, interruptions, transfers, and timeouts.
"""

import asyncio
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, AsyncIterator, Dict, List, Optional

from voiceflow.channels.base import (
    BaseChannel,
    ChannelEvent,
    ChannelEventType,
    ChannelMessage,
)
from voiceflow.flow import FlowDefinition, FlowNode, FlowParser
from voiceflow.models.base import (
    BaseLLM,
    BaseSTT,
    BaseTTS,
    LLMMessage,
    LLMResponse,
    TTSConfig,
)
from voiceflow.plugins.loader import PluginLoader
from voiceflow.utils import match_patterns, render_template


class ConversationState(str, Enum):
    """States of a conversation session."""

    IDLE = "idle"
    GREETING = "greeting"
    AWAITING_INPUT = "awaiting_input"
    PROCESSING = "processing"
    RESPONDING = "responding"
    TRANSFERRING = "transferring"
    HANGUP = "hangup"
    ERROR = "error"


@dataclass
class ConversationContext:
    """Context for a single conversation session.

    Attributes:
        session_id: Unique session identifier.
        caller_id: Caller/user identifier.
        variables: User-defined variables accumulated during the conversation.
        history: List of LLM messages for context.
        current_node_id: ID of the currently active flow node.
        state: Current conversation state.
        start_time: Unix timestamp of conversation start.
        turn_count: Number of conversation turns.
        no_input_count: Consecutive no-input count.
        metadata: Additional metadata.
    """

    session_id: str = ""
    caller_id: str = ""
    variables: Dict[str, Any] = field(default_factory=dict)
    history: List[LLMMessage] = field(default_factory=list)
    current_node_id: str = ""
    state: ConversationState = ConversationState.IDLE
    start_time: float = field(default_factory=time.time)
    turn_count: int = 0
    no_input_count: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def duration(self) -> float:
        """Get the conversation duration in seconds.

        Returns:
            Duration since start_time.
        """
        return time.time() - self.start_time


class ConversationEngine:
    """Core conversation engine that orchestrates the voice AI pipeline.

    Processes events from a channel, manages flow state, and coordinates
    LLM/TTS/STT model calls.
    """

    def __init__(
        self,
        flow_definition: FlowDefinition,
        llm: Optional[BaseLLM] = None,
        tts: Optional[BaseTTS] = None,
        stt: Optional[BaseSTT] = None,
        max_duration: int = 300,
    ) -> None:
        """Initialize the conversation engine.

        Args:
            flow_definition: The parsed flow definition.
            llm: LLM adapter instance.
            tts: TTS adapter instance.
            stt: STT adapter instance.
            max_duration: Maximum conversation duration in seconds.
        """
        self.flow = flow_definition
        self.llm = llm
        self.tts = tts
        self.stt = stt
        self.max_duration = max_duration
        self.node_map = {node.id: node for node in flow_definition.flow}
        self._contexts: Dict[str, ConversationContext] = {}

    def _get_or_create_context(
        self, session_id: str, caller_id: str = ""
    ) -> ConversationContext:
        """Get or create a conversation context for a session.

        Args:
            session_id: Unique session identifier.
            caller_id: Caller/user identifier.

        Returns:
            The conversation context.
        """
        if session_id not in self._contexts:
            self._contexts[session_id] = ConversationContext(
                session_id=session_id,
                caller_id=caller_id,
            )
        return self._contexts[session_id]

    async def process_event(self, event: ChannelEvent) -> List[ChannelMessage]:
        """Process a channel event and return response messages.

        Args:
            event: The channel event to process.

        Returns:
            List of response messages to send back through the channel.
        """
        ctx = self._get_or_create_context(event.session_id, event.caller_id)
        messages: List[ChannelMessage] = []

        # Check conversation timeout
        if ctx.duration > self.max_duration:
            messages.append(
                ChannelMessage(text="抱歉，通话时间已到，再见！")
            )
            ctx.state = ConversationState.HANGUP
            return messages

        if event.event_type == ChannelEventType.CONNECTED:
            # Start the conversation from the first node
            messages.extend(await self._execute_node(ctx, self.flow.flow[0]))

        elif event.event_type == ChannelEventType.MESSAGE:
            text = event.data.get("text", "")
            if not text:
                ctx.no_input_count += 1
                node = self.node_map.get(ctx.current_node_id)
                if node and node.no_input_message:
                    messages.append(ChannelMessage(text=node.no_input_message))
                    if ctx.no_input_count >= (node.no_input_retries or 3):
                        messages.append(
                            ChannelMessage(text="未收到您的输入，通话结束。")
                        )
                        ctx.state = ConversationState.HANGUP
                    return messages
            else:
                ctx.no_input_count = 0
                ctx.turn_count += 1
                ctx.variables["user_input"] = text
                ctx.history.append(LLMMessage(role="user", content=text))

            # Process current node
            node = self.node_map.get(ctx.current_node_id)
            if node:
                messages.extend(await self._process_node(ctx, node, text))

        elif event.event_type == ChannelEventType.AUDIO:
            audio_data = event.data.get("audio", b"")
            if self.stt and audio_data:
                result = await self.stt.transcribe(audio_data)
                if result.text:
                    ctx.variables["user_input"] = result.text
                    ctx.history.append(LLMMessage(role="user", content=result.text))
                    node = self.node_map.get(ctx.current_node_id)
                    if node:
                        messages.extend(await self._process_node(ctx, node, result.text))

        elif event.event_type == ChannelEventType.HANGUP:
            ctx.state = ConversationState.HANGUP
            messages.append(ChannelMessage(text="通话已结束。"))

        elif event.event_type == ChannelEventType.TIMEOUT:
            ctx.no_input_count += 1
            node = self.node_map.get(ctx.current_node_id)
            if node and node.no_input_message:
                messages.append(ChannelMessage(text=node.no_input_message))

        return messages

    async def _execute_node(
        self, ctx: ConversationContext, node: FlowNode
    ) -> List[ChannelMessage]:
        """Execute a flow node and return response messages.

        Args:
            ctx: The conversation context.
            node: The flow node to execute.

        Returns:
            List of response messages.
        """
        ctx.current_node_id = node.id
        messages: List[ChannelMessage] = []

        if node.variables:
            ctx.variables.update(node.variables)

        if node.type == "greeting":
            ctx.state = ConversationState.GREETING
            if node.message:
                rendered = render_template(node.message, ctx.variables)
                messages.append(ChannelMessage(text=rendered))
            if node.next:
                next_node = self.node_map.get(node.next)
                if next_node:
                    messages.extend(await self._execute_node(ctx, next_node))

        elif node.type == "collect_input":
            ctx.state = ConversationState.AWAITING_INPUT
            if node.message:
                rendered = render_template(node.message, ctx.variables)
                messages.append(ChannelMessage(text=rendered))

        elif node.type == "intent":
            ctx.state = ConversationState.PROCESSING
            # If we have user input, process intents immediately
            user_input = ctx.variables.get("user_input", "")
            if user_input and node.intents:
                matched = False
                for intent in node.intents:
                    if intent.name == "default":
                        continue
                    if intent.patterns and match_patterns(user_input, intent.patterns):
                        matched = True
                        next_node = self.node_map.get(intent.next)
                        if next_node:
                            messages.extend(await self._execute_node(ctx, next_node))
                        break
                if not matched:
                    default_intent = next(
                        (i for i in node.intents if i.name == "default"), None
                    )
                    if default_intent:
                        next_node = self.node_map.get(default_intent.next)
                        if next_node:
                            messages.extend(await self._execute_node(ctx, next_node))
                    elif node.next:
                        next_node = self.node_map.get(node.next)
                        if next_node:
                            messages.extend(await self._execute_node(ctx, next_node))

        elif node.type == "response":
            ctx.state = ConversationState.RESPONDING
            messages.extend(await self._handle_response_node(ctx, node))

        elif node.type == "transfer":
            ctx.state = ConversationState.TRANSFERRING
            if node.message:
                messages.append(ChannelMessage(text=node.message))
            messages.append(
                ChannelMessage(
                    text=f"正在为您转接...",
                    metadata={"transfer_to": node.transfer_to},
                )
            )

        elif node.type == "hangup":
            ctx.state = ConversationState.HANGUP
            if node.message:
                rendered = render_template(node.message, ctx.variables)
                messages.append(ChannelMessage(text=rendered))

        return messages

    async def _process_node(
        self, ctx: ConversationContext, node: FlowNode, user_input: str
    ) -> List[ChannelMessage]:
        """Process user input against the current node.

        Args:
            ctx: The conversation context.
            node: The current flow node.
            user_input: The user's input text.

        Returns:
            List of response messages.
        """
        messages: List[ChannelMessage] = []

        if node.type == "intent" and node.intents:
            matched = False
            for intent in node.intents:
                if intent.name == "default":
                    continue
                if intent.patterns and match_patterns(user_input, intent.patterns):
                    matched = True
                    next_node = self.node_map.get(intent.next)
                    if next_node:
                        messages.extend(await self._execute_node(ctx, next_node))
                    break

            if not matched:
                # Check for default intent
                default_intent = next(
                    (i for i in node.intents if i.name == "default"), None
                )
                if default_intent:
                    next_node = self.node_map.get(default_intent.next)
                    if next_node:
                        messages.extend(await self._execute_node(ctx, next_node))
                elif node.next:
                    next_node = self.node_map.get(node.next)
                    if next_node:
                        messages.extend(await self._execute_node(ctx, next_node))

        elif node.type == "collect_input":
            if node.next:
                next_node = self.node_map.get(node.next)
                if next_node:
                    messages.extend(await self._execute_node(ctx, next_node))

        elif node.type == "response":
            messages.extend(await self._handle_response_node(ctx, node))

        return messages

    async def _handle_response_node(
        self, ctx: ConversationContext, node: FlowNode
    ) -> List[ChannelMessage]:
        """Handle a response node by calling the LLM.

        Args:
            ctx: The conversation context.
            node: The response flow node.

        Returns:
            List of response messages.
        """
        messages: List[ChannelMessage] = []

        if not self.llm:
            messages.append(
                ChannelMessage(text="[LLM not configured - cannot generate response]")
            )
            if node.next:
                next_node = self.node_map.get(node.next)
                if next_node:
                    messages.extend(await self._execute_node(ctx, next_node))
            return messages

        # Build prompt from template
        prompt = render_template(node.llm_prompt or "", ctx.variables)

        # Build message list with system prompt and history
        llm_messages = [LLMMessage(role="system", content=prompt)]
        # Include recent history (last 10 messages for context window management)
        recent_history = ctx.history[-10:]
        llm_messages.extend(recent_history)

        try:
            response = await self.llm.generate(
                messages=llm_messages,
                temperature=0.7,
                max_tokens=1024,
            )
            ctx.history.append(LLMMessage(role="assistant", content=response.content))
            messages.append(ChannelMessage(text=response.content))
        except Exception as e:
            messages.append(
                ChannelMessage(text=f"抱歉，处理时出现错误：{str(e)}")
            )

        # Move to next node
        if node.next:
            next_node = self.node_map.get(node.next)
            if next_node:
                messages.extend(await self._execute_node(ctx, next_node))

        return messages

    async def start_conversation(
        self, session_id: str, caller_id: str = ""
    ) -> List[ChannelMessage]:
        """Start a new conversation session.

        Args:
            session_id: Unique session identifier.
            caller_id: Caller/user identifier.

        Returns:
            List of initial response messages (e.g. greeting).
        """
        ctx = self._get_or_create_context(session_id, caller_id)
        ctx.state = ConversationState.GREETING
        ctx.start_time = time.time()

        start_node = self.flow.flow[0]
        return await self._execute_node(ctx, start_node)

    def get_context(self, session_id: str) -> Optional[ConversationContext]:
        """Get the conversation context for a session.

        Args:
            session_id: Unique session identifier.

        Returns:
            The conversation context or None if not found.
        """
        return self._contexts.get(session_id)

    def end_conversation(self, session_id: str) -> None:
        """End a conversation session and clean up.

        Args:
            session_id: Unique session identifier.
        """
        ctx = self._contexts.get(session_id)
        if ctx:
            ctx.state = ConversationState.HANGUP
        self._contexts.pop(session_id, None)

    def list_sessions(self) -> List[str]:
        """List all active conversation session IDs.

        Returns:
            List of session ID strings.
        """
        return list(self._contexts.keys())
