from enum import Enum
from uuid import UUID

from openai import AsyncOpenAI, NOT_GIVEN
from openai.types.chat.chat_completion_tool_param import ChatCompletionToolParam
from openai.types.responses import (
    ResponseInputParam,
)
from pydantic import BaseModel

from app.config import load_config


config = load_config()


class SupportedModels(Enum):
    GPT_4_1 = "gpt-4.1"
    GPT_4_1_MINI = "gpt-4.1-mini"


class ModelLimits(BaseModel):
    context: int
    max_output: int
    encoding: str


MODEL_CONTEXT_LIMITS = {
    SupportedModels.GPT_4_1: ModelLimits(
        context=1047576, max_output=32768, encoding="o200k_base"
    ),
    SupportedModels.GPT_4_1_MINI: ModelLimits(
        context=1047576, max_output=32768, encoding="o200k_base"
    ),
}


def create_stream(
    *,
    user_id: int,
    chat_id: UUID,
    messages: ResponseInputParam,
    model: SupportedModels,
    max_output_tokens: int,
    temperature: float = 0.2,
    tools: list[ChatCompletionToolParam] | None = None,
):
    """Create a streaming response from OpenAI's API."""

    client = AsyncOpenAI(
        api_key=config["openai_api_key"],
        timeout=config["openai_api_timeout"],
    )

    return client.responses.stream(
        input=messages,
        model=model.value,
        temperature=temperature,
        max_output_tokens=max_output_tokens if max_output_tokens else NOT_GIVEN,
        tools=tools if tools else NOT_GIVEN,
        truncation="auto",
        reasoning=NOT_GIVEN,  # TODO: Add later to improve quality
        prompt_cache_key=f"{user_id}:{chat_id}",
        safety_identifier=f"{user_id}",
    )
