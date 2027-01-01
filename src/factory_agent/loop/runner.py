"""L1 手写闭环：感知-决策-行动-再感知。"""

import time
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Protocol

from factory_agent.loop.budget import Budget
from factory_agent.memory.trace import TraceEvent
from factory_agent.model.base import ModelClient, ToolResult, Usage
from factory_agent.tools.registry import ToolRegistry


class RunStatus(StrEnum):
    DONE = "done"
    BLOCKED = "blocked"
    BUDGET_EXCEEDED = "budget_exceeded"
    ERROR = "error"


@dataclass(frozen=True)
class RunRequest:
    task: str
    budget: Budget = field(default_factory=Budget)


@dataclass(frozen=True)
class RunResult:
    """非 DONE 时 reason 说明原因，answer 与 tool_results 保留已有进度。"""

    status: RunStatus
    answer: str
    trace_id: str
    reason: str = ""
    turns: int = 0
    usage: Usage = field(default_factory=Usage)
    tool_results: tuple[ToolResult, ...] = ()


class TraceSink(Protocol):
    def start(self) -> str: ...

    def record(self, event: TraceEvent) -> None: ...


@dataclass(frozen=True)
class RunnerLimits:
    max_output_tokens: int = 4096
    max_tool_output_chars: int = 8000
    max_identical_calls: int = 3


class AgentRunner:
    def __init__(
        self,
        *,
        model: ModelClient,
        registry: ToolRegistry,
        system_prompt: str,
        trace: TraceSink,
        redact: Callable[[str], str],
        limits: RunnerLimits = RunnerLimits(),
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._model = model
        self._registry = registry
        self._system_prompt = system_prompt
        self._trace = trace
        self._redact = redact
        self._limits = limits
        self._clock = clock

    def run(self, request: RunRequest) -> RunResult:
        """执行闭环直到完成、受阻、超限或出错；任何情况都返回 RunResult，不抛异常。

        行为约定：
        - 每次模型调用前检查预算；超限返回 BUDGET_EXCEEDED。
        - 按 loop.stop.decide 处理 stop_reason：FINISH→DONE，BLOCK→BLOCKED，FAIL→ERROR。
        - 工具一律经 tools.guard.execute_tool 执行；同一轮的多个调用全部回传结果。
        - 发给模型的任务文本与工具结果先经 self._redact，工具结果再裁剪。
        - 同名同参调用累计超过 limits.max_identical_calls 次时返回 BLOCKED。
        - 模型调用异常返回 ERROR，保留此前的 tool_results。
        - 每轮写一条 TraceEvent。
        """
        raise NotImplementedError("TODO T1.1: 手写闭环")
