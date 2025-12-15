from typing import Any
from urllib.parse import urlencode

import asyncio
import aiohttp

from app.config import load_config

config = load_config()


async def _request(session: aiohttp.ClientSession, url: str) -> Any:
    auth = aiohttp.BasicAuth("API_KEY", config["intervals_api_key"])

    async with session.get(url, auth=auth) as response:
        response.raise_for_status()
        return await response.json()


async def get_athlete_summary(oldest: str, newest: str) -> list[dict[str, Any]]:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{config['intervals_athlete_id']}/athlete-summary.json"
    params = {"start": oldest, "end": newest}

    url = f"{base_url}/{endpoint}?" + urlencode(params)

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_wellness(oldest: str, newest: str, cols: str | None = None) -> dict[str, Any]:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{config['intervals_athlete_id']}/wellness"
    params = {"oldest": oldest, "newest": newest}

    if cols:
        params["cols"] = cols

    url = f"{base_url}/{endpoint}?" + urlencode(params)

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_power_curves(curves: str, sport_type: str = "Ride") -> dict[str, Any]:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{config['intervals_athlete_id']}/power-curves"
    params = {"curves": curves, "type": sport_type}

    url = f"{base_url}/{endpoint}?" + urlencode(params)

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_hr_curves(curves: str, sport_type: str = "Ride") -> dict[str, Any]:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{config['intervals_athlete_id']}/hr-curves"
    params = {"curves": curves, "type": sport_type}

    url = f"{base_url}/{endpoint}?" + urlencode(params)

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_power_hr_curve(oldest: str, newest: str) -> dict[str, Any]:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{config['intervals_athlete_id']}/power-hr-curve"
    params = {"start": oldest, "end": newest}

    url = f"{base_url}/{endpoint}?" + urlencode(params)

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_activities(oldest: str, newest: str) -> dict[str, Any]:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{config['intervals_athlete_id']}/activities"
    params = {"oldest": oldest, "newest": newest}

    url = f"{base_url}/{endpoint}?" + urlencode(params)

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_activity_intervals(activity_id: str) -> dict[str, Any]:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"activity/{activity_id}/intervals"

    url = f"{base_url}/{endpoint}"

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_activity_weather(activity_id: str) -> dict[str, Any]:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"activity/{activity_id}/weather"

    url = f"{base_url}/{endpoint}"

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_activity_route(activity_id: str) -> dict[str, Any]:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"activity/{activity_id}/route"

    url = f"{base_url}/{endpoint}"

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_activity_power_curve(activity_id: str) -> dict[str, Any]:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"activity/{activity_id}/power-curve"

    url = f"{base_url}/{endpoint}"

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_activity_hr_curve(activity_id: str) -> dict[str, Any]     :
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"activity/{activity_id}/hr-curve"

    url = f"{base_url}/{endpoint}"

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_activity_power_histogram(activity_id: str) -> dict[str, Any]:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"activity/{activity_id}/power-histogram"

    url = f"{base_url}/{endpoint}"

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_activity_hr_histogram(activity_id: str) -> dict[str, Any]:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"activity/{activity_id}/hr-histogram"

    url = f"{base_url}/{endpoint}"

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)



async def get_weather_forecast() -> dict[str, Any]:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{config['intervals_athlete_id']}/weather-forecast"

    url = f"{base_url}/{endpoint}"

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_events(oldest: str, newest: str) -> dict[str, Any]:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{config['intervals_athlete_id']}/events"
    params = {"oldest": oldest, "newest": newest}

    url = f"{base_url}/{endpoint}?" + urlencode(params)

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_hr_load_model() -> dict[str, Any]:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{config['intervals_athlete_id']}/hr-load-model"

    url = f"{base_url}/{endpoint}"

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_weekly_summary(oldest: str, newest: str) -> dict[str, Any]:
    """Fetch combined fitness, totals, and activities data for a week"""
    fitness_cols = "ctl,atl,eftp,rampRate,load7d,load28d"

    results = await asyncio.gather(
        get_wellness(oldest, newest, fitness_cols),
        get_athlete_summary(oldest, newest),
        get_activities(oldest, newest)
    )

    fitness_data, summary_data, activities_data = results

    return {
        "period": {"start": oldest, "end": newest},
        "fitness": fitness_data,
        "summary": summary_data,
        "activities": activities_data
    }