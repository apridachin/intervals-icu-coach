from __future__ import annotations

from collections.abc import Callable
from typing import get_type_hints

from openai.types.responses import FunctionToolParam
from pydantic import BaseModel


class ToolError(Exception):
    """An error message from this exception will be provided to LLM.

    Other types of exceptions will have their error messages replaced with a generic
    error message for safety reasons.
    """


class ToolLabels(BaseModel):
    """Labels shown to users in chat"""

    start: str
    complete: str
    error: str


class Tool(BaseModel):
    """A tool that can be used in chat."""

    name: str
    labels: ToolLabels
    description: str
    args_model: type[BaseModel] | None
    openai_definition: FunctionToolParam

    func: Callable

    def __call__(self, args: BaseModel | None):
        if args:
            return self.func(args=args)
        return self.func()


def tool(
    *,
    labels: ToolLabels,  # label will be shown to users
    description: str,
):
    """Annotate a tool handler with optional metadata."""

    def decorator(func):
        sig = get_type_hints(func)
        args_model = None
        for param_name, param_type in sig.items():
            if param_name == "return":
                continue
            if param_name == "args":
                assert issubclass(param_type, BaseModel)
                args_model = param_type
                continue
            raise ValueError(
                f"Function {func.__name__} should have 2 parameters: args and dependencies"
            )
        return Tool(
            labels=labels,
            description=description,
            func=func,
            args_model=args_model,
            name=func.__name__,
            openai_definition=FunctionToolParam(
                type="function",
                name=func.__name__,
                description=description,
                parameters=args_model.model_json_schema() if args_model else {},
                strict=False,
            ),
        )

    return decorator
