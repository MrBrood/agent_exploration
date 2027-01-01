"""工具输出裁剪与时序数据摘要。"""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Literal

from factory_agent.contracts import Point


@dataclass(frozen=True)
class SeriesSummary:
    """除 total_count 与 bad_count 外，各项只统计质量为 good 的点；没有 good 点时为 None。"""

    total_count: int
    bad_count: int
    first: float | None
    last: float | None
    minimum: float | None
    maximum: float | None
    trend: Literal["rising", "falling", "flat"] | None
    change_points: tuple[datetime, ...] = ()


def truncate_output(text: str, max_chars: int) -> str:
    """超长时保留首尾并注明已截断，返回长度不超过 max_chars；未超长原样返回。"""
    raise NotImplementedError("TODO T1.5: 输出裁剪")


def summarize_series(points: Sequence[Point]) -> SeriesSummary:
    """计算趋势、极值与突变点。

    bad_count 统计所有非 good 的点。趋势和突变点的算法与阈值自行决定，并在此处写明依据。
    """
    raise NotImplementedError("TODO T1.5: 时序摘要")
