"""步数、时间、token 上限。"""

import time
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum

from factory_agent.model.base import Usage


@dataclass(frozen=True)
class Budget:
    max_turns: int = 20
    max_tokens: int = 80_000
    timeout_s: float = 300.0


class BudgetLimit(StrEnum):
    TURNS = "turns"
    TOKENS = "tokens"
    TIME = "time"


class BudgetTracker:
    """从构造时开始计时。clock 可注入，便于测试。"""

    def __init__(self, budget: Budget, clock: Callable[[], float] = time.monotonic) -> None:
        self._budget = budget
        self._clock = clock
        self._started_at = clock()

    def record_turn(self, usage: Usage) -> None:
        """一次模型调用记一轮，累计输入与输出 token。"""
        raise NotImplementedError("TODO T1.3: 记录用量")

    def exceeded(self) -> BudgetLimit | None:
        """任一用量达到上限（>=）即返回对应项，否则返回 None。"""
        raise NotImplementedError("TODO T1.3: 上限判断")

    def remaining_s(self) -> float:
        """剩余时间，不小于 0，用作单次模型调用的超时。"""
        raise NotImplementedError("TODO T1.3: 剩余时间")
