"""Expose a single read-only tool over standard input and output."""

from mcp.server import MCPServer
from mcp.types import ToolAnnotations

server = MCPServer("Fictional orders")

# A fixed identity stands in for a verified session in this local demo.
CUSTOMER = "alice"
DAYS_SINCE_DELIVERY = {
    ("alice", "R1001"): 14,
    ("alice", "R1002"): 45,
    ("bob", "R1003"): 7,
}


@server.tool(annotations=ToolAnnotations(read_only_hint=True, open_world_hint=False))
def lookup_order(order_id: str) -> dict[str, int | str]:
    """Get the delivery age of an order belonging to the current customer."""
    days = DAYS_SINCE_DELIVERY.get((CUSTOMER, order_id))
    if days is None:
        return {"status": "unavailable"}
    return {"days_since_delivery": days}


if __name__ == "__main__":
    server.run(transport="stdio")
