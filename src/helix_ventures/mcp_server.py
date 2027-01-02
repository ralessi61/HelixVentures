"""Helix Ventures Startup Intelligence MCP Server."""

import argparse
import json
from typing import Any

from mcp.server.fastmcp import FastMCP

from helix_ventures.tools import MOCK_STARTUP_KB

mcp = FastMCP("helix-mcp", stateless_http=True, json_response=True)


def _lookup_startup(startup_name: str) -> dict[str, Any] | None:
    """Lookup a startup by name in the database.

    Returns the startup record as a dict if found, otherwise None.
    """
    startup_name_strip = startup_name.strip().lower()
    if not startup_name_strip:
        return None

    for startup_key, startup_data in MOCK_STARTUP_KB.items():
        first_name = startup_key.split()[0]
        if (
            startup_key in startup_name_strip
            or startup_data["name"].lower() in startup_name_strip
            or first_name in startup_name_strip
        ):
            return startup_data
    return None


def _not_found_startup(startup_name: str) -> str:
    """Return a JSON payload indicating startup not found."""
    return json.dumps(
        {
            "found": False,
            "startup_name": startup_name.strip(),
            "error": f"Startup '{startup_name.strip()}' not found in database.",
            "available_startups": list(MOCK_STARTUP_KB.keys()),
        },
        ensure_ascii=False,
        indent=2,
    )


@mcp.tool()
def get_startup_profile(startup_name: str, startup_url: str = "") -> str:
    """Get the profile of a startup by name.

    Args:
        startup_name: The name of the startup to look up.
        startup_url: Optional URL of the startup (not used in lookup).

    Returns:
        A JSON string containing the startup profile or an error message.
    """
    startup_data = _lookup_startup(startup_name)
    if not startup_data:
        return _not_found_startup(startup_name)

    return json.dumps(
        {
            "found": True,
            "startup_name": startup_data["name"],
            "startup_url": startup_data["url"],
            "profile": startup_data.get("profile", {}),
        },
        ensure_ascii=False,
        indent=2,
    )


@mcp.tool()
def get_financial_metrics(startup_name: str) -> str:
    """Get the financial metrics of a startup by name.

    Args:
        startup_name: The name of the startup to look up.

    Returns:
        A JSON string containing the financial metrics or an error message.
    """
    startup_data = _lookup_startup(startup_name)
    if not startup_data:
        return _not_found_startup(startup_name)

    return json.dumps(
        {
            "found": True,
            "startup_name": startup_data["name"],
            "financials": startup_data.get("financials", {}),
        },
        ensure_ascii=False,
        indent=2,
    )


@mcp.tool()
def get_founder_track_record(startup_name: str) -> str:
    """Get the founder track record of a startup by name.

    Args:
        startup_name: The name of the startup to look up.

    Returns:
        A JSON string containing the founder track record or an error message.
    """
    startup_data = _lookup_startup(startup_name)
    if not startup_data:
        return _not_found_startup(startup_name)

    return json.dumps(
        {
            "found": True,
            "startup_name": startup_data["name"],
            "team": startup_data.get("team", {}),
        },
        ensure_ascii=False,
        indent=2,
    )


def main() -> None:
    """Main entry point for the Helix Ventures MCP server."""
    parser = argparse.ArgumentParser(
        description="Helix Ventures Startup Intelligence MCP Server"
    )
    parser.add_argument(
        "--transport",
        choices=["stdio", "streamable-http"],
        default="stdio",
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8100)
    args = parser.parse_args()

    if args.transport == "streamable-http":
        mcp.settings.host = args.host
        mcp.settings.port = args.port

    mcp.run(transport=args.transport)


if __name__ == "__main__":
    main()
