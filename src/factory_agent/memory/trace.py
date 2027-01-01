"""最小 trace：每轮一条 JSONL。OpenTelemetry + Langfuse 在 L5 接入。"""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class TraceEvent:
    trace_id: str
    turn: int
    input: str
    tool_calls: tuple[dict[str, Any], ...]
    input_tokens: int
    output_tokens: int
    duration_ms: float


class TraceRecorder:
    def __init__(self, directory: Path, redact: Callable[[str], str]) -> None:
        self._directory = directory
        self._redact = redact

    def start(self) -> str:
        """生成唯一 trace_id。"""
        raise NotImplementedError("TODO T1.8: 生成 trace_id")

    def record(self, event: TraceEvent) -> None:
        """追加一条记录。落盘前 input 与 tool_calls 都要脱敏。"""
        raise NotImplementedError("TODO T1.8: 写入 trace")

    def load(self, trace_id: str) -> list[TraceEvent]:
        """按 turn 顺序返回；未知 trace_id 返回空列表。trace_id 来自外部，不得造成路径越界。"""
        raise NotImplementedError("TODO T1.8: 查询 trace")
