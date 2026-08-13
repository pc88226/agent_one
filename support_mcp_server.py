# support_mcp_server.py — MCP server exposing support tools over Streamable HTTP

from __future__ import annotations

import os

from mcp.server.fastmcp import FastMCP

from support_db import fetch_faq_articles, fetch_order, list_order_ids

mcp = FastMCP(
    "agent-one-support",
    host=os.getenv("SUPPORT_MCP_HOST", "127.0.0.1"),
    port=int(os.getenv("SUPPORT_MCP_PORT", "8765")),
)


@mcp.tool()
def lookup_order_status(order_id: str) -> str:
    """Look up the status of a customer order by order ID (e.g. ORD-1001)."""
    print("lookup_order_status", order_id)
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


@mcp.tool()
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


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
