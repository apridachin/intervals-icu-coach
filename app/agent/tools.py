from collections.abc import Callable
import logging
from typing import Any

import openai
from openai.types.chat.chat_completion_tool_param import ChatCompletionToolParam
from pydantic import BaseModel, Field

from app.integrations.intervals import (
    get_athlete_summary,
    get_wellness,
    get_weekly_summary,
    get_activities,
    get_power_curves,
    get_hr_curves,
    get_power_hr_curve,
    get_activity_intervals,
    get_activity_weather,
    get_activity_route,
    get_activity_power_curve,
    get_activity_hr_curve,
    get_activity_power_histogram,
    get_activity_hr_histogram,
    get_weather_forecast,
    get_events,
    get_hr_load_model,
)

logger = logging.getLogger(__name__)


class DateRangeParams(BaseModel):
    oldest: str = Field(description="ISO date (YYYY-MM-DD)")
    newest: str = Field(description="ISO date (YYYY-MM-DD)")

class CurvesParams(BaseModel):
    curves: str = Field(description="Curves period (7d|28d|84d|1y|all)")
    type: str = Field(default="Ride", description="Sport type, default 'Ride'")

class ActivityParams(BaseModel):
    activity_id: str = Field(description="Intervals.icu activity ID")

class NoParams(BaseModel):
    pass


def get_available_tools() -> list[ChatCompletionToolParam]:
    """Tools for streaming API using pydantic_function_tool."""
    return [
        openai.pydantic_function_tool(
            DateRangeParams,
            name="get_athlete_summary",
            description="Get the summary of the athlete's activities, wellness and other stats",
        ),
        openai.pydantic_function_tool(
            DateRangeParams,
            name="get_wellness",
            description="Get wellness data in a date range",
        ),
        openai.pydantic_function_tool(
            DateRangeParams,
            name="get_activities",
            description="Get activities in a date range",
        ),
        openai.pydantic_function_tool(
            DateRangeParams,
            name="get_weekly_summary",
            description="Get combined weekly summary including wellness, totals and activities",
        ),
        openai.pydantic_function_tool(
            CurvesParams,
            name="get_power_curves",
            description="Get power curves for a period and sport type",
        ),
        openai.pydantic_function_tool(
            CurvesParams,
            name="get_hr_curves",
            description="Get heart rate curves for a period and sport type",
        ),
        openai.pydantic_function_tool(
            DateRangeParams,
            name="get_power_hr_curve",
            description="Get power-heart rate curve for a date range",
        ),
        openai.pydantic_function_tool(
            ActivityParams,
            name="get_activity_intervals",
            description="Get intervals for an activity",
        ),
        openai.pydantic_function_tool(
            ActivityParams,
            name="get_activity_weather",
            description="Get weather for an activity",
        ),
        openai.pydantic_function_tool(
            ActivityParams,
            name="get_activity_route",
            description="Get route for an activity",
        ),
        openai.pydantic_function_tool(
            ActivityParams,
            name="get_activity_power_curve",
            description="Get power curve for an activity",
        ),
        openai.pydantic_function_tool(
            ActivityParams,
            name="get_activity_hr_curve",
            description="Get heart rate curve for an activity",
        ),
        openai.pydantic_function_tool(
            ActivityParams,
            name="get_activity_power_histogram",
            description="Get power histogram for an activity",
        ),
        openai.pydantic_function_tool(
            ActivityParams,
            name="get_activity_hr_histogram",
            description="Get heart rate histogram for an activity",
        ),
        openai.pydantic_function_tool(
            NoParams,
            name="get_weather_forecast",
            description="Get weather forecast",
        ),
        openai.pydantic_function_tool(
            NoParams,
            name="get_hr_load_model",
            description="Get HR load model configuration",
        ),
        openai.pydantic_function_tool(
            DateRangeParams,
            name="get_events",
            description="Get events (races/workouts) in date range",
        ),
    ]


async def handle_get_athlete_summary(
    oldest: str,
    newest: str,
) -> dict[str, Any]:
    return await get_athlete_summary(oldest, newest)


async def handle_get_wellness(
    oldest: str,
    newest: str,
) -> dict[str, Any]:
    return await get_wellness(oldest, newest)


async def handle_get_activities(
    oldest: str,
    newest: str,
) -> dict[str, Any]:
    return await get_activities(oldest, newest)


async def handle_get_weekly_summary(
    oldest: str,
    newest: str,
) -> dict[str, Any]:
    return await get_weekly_summary(oldest, newest)


TOOL_HANDLERS: dict[str, Callable] = {
    "get_athlete_summary": handle_get_athlete_summary,
    "get_wellness": handle_get_wellness,
    "get_activities": handle_get_activities,
    "get_weekly_summary": handle_get_weekly_summary,
    "get_power_curves": lambda curves, type="Ride": get_power_curves(curves, type),
    "get_hr_curves": lambda curves, type="Ride": get_hr_curves(curves, type),
    "get_power_hr_curve": lambda oldest, newest: get_power_hr_curve(oldest, newest),
    "get_activity_intervals": lambda activity_id: get_activity_intervals(activity_id),
    "get_activity_weather": lambda activity_id: get_activity_weather(activity_id),
    "get_activity_route": lambda activity_id: get_activity_route(activity_id),
    "get_activity_power_curve": lambda activity_id: get_activity_power_curve(activity_id),
    "get_activity_hr_curve": lambda activity_id: get_activity_hr_curve(activity_id),
    "get_activity_power_histogram": lambda activity_id: get_activity_power_histogram(activity_id),
    "get_activity_hr_histogram": lambda activity_id: get_activity_hr_histogram(activity_id),
    "get_weather_forecast": lambda: get_weather_forecast(),
    "get_hr_load_model": lambda: get_hr_load_model(),
    "get_events": lambda oldest, newest: get_events(oldest, newest),
}


async def handle_tool_call(
    *,
    conversation_id: str,
    tool_call: dict,
) -> dict:
    try:
        handler = TOOL_HANDLERS.get(tool_call["name"])
        if not handler:
            raise ValueError(f"Tool handler not found: {tool_call['name']}")

        args = dict(tool_call.get("arguments", {}))
        result = await handler(**args)

        return result

    except Exception:
        logger.exception(
            "Tool execution failed",
            extra={
                "conversation_id": conversation_id,
                "tool_name": tool_call.get("name"),
                "call_id": tool_call.get("call_id"),
            },
        )
        return {"error": "Tool execution failed"}