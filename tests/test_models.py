"""Tests for VoiceFlow model adapters."""

import pytest
from typing import List

from voiceflow.models.base import (
    BaseLLM,
    BaseSTT,
    BaseTTS,
    LLMMessage,
    LLMResponse,
    STTResult,
    TTSConfig,
    TTSResult,
)
from voiceflow.models.llm.openai_llm import OpenAILLM
from voiceflow.models.llm.aliyun_llm import AliyunLLM
from voiceflow.models.llm.ollama_llm import OllamaLLM
from voiceflow.models.tts.edge_tts import EdgeTTS
from voiceflow.models.tts.aliyun_tts import AliyunTTS
from voiceflow.models.stt.openai_stt import OpenAISTT
from voiceflow.models.stt.aliyun_stt import AliyunSTT
from voiceflow.simulator import MockLLM


class TestBaseModels:
    """Tests for base model data classes."""

    def test_llm_message(self) -> None:
        """Test LLMMessage creation."""
        msg = LLMMessage(role="user", content="Hello")
        assert msg.role == "user"
        assert msg.content == "Hello"

    def test_llm_response(self) -> None:
        """Test LLMResponse creation."""
        resp = LLMResponse(content="Hi", finish_reason="stop", model="test")
        assert resp.content == "Hi"
        assert resp.finish_reason == "stop"
        assert resp.model == "test"
        assert resp.usage == {}

    def test_tts_config(self) -> None:
        """Test TTSConfig creation."""
        config = TTSConfig(voice="test-voice", speed=1.5, pitch=0.8)
        assert config.voice == "test-voice"
        assert config.speed == 1.5
        assert config.pitch == 0.8

    def test_tts_result(self) -> None:
        """Test TTSResult creation."""
        result = TTSResult(audio_data=b"fake", duration_ms=1000, format="wav")
        assert result.audio_data == b"fake"
        assert result.duration_ms == 1000
        assert result.format == "wav"

    def test_stt_result(self) -> None:
        """Test STTResult creation."""
        result = STTResult(text="hello", confidence=0.95, language="en")
        assert result.text == "hello"
        assert result.confidence == 0.95
        assert result.language == "en"


class TestOpenAILLM:
    """Tests for OpenAI LLM adapter."""

    def test_provider_name(self) -> None:
        """Test provider name is 'openai'."""
        llm = OpenAILLM()
        assert llm.provider_name == "openai"

    def test_default_base_url(self) -> None:
        """Test default base URL is OpenAI."""
        llm = OpenAILLM()
        assert "openai.com" in llm.base_url

    def test_custom_base_url(self) -> None:
        """Test custom base URL for DeepSeek etc."""
        llm = OpenAILLM(base_url="https://api.deepseek.com/v1")
        assert "deepseek.com" in llm.base_url

    def test_list_models(self) -> None:
        """Test listing models returns known models."""
        llm = OpenAILLM()
        models = llm.list_models()
        assert "gpt-4o-mini" in models
        assert "gpt-4o" in models
        assert len(models) > 0

    def test_build_headers_with_key(self) -> None:
        """Test header building includes auth with API key."""
        llm = OpenAILLM(api_key="sk-test123")
        headers = llm._build_headers()
        assert headers["Authorization"] == "Bearer sk-test123"

    def test_build_headers_without_key(self) -> None:
        """Test header building without API key."""
        llm = OpenAILLM()
        headers = llm._build_headers()
        assert "Authorization" not in headers


class TestAliyunLLM:
    """Tests for Aliyun LLM adapter."""

    def test_provider_name(self) -> None:
        """Test provider name is 'aliyun'."""
        llm = AliyunLLM()
        assert llm.provider_name == "aliyun"

    def test_default_base_url(self) -> None:
        """Test default base URL is DashScope."""
        llm = AliyunLLM()
        assert "dashscope" in llm.base_url

    def test_list_models(self) -> None:
        """Test listing models returns Qwen models."""
        llm = AliyunLLM()
        models = llm.list_models()
        assert "qwen-plus" in models
        assert "qwen-max" in models


class TestOllamaLLM:
    """Tests for Ollama LLM adapter."""

    def test_provider_name(self) -> None:
        """Test provider name is 'ollama'."""
        llm = OllamaLLM()
        assert llm.provider_name == "ollama"

    def test_default_base_url(self) -> None:
        """Test default base URL is localhost."""
        llm = OllamaLLM()
        assert "localhost:11434" in llm.base_url

    def test_list_models(self) -> None:
        """Test listing models returns known models."""
        llm = OllamaLLM()
        models = llm.list_models()
        assert "llama3" in models
        assert "mistral" in models


class TestEdgeTTS:
    """Tests for Edge TTS adapter."""

    def test_provider_name(self) -> None:
        """Test provider name is 'edge'."""
        tts = EdgeTTS()
        assert tts.provider_name == "edge"

    def test_list_voices(self) -> None:
        """Test listing voices returns known voices."""
        tts = EdgeTTS()
        voices = tts.list_voices()
        assert len(voices) > 0
        voice_ids = [v["id"] for v in voices]
        assert "zh-CN-XiaoxiaoNeural" in voice_ids

    def test_build_ssml(self) -> None:
        """Test SSML generation."""
        tts = EdgeTTS(voice="zh-CN-XiaoxiaoNeural")
        ssml = tts._build_ssml("Hello world")
        assert "zh-CN-XiaoxiaoNeural" in ssml
        assert "Hello world" in ssml
        assert "<speak" in ssml


class TestAliyunTTS:
    """Tests for Aliyun TTS adapter."""

    def test_provider_name(self) -> None:
        """Test provider name is 'aliyun'."""
        tts = AliyunTTS()
        assert tts.provider_name == "aliyun"

    def test_list_voices(self) -> None:
        """Test listing voices returns known voices."""
        tts = AliyunTTS()
        voices = tts.list_voices()
        assert len(voices) > 0
        voice_ids = [v["id"] for v in voices]
        assert "zhixiaoxia" in voice_ids


class TestOpenAISTT:
    """Tests for OpenAI STT adapter."""

    def test_provider_name(self) -> None:
        """Test provider name is 'openai'."""
        stt = OpenAISTT()
        assert stt.provider_name == "openai"

    def test_default_model(self) -> None:
        """Test default model is whisper-1."""
        stt = OpenAISTT()
        assert stt.model == "whisper-1"

    def test_transcribe_file_not_found(self) -> None:
        """Test transcribing non-existent file raises error."""
        stt = OpenAISTT()
        with pytest.raises(FileNotFoundError):
            import asyncio
            asyncio.get_event_loop().run_until_complete(
                stt.transcribe_file("/nonexistent/audio.wav")
            )


class TestAliyunSTT:
    """Tests for Aliyun STT adapter."""

    def test_provider_name(self) -> None:
        """Test provider name is 'aliyun'."""
        stt = AliyunSTT()
        assert stt.provider_name == "aliyun"

    def test_default_model(self) -> None:
        """Test default model is paraformer-v2."""
        stt = AliyunSTT()
        assert stt.model == "paraformer-v2"


class TestMockLLM:
    """Tests for MockLLM."""

    @pytest.mark.asyncio
    async def test_generate_returns_response(self) -> None:
        """Test that generate returns an LLMResponse."""
        llm = MockLLM()
        response = await llm.generate(
            messages=[LLMMessage(role="user", content="test")]
        )
        assert isinstance(response, LLMResponse)
        assert response.content != ""

    @pytest.mark.asyncio
    async def test_generate_pattern_matching(self) -> None:
        """Test pattern matching in mock responses."""
        llm = MockLLM(responses={"weather": "It's sunny!"})
        response = await llm.generate(
            messages=[LLMMessage(role="user", content="What's the weather?")]
        )
        assert response.content == "It's sunny!"

    @pytest.mark.asyncio
    async def test_generate_case_insensitive(self) -> None:
        """Test that pattern matching is case-insensitive."""
        llm = MockLLM(responses={"hello": "Hi!"})
        response = await llm.generate(
            messages=[LLMMessage(role="user", content="HELLO WORLD")]
        )
        assert response.content == "Hi!"

    @pytest.mark.asyncio
    async def test_stream_yields_content(self) -> None:
        """Test that stream yields content."""
        llm = MockLLM()
        chunks = []
        async for chunk in llm.stream(
            messages=[LLMMessage(role="user", content="test")]
        ):
            chunks.append(chunk)
        assert len(chunks) >= 1
        assert all(isinstance(c, str) for c in chunks)
