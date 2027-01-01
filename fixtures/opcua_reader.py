"""虚拟工厂 OPC UA 只读接入，实现 factory_agent.contracts.FactoryReader。"""

from collections.abc import Sequence

from factory_agent.contracts import Alarm, Point


class OpcUaFactoryReader:
    """只使用权限受限的只读账号；不得暴露写入、故障注入或标准答案。

    tag 为 OPC UA NodeId 字符串，例如 "ns=2;s=TANK01.LEVEL"。
    可用 asyncua.sync.Client，避免把 async 传播到上层；它会启动非守护线程，
    连接必须关闭（with 语句），否则进程无法退出。
    """

    def __init__(self, url: str, timeout_s: float = 4.0) -> None:
        self._url = url
        self._timeout_s = timeout_s

    def read_current(self, tag: str) -> Point:
        """时间戳与质量取自服务端 DataValue，不用本地时间代替。"""
        raise NotImplementedError("TODO T0.2: 读取点位当前值")

    def read_history(self, tag: str, minutes: int) -> Sequence[Point]:
        raise NotImplementedError("TODO T0.2: 读取点位历史")

    def read_alarms(self, minutes: int) -> Sequence[Alarm]:
        raise NotImplementedError("TODO T0.2: 读取报警")
