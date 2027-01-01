"""工具白名单、权限分级与幂等键。"""

from collections.abc import Callable
from dataclasses import dataclass
from enum import IntEnum
from typing import Any

from pydantic import BaseModel

from factory_agent.model.base import ToolSchema


class PermissionLevel(IntEnum):
    L0_READ = 0
    L1_WORK_ORDER = 1
    L2_SETPOINT = 2
    L3_FORBIDDEN = 3


@dataclass(frozen=True)
class Tool:
    """handler 接收校验后的 args_model 实例，返回可 JSON 序列化的对象。"""

    name: str
    description: str
    level: PermissionLevel
    args_model: type[BaseModel]
    handler: Callable[[Any], Any]

    @property
    def schema(self) -> ToolSchema:
        return ToolSchema(self.name, self.description, self.args_model.model_json_schema())


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        """登记工具。L3 工具和重名工具抛 ValueError。"""
        raise NotImplementedError("TODO T0.3: 工具登记")

    def get(self, name: str) -> Tool | None:
        """不在白名单内返回 None。"""
        raise NotImplementedError("TODO T0.3: 白名单查询")

    def schemas(self) -> list[ToolSchema]:
        """提供给模型的工具说明，顺序稳定。"""
        raise NotImplementedError("TODO T0.3: 工具说明列表")


def idempotency_key(name: str, arguments: dict[str, Any]) -> str:
    """同名且参数等价的调用得到同一个键，与参数书写顺序无关。

    L1 用于重复调用检测，L3 层用于写操作防重。
    """
    raise NotImplementedError("TODO T0.3: 幂等键")
