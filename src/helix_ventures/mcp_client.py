"""Helix Ventures MCP Client for LangGraph and CrewAI."""

import os
import socket
import sys
from pathlib import Path
from typing import Any, Literal
from urllib.parse import urlparse

from helix_ventures.logging_config import get_logger
from helix_ventures.prompts import AGENT_CARDS

log = get_logger("mcp_client")

_SRC_DIR = str(Path(__file__).resolve().parents[1])


DEFAULT_MCP_SERVER_URL = "http://127.0.0.1:8100/mcp"

MCP_TOOL_NAMES: frozenset[str] = frozenset(
    {"get_startup_profile", "get_financial_metrics", "get_founder_track_record"}
)


def get_mcp_server_url() -> str:
    """Get the MCP server URL from the environment variable or use the default."""
    return (
        os.environ.get("MCP_SERVER_URL", DEFAULT_MCP_SERVER_URL).strip()
        or DEFAULT_MCP_SERVER_URL
    )


def get_allowed_mcp_tools(agent_id: str) -> set[str]:
    """Get the allowed MCP tools for a given agent ID.

    Args:
        agent_id: The ID of the agent.
    """
    card = AGENT_CARDS[agent_id]
    return {tool_name for tool_name in card.tools if tool_name in MCP_TOOL_NAMES}


def filter_tools_for_agent(tools: list[Any], agent_id: str) -> list[Any]:
    """Keep only MCP tools authorized for the given agent_id in AGENT_CARDS."""
    allowed_tools = get_allowed_mcp_tools(agent_id)
    return [tool for tool in tools if getattr(tool, "name", None) in allowed_tools]


def build_langgraph_mcp_config(
    transport: Literal["streamable_http", "stdio"] = "streamable_http",
    server_url: str | None = None,
) -> dict[str, dict[str, Any]]:
    """Build a LangGraph MCP config dictionary for the Helix Ventures MCP server.

    Args:
        transport: The transport method to use ("streamable_http" or "stdio").
        server_url: Optional custom MCP server URL. If not provided, uses the default or environment variable.

    Returns:
        A dictionary suitable for LangGraph MCP configuration.
    """
    if server_url is None:
        server_url = get_mcp_server_url()

    if transport == "streamable_http":
        # Ensure the server URL ends with /mcp for streamable_http transport
        if not server_url.endswith("/mcp"):
            server_url = server_url.rstrip("/") + "/mcp"
        return {"helix_startup_intel": {"transport": transport, "url": server_url}}

    if transport == "stdio":
        existing_pythonpath = os.environ.get("PYTHONPATH", "")
        pythonpath = (
            f"{_SRC_DIR}{os.pathsep}{existing_pythonpath}"
            if existing_pythonpath
            else _SRC_DIR
        )
        return {
            "helix_startup_intel": {
                "command": sys.executable,
                "args": ["-m", "helix_ventures.mcp_server", "--transport", "stdio"],
                "transport": "stdio",
                "env": {**os.environ, "PYTHONPATH": pythonpath},
            }
        }

    raise ValueError(f"Unsupported MCP transport: {transport}")


async def load_langgraph_mcp_tools(
    agent_id: str | None = None,
    transport: Literal["streamable_http", "stdio"] = "streamable_http",
    server_url: str | None = None,
) -> list[Any]:
    """Load the Helix Ventures MCP tools for LangGraph, optionally filtering by agent ID.

    Falls back to an empty list if ``langchain-mcp-adapters`` is not installed
    or the MCP server is unreachable so analysts can still rely on ``web_search``.

    Args:
        agent_id: Optional agent ID to filter allowed tools.
        transport: The transport method to use ("streamable_http" or "stdio").
        server_url: Optional custom MCP server URL.

    Returns:
        A list of MCP tool objects (empty list on fallback).
    """
    config = build_langgraph_mcp_config(transport=transport, server_url=server_url)
    try:
        from langchain_mcp_adapters.client import MultiServerMCPClient

        client = MultiServerMCPClient(config)
        tools = await client.get_tools()
    except Exception as ex:  # noqa: BLE001
        log.warning(
            "mcp_client.langgraph_unavailable",
            transport=transport,
            agent_id=agent_id,
            err=str(ex),
        )
        return []

    if agent_id:
        tools = filter_tools_for_agent(tools, agent_id)

    return tools


def is_mcp_http_reachable(
    server_url: str | None = None,
    timeout_seconds: float = 1.5,
) -> bool:
    """Return True if the MCP HTTP server TCP endpoint accepts connections."""
    url = (server_url or get_mcp_server_url()).strip()
    parsed = urlparse(url)
    host = parsed.hostname
    if not host:
        return False
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    try:
        with socket.create_connection((host, port), timeout=timeout_seconds):
            return True
    except OSError:
        return False


def build_crewai_mcp_server(
    server_url: str | None = None,
    check_reachable: bool = True,
) -> Any | None:
    """Create a CrewAI ``MCPServerHTTP`` descriptor for the Helix MCP server.

    Returns ``None`` (with a warning log) if the server is unreachable or
    ``crewai`` is not installed, allowing agents to fall back to ``web_search``.
    """
    url = (server_url or get_mcp_server_url()).strip()
    if not url.endswith("/mcp"):
        url = url.rstrip("/") + "/mcp"

    if check_reachable and not is_mcp_http_reachable(url):
        log.warning("mcp_client.crewai_http_unreachable", url=url)
        return None

    try:
        from crewai.mcp import MCPServerHTTP

        return MCPServerHTTP(url=url)

    except Exception as ex:  # noqa: BLE001
        log.warning("mcp_client.crewai_unavailable", url=url, err=str(ex))
        return None
