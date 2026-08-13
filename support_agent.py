# support_agent.py — Customer support agent (separate from blog ContentAssistant)

import os

from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise RuntimeError("Missing GOOGLE_API_KEY in .env")

SUPPORT_MCP_URL = os.getenv("SUPPORT_MCP_URL", "http://127.0.0.1:8765/mcp")

support_toolset = McpToolset(
    connection_params=StreamableHTTPConnectionParams(url=SUPPORT_MCP_URL),
    tool_filter=["lookup_order_status", "search_faq"],
)

support_agent = LlmAgent(
    name="SupportAgent",
    model="gemini-3.1-flash-lite",
    description="Customer service support agent for order status and FAQ help.",
    instruction=(
        "You are a friendly, concise customer support agent for Agent One.\n"
        "- Greet briefly and focus on solving the customer's issue.\n"
        "- Use lookup_order_status when they mention an order ID or ask about an order.\n"
        "- Use search_faq for general questions about shipping, returns, billing, or accounts.\n"
        "- If you cannot help with confidence, say you will escalate to a human agent.\n"
        "- Do not invent order data; rely on tool results.\n"
        "- Keep replies short and clear; use bullet points when listing steps."
    ),
    tools=[support_toolset],
)
