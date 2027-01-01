# AGENTS.md

工厂智能自动化助手。计划见 `docs/agent-implementation-plan.md`，当前范围：L0 + L1。

## 命令

```bash
uv sync
uv run pytest tests/unit tests/security   # 每层回归
uv run pytest -rx                         # 列出尚未实现的 TODO
./scripts/serve.sh                        # 启动 FastAPI 服务
./scripts/eval.sh --set dev               # 跑开发集，输出 reports/
./scripts/eval.sh --set test              # 仅阶段末运行
```

## 对 AI 编程助手的约束

- 代码中以 `TODO T层.序号` 标记的是「手写」任务：**不得代写实现**，只可答疑、审查、补测试。
- 不得为了让测试通过而放宽断言；契约变更须先征得同意。
- 厂商手册不得提交到仓库（本地放 `docs/manuals/`）。
- 密钥只放环境变量或密钥管理器，不进仓库、不进日志、不传给脚本子进程。

## 系统约束

- 所有写操作只针对虚拟工厂，不连接任何真实设备。
- 写操作限制由 `tools/guard.py` 实现，不依赖提示词。L3 操作（急停、联锁、PLC 程序、报警屏蔽）不提供工具。
- 助手不得访问故障注入接口、标准答案和场景配置。
- `model/` 与 `loop/` 之间只通过 `model/base.py` 通信。
- `src/factory_agent/` 中只有 `api/app.py` 可以导入 `fixtures/`。
- 每层先建最小评测再改实现；不达标不进入下一层。

## 环境变量

| 变量 | 用途 |
|---|---|
| `FACTORY_AGENT_PROVIDER` | `anthropic`（默认）或 `openai` |
| `FACTORY_AGENT_MODEL` | 模型 ID，必填，无默认值 |
| `FACTORY_AGENT_OPCUA_URL` | 虚拟工厂地址，默认 `opc.tcp://127.0.0.1:4840` |
| `FACTORY_AGENT_DOCS_DIR` | 知识库目录，默认 `docs/manuals` |
| `FACTORY_AGENT_TRACE_DIR` | trace 目录，默认 `traces` |
| `ANTHROPIC_API_KEY` / `OPENAI_API_KEY` | 由厂商 SDK 直接读取 |

## TODO 约定

未实现处统一 `raise NotImplementedError("TODO T1.1: ...")`。`tests/conftest.py` 会把它报告为 xfail；
实现后测试自动变为真实的通过或失败。
