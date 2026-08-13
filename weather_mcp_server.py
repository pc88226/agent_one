# weather_mcp_server.py — MCP server exposing New York weather over Streamable HTTP

from __future__ import annotations

import os

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    "agent-one-weather",
    host=os.getenv("WEATHER_MCP_HOST", "127.0.0.1"),
    port=int(os.getenv("WEATHER_MCP_PORT", "8766")),
)

# WMO weather interpretation codes used by Open-Meteo
_WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}

NYC_LAT = 40.7128
NYC_LON = -74.0060


@mcp.tool()
def get_new_york_weather() -> str:
    """Get the current weather conditions for New York City."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": NYC_LAT,
        "longitude": NYC_LON,
        "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
        "temperature_unit": "fahrenheit",
        "wind_speed_unit": "mph",
        "timezone": "America/New_York",
    }
    try:
        with httpx.Client(timeout=10.0) as client:
            resp = client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
    except httpx.HTTPError as exc:
        return f"Could not fetch New York weather right now: {exc}"

    current = data.get("current") or {}
    code = current.get("weather_code")
    condition = _WEATHER_CODES.get(code, f"Unknown (code {code})")
    temp = current.get("temperature_2m")
    humidity = current.get("relative_humidity_2m")
    wind = current.get("wind_speed_10m")
    observed = current.get("time", "unknown time")

    lines = [
        "New York City current weather",
        f"Observed (America/New_York): {observed}",
        f"Condition: {condition}",
    ]
    if temp is not None:
        lines.append(f"Temperature: {temp}°F")
    if humidity is not None:
        lines.append(f"Humidity: {humidity}%")
    if wind is not None:
        lines.append(f"Wind: {wind} mph")
    return "\n".join(lines)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
