from collections.abc import Callable
import logging
from uuid import UUID
from typing import Any

import openai
from openai.types.chat.chat_completion_tool_param import ChatCompletionToolParam

from app.agent.models import (
    ToolCall,
    ToolResponse,
    GetAthleteSummaryParams,
)
from app.agent.storage import insert_tool_call
from app.integrations.intervals import get_athlete_summary

logger = logging.getLogger(__name__)
background_tasks: set = set()


def get_available_tools() -> list[ChatCompletionToolParam]:
    """Tools for streaming API using pydantic_function_tool."""
    return [
        openai.pydantic_function_tool(
            GetAthleteSummaryParams,
            name="get_athlete_summary",
            description="Get the summary of the athlete's activities, wellness and other stats",
        ),
    ]

async def handle_get_athlete_summary(
    oldest: str,
    newest: str,
) -> dict[str, Any]:
    return await get_athlete_summary(oldest, newest)


TOOL_HANDLERS: dict[str, Callable] = {
    "get_athlete_summary": handle_get_athlete_summary,
}


async def handle_tool_call(
    chat_id: UUID,
    tool_call: ToolCall,
) -> ToolResponse:
    """Handle a single tool call: execute and save response."""
    try:
        handler = TOOL_HANDLERS.get(tool_call.name)
        if not handler:
            raise ValueError(f"Tool handler not found: {tool_call.name}")

        args = tool_call.arguments.copy()
        result = await handler(**args)
        tool_response = ToolResponse(call_id=tool_call.call_id, output=result)

        await insert_tool_call(
            chat_id=chat_id,
            tool_call=tool_call,
            tool_response=tool_response,
        )

        return tool_response

    except Exception:
        logger.exception(
            "Tool execution failed",
            extra={
                "tool_name": tool_call.name,
                "call_id": tool_call.call_id,
            },
        )
        tool_response = ToolResponse(
            call_id=tool_call.call_id,
            output={"error": "Tool execution failed"},
        )

        await insert_tool_call(
            chat_id=chat_id, tool_call=tool_call, tool_response=tool_response
        )

        return tool_response
