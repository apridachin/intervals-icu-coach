from __future__ import annotations

import inspect
import logging
from typing import Any

from openai.types.responses import FunctionToolParam
from pydantic import BaseModel, Field, ValidationError

from app.agent.tool_utils import Tool, ToolError, ToolLabels, tool
from app.integrations.intervals import (
    get_activities as fetch_activities,
    get_activity_hr_curve as fetch_activity_hr_curve,
    get_activity_hr_histogram as fetch_activity_hr_histogram,
    get_activity_intervals as fetch_activity_intervals,
    get_activity_power_curve as fetch_activity_power_curve,
    get_activity_power_histogram as fetch_activity_power_histogram,
    get_activity_route as fetch_activity_route,
    get_activity_weather as fetch_activity_weather,
    get_athlete_summary as fetch_athlete_summary,
    get_events as fetch_events,
    get_hr_curves as fetch_hr_curves,
    get_hr_load_model as fetch_hr_load_model,
    get_power_curves as fetch_power_curves,
    get_power_hr_curve as fetch_power_hr_curve,
    get_weather_forecast as fetch_weather_forecast,
    get_weekly_summary as fetch_weekly_summary,
    get_wellness as fetch_wellness,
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


@tool(
    labels=ToolLabels(
        start="Fetching athlete summary...",
        complete="Athlete summary ready",
        error="Unable to fetch athlete summary",
    ),
    description="Get the summary of the athlete's activities, wellness and other stats",
)
async def get_athlete_summary(args: DateRangeParams) -> dict[str, Any]:
    return await fetch_athlete_summary(args.oldest, args.newest)


@tool(
    labels=ToolLabels(
        start="Fetching wellness data...",
        complete="Wellness data ready",
        error="Unable to fetch wellness data",
    ),
    description="Get wellness data in a date range",
)
async def get_wellness(args: DateRangeParams) -> dict[str, Any]:
    return await fetch_wellness(args.oldest, args.newest)


@tool(
    labels=ToolLabels(
        start="Retrieving activities...",
        complete="Activities retrieved",
        error="Unable to retrieve activities",
    ),
    description="Get activities in a date range",
)
async def get_activities(args: DateRangeParams) -> dict[str, Any]:
    return await fetch_activities(args.oldest, args.newest)


@tool(
    labels=ToolLabels(
        start="Building weekly summary...",
        complete="Weekly summary ready",
        error="Unable to build weekly summary",
    ),
    description="Get combined weekly summary including wellness, totals and activities",
)
async def get_weekly_summary(args: DateRangeParams) -> dict[str, Any]:
    return await fetch_weekly_summary(args.oldest, args.newest)


@tool(
    labels=ToolLabels(
        start="Loading power curves...",
        complete="Power curves ready",
        error="Unable to load power curves",
    ),
    description="Get power curves for a period and sport type",
)
async def get_power_curves(args: CurvesParams) -> dict[str, Any]:
    return await fetch_power_curves(args.curves, args.type)


@tool(
    labels=ToolLabels(
        start="Loading heart rate curves...",
        complete="Heart rate curves ready",
        error="Unable to load heart rate curves",
    ),
    description="Get heart rate curves for a period and sport type",
)
async def get_hr_curves(args: CurvesParams) -> dict[str, Any]:
    return await fetch_hr_curves(args.curves, args.type)


@tool(
    labels=ToolLabels(
        start="Preparing power-HR curve...",
        complete="Power-HR curve ready",
        error="Unable to fetch power-HR curve",
    ),
    description="Get power-heart rate curve for a date range",
)
async def get_power_hr_curve(args: DateRangeParams) -> dict[str, Any]:
    return await fetch_power_hr_curve(args.oldest, args.newest)


@tool(
    labels=ToolLabels(
        start="Fetching activity intervals...",
        complete="Activity intervals ready",
        error="Unable to fetch activity intervals",
    ),
    description="Get intervals for an activity",
)
async def get_activity_intervals(args: ActivityParams) -> dict[str, Any]:
    return await fetch_activity_intervals(args.activity_id)


@tool(
    labels=ToolLabels(
        start="Fetching activity weather...",
        complete="Activity weather ready",
        error="Unable to fetch activity weather",
    ),
    description="Get weather for an activity",
)
async def get_activity_weather(args: ActivityParams) -> dict[str, Any]:
    return await fetch_activity_weather(args.activity_id)


@tool(
    labels=ToolLabels(
        start="Fetching activity route...",
        complete="Activity route ready",
        error="Unable to fetch activity route",
    ),
    description="Get route for an activity",
)
async def get_activity_route(args: ActivityParams) -> dict[str, Any]:
    return await fetch_activity_route(args.activity_id)


@tool(
    labels=ToolLabels(
        start="Fetching activity power curve...",
        complete="Activity power curve ready",
        error="Unable to fetch activity power curve",
    ),
    description="Get power curve for an activity",
)
async def get_activity_power_curve(args: ActivityParams) -> dict[str, Any]:
    return await fetch_activity_power_curve(args.activity_id)


@tool(
    labels=ToolLabels(
        start="Fetching activity heart rate curve...",
        complete="Activity HR curve ready",
        error="Unable to fetch activity HR curve",
    ),
    description="Get heart rate curve for an activity",
)
async def get_activity_hr_curve(args: ActivityParams) -> dict[str, Any]:
    return await fetch_activity_hr_curve(args.activity_id)


@tool(
    labels=ToolLabels(
        start="Building activity power histogram...",
        complete="Activity power histogram ready",
        error="Unable to build activity power histogram",
    ),
    description="Get power histogram for an activity",
)
async def get_activity_power_histogram(args: ActivityParams) -> dict[str, Any]:
    return await fetch_activity_power_histogram(args.activity_id)


@tool(
    labels=ToolLabels(
        start="Building activity heart rate histogram...",
        complete="Activity HR histogram ready",
        error="Unable to build activity HR histogram",
    ),
    description="Get heart rate histogram for an activity",
)
async def get_activity_hr_histogram(args: ActivityParams) -> dict[str, Any]:
    return await fetch_activity_hr_histogram(args.activity_id)


@tool(
    labels=ToolLabels(
        start="Fetching weather forecast...",
        complete="Weather forecast ready",
        error="Unable to fetch weather forecast",
    ),
    description="Get weather forecast",
)
async def get_weather_forecast(args: NoParams) -> dict[str, Any]:
    return await fetch_weather_forecast()


@tool(
    labels=ToolLabels(
        start="Retrieving HR load model...",
        complete="HR load model ready",
        error="Unable to retrieve HR load model",
    ),
    description="Get HR load model configuration",
)
async def get_hr_load_model(args: NoParams) -> dict[str, Any]:
    return await fetch_hr_load_model()


@tool(
    labels=ToolLabels(
        start="Fetching events...",
        complete="Events ready",
        error="Unable to fetch events",
    ),
    description="Get events (races/workouts) in date range",
)
async def get_events(args: DateRangeParams) -> dict[str, Any]:
    return await fetch_events(args.oldest, args.newest)


_TOOLS: tuple[Tool, ...] = (
    get_athlete_summary,
    get_wellness,
    get_activities,
    get_weekly_summary,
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
    get_hr_load_model,
    get_events,
)

def get_tool_definitions() -> list[FunctionToolParam]:
    return [tool.openai_definition for tool in _TOOLS]


def get_tool(name: str) -> Tool | None:
    return next((tool for tool in _TOOLS if tool.name == name), None)


async def handle_tool_call(
    *,
    conversation_id: str,
    tool_call: dict,
) -> dict:
    try:
        tool = get_tool(tool_call["name"])
        if not tool:
            raise ValueError(f"Tool handler not found: {tool_call['name']}")

        args_data = dict(tool_call.get("arguments", {}))
        parsed_args = None
        if tool.args_model:
            try:
                parsed_args = tool.args_model(**args_data)
            except ValidationError as exc:
                raise ToolError("Invalid tool arguments") from exc

        if parsed_args is not None:
            result = tool.func(args=parsed_args)
        else:
            result = tool.func()
        if inspect.isawaitable(result):
            result = await result

        return result

    except ToolError as exc:
        logger.warning(
            "Tool error",
            extra={
                "conversation_id": conversation_id,
                "tool_name": tool_call.get("name"),
                "call_id": tool_call.get("call_id"),
            },
        )
        return {"error": str(exc)}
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