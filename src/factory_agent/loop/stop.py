"""stop_reason 分类。"""

from enum import StrEnum

from factory_agent.model.base import StopReason


class StopAction(StrEnum):
    FINISH = "finish"
    CONTINUE = "continue"
    BLOCK = "block"
    FAIL = "fail"


def decide(reason: StopReason) -> StopAction:
    """end_turn→FINISH，tool_use→CONTINUE，refusal→BLOCK，max_tokens 与其他→FAIL。"""
    raise NotImplementedError("TODO T1.2: 终止判断")
