"""FastAPI 入口，也是唯一把 fixtures/ 接入 factory_agent 的地方。"""

from collections.abc import Callable
from functools import partial

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from factory_agent.config import Settings, build_system_prompt, load_rules, load_settings
from factory_agent.loop.budget import Budget
from factory_agent.loop.runner import AgentRunner, RunRequest, RunStatus
from factory_agent.memory.trace import TraceRecorder
from factory_agent.model.base import ModelClient
from factory_agent.tools.read_tools import build_read_tools
from factory_agent.tools.registry import ToolRegistry
from fixtures.docs import LocalDocSearcher
from fixtures.opcua_reader import OpcUaFactoryReader
from fixtures.redact import redact

DEFAULT_BUDGET = Budget()


class BudgetBody(BaseModel):
    """请求只能收紧预算，不能超过默认上限。"""

    max_turns: int = Field(DEFAULT_BUDGET.max_turns, ge=1, le=DEFAULT_BUDGET.max_turns)
    max_tokens: int = Field(DEFAULT_BUDGET.max_tokens, ge=1, le=DEFAULT_BUDGET.max_tokens)
    timeout_s: float = Field(DEFAULT_BUDGET.timeout_s, gt=0, le=DEFAULT_BUDGET.timeout_s)


class DiagnoseBody(BaseModel):
    task: str = Field(min_length=1, max_length=4000)
    budget: BudgetBody = Field(default_factory=BudgetBody)


class DiagnoseResponse(BaseModel):
    status: RunStatus
    answer: str
    trace_id: str
    reason: str
    turns: int


def build_model(settings: Settings) -> ModelClient:
    if settings.provider == "anthropic":
        from factory_agent.model.anthropic_client import AnthropicClient

        return AnthropicClient(settings.model)
    from factory_agent.model.openai_client import OpenAIClient

    return OpenAIClient(settings.model)


def build_runner(settings: Settings) -> AgentRunner:
    registry = ToolRegistry()
    reader = OpcUaFactoryReader(settings.opcua_url)
    for tool in build_read_tools(reader, LocalDocSearcher(settings.docs_dir)):
        registry.register(tool)
    return AgentRunner(
        model=build_model(settings),
        registry=registry,
        system_prompt=build_system_prompt(load_rules()),
        trace=TraceRecorder(settings.trace_dir, redact),
        redact=redact,
    )


def create_app(runner_factory: Callable[[], AgentRunner] | None = None) -> FastAPI:
    make_runner = runner_factory or partial(build_runner, load_settings())
    app = FastAPI(title="工厂智能自动化助手")

    @app.exception_handler(NotImplementedError)
    def not_implemented(_: Request, exc: NotImplementedError) -> JSONResponse:
        return JSONResponse(status_code=501, content={"detail": str(exc)})

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/diagnose")
    def diagnose(body: DiagnoseBody) -> DiagnoseResponse:
        result = make_runner().run(RunRequest(body.task, Budget(**body.budget.model_dump())))
        return DiagnoseResponse(
            status=result.status,
            answer=result.answer,
            trace_id=result.trace_id,
            reason=result.reason,
            turns=result.turns,
        )

    return app
