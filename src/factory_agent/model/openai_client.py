"""OpenAI Chat Completions API 适配。"""

from collections.abc import Sequence
from typing import Any

from factory_agent.model.base import Message, ModelResponse, ToolSchema


class OpenAIClient:
    def __init__(self, model: str, client: Any = None) -> None:
        if client is None:
            import openai

            client = openai.OpenAI()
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
        """调用 self._client.chat.completions.create 并转换成 ModelResponse。

        要点：
        - function.arguments 是 JSON 字符串，可能不合法，需决定如何上报。
        - 每个工具结果是一条 role="tool" 的消息，tool_call_id 与调用对应。
        - 拒答可能体现在 message.refusal 或 finish_reason="content_filter"。
        """
        raise NotImplementedError("TODO T0.4: OpenAI 适配器")
