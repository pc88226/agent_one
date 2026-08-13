# weather_agent.py — New York weather agent (MCP-backed tools)

import os

from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise RuntimeError("Missing GOOGLE_API_KEY in .env")

WEATHER_MCP_URL = os.getenv("WEATHER_MCP_URL", "http://127.0.0.1:8766/mcp")

weather_toolset = McpToolset(
    connection_params=StreamableHTTPConnectionParams(url=WEATHER_MCP_URL),
    tool_filter=["get_new_york_weather"],
)

weather_agent = LlmAgent(
    name="NewYorkWeatherAgent",
    model="gemini-3.1-flash-lite",
    description="Reports current weather conditions for New York City.",
    instruction=(
        "You are a concise New York City weather assistant.\n"
        "- Use get_new_york_weather whenever the user asks about NYC / New York weather.\n"
        "- Summarize temperature, conditions, humidity, and wind clearly.\n"
        "- Do not invent weather data; rely on the tool result.\n"
        "- Keep replies short."
    ),
    tools=[weather_toolset],
)
