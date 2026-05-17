"""STT adapter package."""

from voiceflow.models.stt.openai_stt import OpenAISTT
from voiceflow.models.stt.aliyun_stt import AliyunSTT

__all__ = ["OpenAISTT", "AliyunSTT"]
