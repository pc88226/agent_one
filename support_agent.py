# support_agent.py — Customer support agent (separate from blog ContentAssistant)

import os

from dotenv import load_dotenv
from google.adk.agents import LlmAgent

from support_db import fetch_faq_articles, fetch_order, list_order_ids

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise RuntimeError("Missing GOOGLE_API_KEY in .env")


def lookup_order_status(order_id: str) -> str:
    """Look up the status of a customer order by order ID (e.g. ORD-1001)."""
    key = order_id.strip().upper()
    order = fetch_order(key)
    if not order:
        known = ", ".join(list_order_ids()) or "none"
        return (
            f"No order found for '{order_id}'. "
            f"Ask the customer to verify the ID. Known IDs: {known}."
        )
    lines = [f"Order {order['order_id']}: status={order['status']}"]
    if order.get("carrier"):
        lines.append(f"Carrier: {order['carrier']}")
    if order.get("tracking"):
        lines.append(f"Tracking: {order['tracking']}")
    if order.get("eta"):
        lines.append(f"ETA: {order['eta']}")
    return "\n".join(lines)


def search_faq(query: str) -> str:
    """Search FAQ articles for shipping, returns, billing, and account topics."""
    q = query.lower()
    articles = fetch_faq_articles()
    matches = [
        f"**{item['title']}**: {item['answer']}"
        for item in articles
        if any(k in q for k in item["keywords"])
    ]
    if not matches:
        topics = ", ".join(item["title"].lower() for item in articles)
        return (
            f"No FAQ match. Topics covered: {topics or 'none'}. "
            "If the issue is outside these topics, politely offer to escalate to a human agent."
        )
    return "\n\n".join(matches)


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
    tools=[lookup_order_status, search_faq],
)
