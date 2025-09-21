from typing import Any, Optional
from urllib.parse import urlencode

import aiohttp

from config import load_config

config = load_config()


async def _request(session: aiohttp.ClientSession, url: str) -> Any:
    auth = aiohttp.BasicAuth("API_KEY", config["intervals_api_key"])

    async with session.get(url, auth=auth) as response:
        response.raise_for_status()
        return await response.json()


async def get_athlete_summary(oldest: str, newest: str) -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{config['intervals_athlete_id']}/athlete-summary"
    params = {"start": oldest, "end": newest}

    url = f"{base_url}/{endpoint}?" + urlencode(params)

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_wellness(oldest: str, newest: str, cols: Optional[str] = None) -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{config['intervals_athlete_id']}/wellness"
    params = {"oldest": oldest, "newest": newest}

    if cols:
        params["cols"] = cols

    url = f"{base_url}/{endpoint}?" + urlencode(params)

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_power_curves(curves: str, sport_type: str = "Ride") -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{config['intervals_athlete_id']}/power-curves"
    params = {"curves": curves, "type": sport_type}

    url = f"{base_url}/{endpoint}?" + urlencode(params)

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_hr_curves(curves: str, sport_type: str = "Ride") -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{config['intervals_athlete_id']}/hr-curves"
    params = {"curves": curves, "type": sport_type}

    url = f"{base_url}/{endpoint}?" + urlencode(params)

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_power_hr_curve(oldest: str, newest: str) -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{config['intervals_athlete_id']}/power-hr-curve"
    params = {"start": oldest, "end": newest}

    url = f"{base_url}/{endpoint}?" + urlencode(params)

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_activities(oldest: str, newest: str) -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{config['intervals_athlete_id']}/activities"
    params = {"oldest": oldest, "newest": newest}

    url = f"{base_url}/{endpoint}?" + urlencode(params)

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_activity_intervals(activity_id: str) -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"activity/{activity_id}/intervals"

    url = f"{base_url}/{endpoint}"

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_activity_weather(activity_id: str) -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"activity/{activity_id}/weather"

    url = f"{base_url}/{endpoint}"

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_activity_route(activity_id: str) -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"activity/{activity_id}/route"

    url = f"{base_url}/{endpoint}"

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_weather_forecast() -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{config['intervals_athlete_id']}/weather-forecast"

    url = f"{base_url}/{endpoint}"

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)


async def get_events(oldest: str, newest: str) -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{config['intervals_athlete_id']}/events"
    params = {"oldest": oldest, "newest": newest}

    url = f"{base_url}/{endpoint}?" + urlencode(params)

    async with aiohttp.ClientSession() as session:
        return await _request(session, url)