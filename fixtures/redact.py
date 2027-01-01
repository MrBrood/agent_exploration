"""脱敏：用于发往模型的内容与落盘日志。"""

from collections.abc import Sequence


def redact(text: str, terms: Sequence[str] = ()) -> str:
    """替换密钥、令牌、口令以及 terms 中的敏感词（如客户名）。

    至少覆盖：sk- 开头的 API key、Authorization: Bearer、password=/api_key= 形式的赋值。
    不得改动点位名、数值和报警代码，否则会影响诊断。
    """
    raise NotImplementedError("TODO T0.5: 脱敏")
