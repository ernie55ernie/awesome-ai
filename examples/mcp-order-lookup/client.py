"""Discover the tool, check four responses and apply a fictional return policy."""

import asyncio
import json
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters

CASES = {
    "R1001": {"days_since_delivery": 14},
    "R1002": {"days_since_delivery": 45},
    "R1003": {"status": "unavailable"},  # Another customer's order
    "R9999": {"status": "unavailable"},  # Unknown order
}


async def main() -> None:
    server = StdioServerParameters(
        command=sys.executable, args=[str(Path(__file__).with_name("server.py"))]
    )
    async with Client(server) as client:
        (tool,) = (await client.list_tools()).tools
        if tool.name != "lookup_order" or not (
            tool.annotations and tool.annotations.read_only_hint
        ):
            raise RuntimeError("Expected a single read-only lookup_order tool")

        for order_id, expected in CASES.items():
            reply = await client.call_tool(tool.name, {"order_id": order_id})
            if reply.is_error or reply.structured_content != expected:
                raise RuntimeError(f"Unexpected result for {order_id}")
            # Some clients display the text copy of the result.
            (block,) = reply.content
            if block.type != "text" or json.loads(block.text) != expected:
                raise RuntimeError(f"Unexpected text for {order_id}")

            days = reply.structured_content.get("days_since_delivery")
            if days is None:
                print(order_id, "unavailable")
            else:
                print(order_id, days, "days", "approve" if days <= 30 else "decline")


if __name__ == "__main__":
    asyncio.run(main())
