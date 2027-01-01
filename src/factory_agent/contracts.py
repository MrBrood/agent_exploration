"""工厂数据与外部依赖的接口。实现放在 fixtures/，由 api/app.py 注入。"""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import Protocol


class Quality(StrEnum):
    GOOD = "good"
    BAD = "bad"
    UNCERTAIN = "uncertain"


@dataclass(frozen=True)
class Point:
    tag: str
    timestamp: datetime
    value: float
    quality: Quality = Quality.GOOD


@dataclass(frozen=True)
class Alarm:
    code: str
    device: str
    timestamp: datetime
    message: str
    active: bool = True


@dataclass(frozen=True)
class DocHit:
    source: str
    text: str
    score: float


class FactoryReader(Protocol):
    """虚拟工厂只读接口。不得加入写入、故障注入或读取标准答案的方法。"""

    def read_current(self, tag: str) -> Point: ...

    def read_history(self, tag: str, minutes: int) -> Sequence[Point]: ...

    def read_alarms(self, minutes: int) -> Sequence[Alarm]: ...


class DocSearcher(Protocol):
    def search(self, query: str, top_k: int) -> Sequence[DocHit]: ...
