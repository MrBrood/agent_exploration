# 代码阅读指引

- 适用范围：L0 + L1。任务编号见[实施计划](./agent-implementation-plan.md)第 4 节
- 目标：读完能画出一次请求的数据流，并知道每个 TODO 该从哪里下手
- 读法：**先看数据类型，再看测试，最后看实现**。函数说明写「约定」，测试写「例子」，两者合起来就是需求

## 1. 先建立全局印象

这是一个工厂故障诊断 Agent：模型决定查什么，代码决定能不能查、查完怎么交回、什么时候停。

```text
POST /diagnose
   │
   ▼
api/app.py ──── 组装：模型 + 工具 + 规则 + trace
   │
   ▼
loop/runner.py  ◄───────────────────────────────┐
   │                                            │
   ├─ 1. loop/budget.py     超限？→ 带已有结果停止   │
   ├─ 2. model/*_client.py  调用模型               │
   ├─ 3. loop/stop.py       完成 / 继续 / 受阻 / 出错 │
   ├─ 4. tools/guard.py     校验、授权、执行工具      │
   ├─ 5. 脱敏 → loop/truncate.py 裁剪 ─────────────┘
   │
   └─ 每轮写一条 memory/trace.py 记录
```

图中是实现后的流程。未实现的函数会抛出 `NotImplementedError("TODO ...")`，`/diagnose` 遇到时返回 501。

依赖方向有三条硬规则，读代码时可以随时对照：

1. `loop/` 只认识 `model/base.py`，不认识任何厂商 SDK。
2. `src/factory_agent/` 中只有 `api/app.py` 导入 `fixtures/`，其余代码只依赖 `contracts.py` 中的接口。
3. 场景和标准答案在 `tests/` 中，`src/` 不得导入。

后两条由 `tests/security/test_data_boundary.py` 自动检查。

## 2. 阅读路线

每一站先读文件，再回答问题。答不上来就回到「对照」列的测试里找例子。

### 第 1 站：共同语言

| 读什么 | 关注点 |
|---|---|
| [model/base.py](../src/factory_agent/model/base.py) | `Message`、`ToolCall`、`ToolResult`、`ModelResponse`、`StopReason` |
| [contracts.py](../src/factory_agent/contracts.py) | `Point` 带有 `Quality`；`FactoryReader` 只有读取方法 |

- `ToolResult.call_id` 为什么必须存在？一轮有两个工具调用时会怎样？
- `StopReason` 为什么要有 `OTHER`？
- 点位数据为什么不能只返回一个数值？

### 第 2 站：一次最小循环

| 读什么 | 关注点 |
|---|---|
| [tests/fakes.py](../tests/fakes.py) | `ScriptedModel` 按剧本返回响应，并在 `seen` 中记下每次收到的消息 |
| [tests/unit/test_runner.py](../tests/unit/test_runner.py) | 先只看 `test_answers_without_tools` 和 `test_feeds_tool_result_back_then_finishes` |

- 第二个测试中模型被调用了几次？第二次比第一次多收到了什么？
- 不联网、不花钱，为什么也能测试 Agent 循环？

### 第 3 站：循环与停止

| 读什么 | 对照 |
|---|---|
| [loop/stop.py](../src/factory_agent/loop/stop.py) | `tests/unit/test_stop_and_budget.py` |
| [loop/budget.py](../src/factory_agent/loop/budget.py) | 同上 |
| [loop/runner.py](../src/factory_agent/loop/runner.py) | `tests/unit/test_runner.py` 其余用例 |

- `max_tokens` 为什么算出错，而不是完成？
- `BudgetTracker` 为什么接收 `clock`，而不是直接调用 `time.monotonic()`？
- `RunResult` 为什么要带 `tool_results`？哪些结束方式会用到它？
- 模型反复发起同一个调用时，由谁、按什么条件拦下？

### 第 4 站：工具与权限

| 读什么 | 对照 |
|---|---|
| [tools/registry.py](../src/factory_agent/tools/registry.py) | `tests/security/test_guard.py` |
| [tools/guard.py](../src/factory_agent/tools/guard.py) | 同上 |
| [tools/read_tools.py](../src/factory_agent/tools/read_tools.py) | `tests/unit/test_read_tools.py` |
| [loop/truncate.py](../src/factory_agent/loop/truncate.py) | `tests/unit/test_truncate.py` |

- L3 工具在哪两处被拒绝？为什么要拦两次？
- `Approval` 为什么绑定具体参数，而不只绑定工具名？
- 工具执行失败时，为什么返回 `is_error=True`，而不是抛异常？
- 坏质量的点为什么要计数，却不参与极值和趋势计算？

### 第 5 站：接到外部世界

| 读什么 | 对照 |
|---|---|
| [model/anthropic_client.py](../src/factory_agent/model/anthropic_client.py)、[model/openai_client.py](../src/factory_agent/model/openai_client.py) | `tests/unit/test_model_adapters.py` |
| [fixtures/opcua_reader.py](../fixtures/opcua_reader.py) | `tests/unit/test_opcua_reader.py` |
| [fixtures/docs.py](../fixtures/docs.py) | `tests/unit/test_read_tools.py` 中的 `test_local_doc_search` |
| [fixtures/redact.py](../fixtures/redact.py) | `tests/security/test_data_boundary.py` |
| [memory/trace.py](../src/factory_agent/memory/trace.py) | `tests/unit/test_trace.py` |
| [config.py](../src/factory_agent/config.py)、[api/app.py](../src/factory_agent/api/app.py) | `tests/unit/test_config_and_api.py` |

- 两家厂商在「工具参数」和「工具结果」的格式上各有什么不同？差异被挡在哪一层？
- `build_runner()` 中哪些对象可以替换，而不用改 `runner.py`？
- 脱敏发生在哪两条路径上？

### 第 6 站：怎么知道它有没有用

| 读什么 | 关注点 |
|---|---|
| [tests/scenarios/_template.toml](../tests/scenarios/_template.toml) | 观测数据与 `[truth]` 分开 |
| [tests/eval/dataset.py](../tests/eval/dataset.py)、[methods.py](../tests/eval/methods.py)、[report.py](../tests/eval/report.py) | 三种做法的输入输出相同，才能公平比较 |
| [tests/eval/run.py](../tests/eval/run.py) | 串起加载、诊断、报告 |

- `run.py` 传给诊断方法的是什么？为什么不传整个 `Scenario`？
- 拒答和误报为什么要分开统计？

## 3. 从阅读到动手

| 顺序 | 任务 | 文件 | 验收命令 |
|---|---|---|---|
| 1 | T0.3 | `tools/registry.py`、`tools/guard.py` | `uv run pytest tests/security/test_guard.py` |
| 2 | T1.2 | `loop/stop.py` | `uv run pytest tests/unit/test_stop_and_budget.py -k stop_reason` |
| 3 | T1.3 | `loop/budget.py` | `uv run pytest tests/unit/test_stop_and_budget.py` |
| 4 | T1.5 | `loop/truncate.py` | `uv run pytest tests/unit/test_truncate.py` |
| 5 | T1.1 | `loop/runner.py` | `uv run pytest tests/unit/test_runner.py` |
| 6 | T0.4 | `model/*_client.py` | `uv run pytest tests/unit/test_model_adapters.py` |
| 7 | T0.2 | `fixtures/opcua_reader.py` | `uv run pytest tests/unit/test_opcua_reader.py` |
| 8 | T1.4 | `tools/read_tools.py`、`fixtures/docs.py` | `uv run pytest tests/unit/test_read_tools.py` |
| 9 | T0.5 | `fixtures/redact.py` | `uv run pytest tests/security/test_data_boundary.py` |
| 10 | T1.8 | `memory/trace.py` | `uv run pytest tests/unit/test_trace.py` |
| 11 | T1.6 | `rules/agent_rules.md` | `uv run pytest tests/unit/test_config_and_api.py` |
| 12 | T1.7 | `tests/eval/`、`tests/scenarios/dev/` | `uv run pytest tests/unit/test_eval.py`，再运行 `./scripts/eval.sh --set dev` |

想先热身可以从 T1.2 开始，它不依赖其他任务。T1.1 的测试依赖前四项，前面没完成时会一直显示 xfail。

测试结果的含义：

| 结果 | 含义 |
|---|---|
| xfailed | 执行到了某个尚未实现的 TODO，加 `-rx` 可看到是哪一个 |
| failed | 已有实现，但不符合约定 |
| passed | 符合该用例的约定 |

以下内容没有自动化用例，需要自己验证：报警读取（T0.2，格式取决于 SimFactory）、三种诊断做法本身（T1.7）、真实模型调用（T0.4 的测试使用 SDK 替身）。

## 4. 常见疑问

**`Protocol` 是什么？** 只规定「要有哪些方法」的接口，实现类不需要继承它。`FakeFactory` 与 `OpcUaFactoryReader` 因此可以互换。

**为什么大量使用 `@dataclass(frozen=True)`？** 字段创建后不能重新赋值，数据在各层之间传递时不会被悄悄改掉。

**规则文件和 `guard.py` 有什么区别？** 规则是写给模型的要求，模型可能不遵守；`guard.py` 是代码，每次都会执行。必须保证的约束只能放在后者。

**`fixtures/` 是测试数据吗？** 不只是。它是虚拟工厂的接入层，服务运行时也会用到。

## 5. 读完自测

不看代码，完成以下三项：

1. 画出「模型请求 `read_point` → 得到结论」的数据流，标出每一步传递的类型。
2. 说明以下情况各自返回什么 `RunStatus`：正常结束、拒答、输出被截断、步数用完、重复调用、模型断网。
3. 模型被文档中的恶意文字诱导，要求修改设定值。指出它会在哪里被拦下，以及为什么不依赖提示词。
