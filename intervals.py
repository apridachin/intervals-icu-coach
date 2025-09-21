import sys
from typing import Any, Optional
from urllib.parse import urlencode

import aiohttp


async def _request(session: aiohttp.ClientSession, url: str, api_key: str, verbose: bool = False) -> Any:
    if verbose:
        print(f"Making request to: {url}", file=sys.stderr)

    auth = aiohttp.BasicAuth("API_KEY", api_key)

    async with session.get(url, auth=auth) as response:
        response.raise_for_status()
        return await response.json()


async def get_athlete_summary(api_key: str, athlete_id: str, oldest: str, newest: str, verbose: bool = False) -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{athlete_id}/athlete-summary"
    params = {"start": oldest, "end": newest}

    url = f"{base_url}/{endpoint}?" + urlencode(params)

    async with aiohttp.ClientSession() as session:
        return await _request(session, url, api_key, verbose)


async def get_wellness(api_key: str, athlete_id: str, oldest: str, newest: str, cols: Optional[str] = None, verbose: bool = False) -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{athlete_id}/wellness"
    params = {"oldest": oldest, "newest": newest}

    if cols:
        params["cols"] = cols

    url = f"{base_url}/{endpoint}?" + urlencode(params)

    async with aiohttp.ClientSession() as session:
        return await _request(session, url, api_key, verbose)


async def get_power_curves(api_key: str, athlete_id: str, curves: str, sport_type: str = "Ride", verbose: bool = False) -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{athlete_id}/power-curves"
    params = {"curves": curves, "type": sport_type}

    url = f"{base_url}/{endpoint}?" + urlencode(params)

    async with aiohttp.ClientSession() as session:
        return await _request(session, url, api_key, verbose)


async def get_hr_curves(api_key: str, athlete_id: str, curves: str, sport_type: str = "Ride", verbose: bool = False) -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{athlete_id}/hr-curves"
    params = {"curves": curves, "type": sport_type}

    url = f"{base_url}/{endpoint}?" + urlencode(params)

    async with aiohttp.ClientSession() as session:
        return await _request(session, url, api_key, verbose)


async def get_power_hr_curve(api_key: str, athlete_id: str, oldest: str, newest: str, verbose: bool = False) -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{athlete_id}/power-hr-curve"
    params = {"start": oldest, "end": newest}

    url = f"{base_url}/{endpoint}?" + urlencode(params)

    async with aiohttp.ClientSession() as session:
        return await _request(session, url, api_key, verbose)


async def get_activities(api_key: str, athlete_id: str, oldest: str, newest: str, verbose: bool = False) -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{athlete_id}/activities"
    params = {"oldest": oldest, "newest": newest}

    url = f"{base_url}/{endpoint}?" + urlencode(params)

    async with aiohttp.ClientSession() as session:
        return await _request(session, url, api_key, verbose)


async def get_activity_intervals(api_key: str, activity_id: str, verbose: bool = False) -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"activity/{activity_id}/intervals"

    url = f"{base_url}/{endpoint}"

    async with aiohttp.ClientSession() as session:
        return await _request(session, url, api_key, verbose)


async def get_activity_weather(api_key: str, activity_id: str, verbose: bool = False) -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"activity/{activity_id}/weather"

    url = f"{base_url}/{endpoint}"

    async with aiohttp.ClientSession() as session:
        return await _request(session, url, api_key, verbose)


async def get_activity_route(api_key: str, activity_id: str, verbose: bool = False) -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"activity/{activity_id}/route"

    url = f"{base_url}/{endpoint}"

    async with aiohttp.ClientSession() as session:
        return await _request(session, url, api_key, verbose)


async def get_weather_forecast(api_key: str, athlete_id: str, verbose: bool = False) -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{athlete_id}/weather-forecast"

    url = f"{base_url}/{endpoint}"

    async with aiohttp.ClientSession() as session:
        return await _request(session, url, api_key, verbose)


async def get_events(api_key: str, athlete_id: str, oldest: str, newest: str, verbose: bool = False) -> Any:
    base_url = "https://intervals.icu/api/v1"
    endpoint = f"athlete/{athlete_id}/events"
    params = {"oldest": oldest, "newest": newest}

    url = f"{base_url}/{endpoint}?" + urlencode(params)

    async with aiohttp.ClientSession() as session:
        return await _request(session, url, api_key, verbose)