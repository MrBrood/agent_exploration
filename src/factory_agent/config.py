"""配置与规则加载。预算默认值见 loop/budget.py 的 Budget。"""

import os
import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RULES_PATH = PROJECT_ROOT / "rules" / "agent_rules.md"
PROVIDERS = ("anthropic", "openai")

_RULE_LINE = re.compile(r"^- (R\d+): (.+)$", re.MULTILINE)


@dataclass(frozen=True)
class Settings:
    provider: str
    model: str
    opcua_url: str
    docs_dir: Path
    trace_dir: Path


def load_settings(env: Mapping[str, str] = os.environ) -> Settings:
    provider = env.get("FACTORY_AGENT_PROVIDER", "anthropic")
    if provider not in PROVIDERS:
        raise ValueError(f"FACTORY_AGENT_PROVIDER 必须是 {PROVIDERS} 之一，当前为 {provider!r}")
    model = env.get("FACTORY_AGENT_MODEL", "")
    if not model:
        raise ValueError("未设置 FACTORY_AGENT_MODEL")
    return Settings(
        provider=provider,
        model=model,
        opcua_url=env.get("FACTORY_AGENT_OPCUA_URL", "opc.tcp://127.0.0.1:4840"),
        docs_dir=Path(env.get("FACTORY_AGENT_DOCS_DIR", "docs/manuals")),
        trace_dir=Path(env.get("FACTORY_AGENT_TRACE_DIR", "traces")),
    )


def load_rules(path: Path = RULES_PATH) -> dict[str, str]:
    """返回 {规则编号: 内容}，编号用于逐条统计遵守率。"""
    rules: dict[str, str] = {}
    for rule_id, text in _RULE_LINE.findall(path.read_text(encoding="utf-8")):
        if rule_id in rules:
            raise ValueError(f"规则编号重复：{rule_id}")
        rules[rule_id] = text.strip()
    return rules


def build_system_prompt(rules: Mapping[str, str]) -> str:
    lines = ["你是工厂设备诊断助手，只能通过提供的工具获取信息。"]
    if rules:
        lines.append("必须遵守以下规则：")
        lines.extend(f"- {rule_id}: {text}" for rule_id, text in rules.items())
    return "\n".join(lines)
