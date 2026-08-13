# root_agent.py — Routes between support and New York weather agents

from google.adk.agents import LlmAgent

from support_agent import support_agent, support_toolset
from weather_agent import weather_agent, weather_toolset

root_agent = LlmAgent(
    name="AgentOne",
    model="gemini-3.1-flash-lite",
    description=(
        "Routes customer support and New York weather questions to the right specialist."
    ),
    instruction=(
        "You are the Agent One coordinator.\n"
        "- For order status, shipping, returns, billing, accounts, or FAQ questions, "
        "transfer to SupportAgent.\n"
        "- For New York / NYC weather questions, transfer to NewYorkWeatherAgent.\n"
        "- If the request is unclear, ask one short clarifying question.\n"
        "- Do not invent order or weather data."
    ),
    sub_agents=[support_agent, weather_agent],
)

# Exported so the API can close MCP connections on shutdown
all_toolsets = (support_toolset, weather_toolset)
