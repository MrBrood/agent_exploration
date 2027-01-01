"""Anthropic Messages API 适配。"""

from collections.abc import Sequence
from typing import Any

from factory_agent.model.base import Message, ModelResponse, ToolSchema


class AnthropicClient:
    def __init__(self, model: str, client: Any = None) -> None:
        if client is None:
            import anthropic

            client = anthropic.Anthropic()
        self._model = model
        self._client = client

    def complete(
        self,
        *,
        system: str,
        messages: Sequence[Message],
        tools: Sequence[ToolSchema],
        max_output_tokens: int,
        timeout_s: float,
    ) -> ModelResponse:
        """调用 self._client.messages.create 并转换成 ModelResponse。

        要点：
        - 工具结果以 user 消息中的 tool_result 块回传，tool_use_id 与调用对应。
        - 未识别的 stop_reason 映射为 StopReason.OTHER，不得当作正常结束。
        """
        raise NotImplementedError("TODO T0.4: Anthropic 适配器")
