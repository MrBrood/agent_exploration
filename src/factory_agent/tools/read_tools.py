"""L0 只读工具：search_docs、read_point、query_alarms。"""

from pydantic import BaseModel, Field

from factory_agent.contracts import DocSearcher, FactoryReader
from factory_agent.tools.registry import Tool


class SearchDocsArgs(BaseModel):
    query: str = Field(min_length=1, description="检索内容，例如报警代码或故障现象")
    top_k: int = Field(default=5, ge=1, le=10, description="返回条数")


class ReadPointArgs(BaseModel):
    tag: str = Field(min_length=1, description="点位名")
    history_minutes: int = Field(default=60, ge=1, le=1440, description="历史窗口（分钟）")


class QueryAlarmsArgs(BaseModel):
    since_minutes: int = Field(default=60, ge=1, le=1440, description="查询最近多少分钟")


def build_read_tools(reader: FactoryReader, docs: DocSearcher) -> list[Tool]:
    """构造三个 L0 工具。

    返回内容约定：
    - search_docs: {"hits": [{"source", "text", "score"}]}，source 供结论引用。
    - read_point: {"current": {"value", "quality", "timestamp"}, "summary": {...}}，
      summary 来自 loop.truncate.summarize_series，不得包含原始序列。
    - query_alarms: {"alarms": [{"code", "device", "timestamp", "message", "active"}]}
    每次调用用 logging 记录工具名与参数。
    """
    raise NotImplementedError("TODO T1.4: 三个只读工具")
