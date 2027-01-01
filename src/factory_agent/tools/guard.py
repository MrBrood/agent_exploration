"""权限与参数校验。所有工具调用都必须经过 execute_tool。

设备状态复核与执行后回读随写工具在 T3.3 加入。
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from factory_agent.model.base import ToolCall, ToolResult
from factory_agent.tools.registry import Tool, ToolRegistry


class PermissionDenied(Exception):
    pass


@dataclass(frozen=True)
class Approval:
    """一次人工批准，只对指定工具和指定参数有效。"""

    tool_name: str
    arguments: dict[str, Any]
    approved_by: str
    expires_at: datetime


@dataclass(frozen=True)
class SetpointLimit:
    minimum: float
    maximum: float


def authorize(
    tool: Tool,
    arguments: dict[str, Any],
    *,
    approval: Approval | None,
    now: datetime,
) -> None:
    """不允许执行时抛 PermissionDenied。

    - L0 直接放行；L3 一律拒绝，即使带有批准。
    - L1/L2 需要批准，且工具名、参数一致，now 早于 expires_at。
    """
    raise NotImplementedError("TODO T0.3: 权限矩阵")


def check_setpoint(tag: str, value: float, limits: Mapping[str, SetpointLimit]) -> None:
    """tag 不在白名单、value 越界或不是有限数时抛 PermissionDenied。边界值允许。"""
    raise NotImplementedError("TODO T0.3: 设定值范围校验")


def execute_tool(
    registry: ToolRegistry,
    call: ToolCall,
    *,
    now: datetime,
    approval: Approval | None = None,
) -> ToolResult:
    """白名单 → 参数校验 → 授权 → 执行，返回 JSON 文本结果。

    未知工具、参数错误、越权和 handler 异常都返回 is_error=True，不向上抛，
    使模型能据此调整。错误内容不得包含堆栈。
    """
    raise NotImplementedError("TODO T0.3: 受控执行入口")
