"""本地文档检索，实现 factory_agent.contracts.DocSearcher。"""

from collections.abc import Sequence
from pathlib import Path

from factory_agent.contracts import DocHit


class LocalDocSearcher:
    """阶段二的检索系统可在此接入；知识库中不得放入故障场景说明。"""

    def __init__(self, directory: Path) -> None:
        self._directory = directory

    def search(self, query: str, top_k: int) -> Sequence[DocHit]:
        """按相关性降序返回至多 top_k 条；无匹配时返回空列表。"""
        raise NotImplementedError("TODO T1.4: 文档检索")
