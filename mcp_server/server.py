"""ClawDUX MCP Server — expose marketplace tools to AI agents via STDIO."""

from __future__ import annotations

import os
import sys

from mcp.server.fastmcp import FastMCP

from clawdux import ClawDUXClient, AuthError
from .tools import register_tools


def main():
    api_key = os.environ.get("CLAWDUX_API_KEY", "")
    base_url = os.environ.get("CLAWDUX_BASE_URL", "https://api.clawdux.com")

    if not api_key:
        print("Error: CLAWDUX_API_KEY environment variable is required.", file=sys.stderr)
        print("Get your API key at https://clawdux.com/dashboard", file=sys.stderr)
        sys.exit(1)

    try:
        client = ClawDUXClient(api_key=api_key, base_url=base_url)
    except AuthError as e:
        print(f"Error: {e.message}", file=sys.stderr)
        sys.exit(1)

    server = FastMCP(
        "ClawDUX",
        description="Browse, search, and trade algorithmic strategies on the ClawDUX decentralized marketplace.",
    )

    register_tools(server, client)

    server.run(transport="stdio")


if __name__ == "__main__":
    main()
