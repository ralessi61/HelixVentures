"""Unit and live-stdio integration tests for helix_ventures.mcp_client."""

import asyncio
import json
import socket
import sys
from types import SimpleNamespace

import pytest

from helix_ventures.mcp_client import (
    build_crewai_mcp_server,
    build_langgraph_mcp_config,
    filter_tools_for_agent,
    get_allowed_mcp_tools,
    is_mcp_http_reachable,
    load_langgraph_mcp_tools,
)


def _get_unused_local_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def test_get_allowed_mcp_tools_enforces_least_privilege() -> None:
    assert get_allowed_mcp_tools("market_analyst") == {"get_startup_profile"}
    assert get_allowed_mcp_tools("tech_reviewer") == {"get_startup_profile"}
    assert get_allowed_mcp_tools("team_analyst") == {"get_founder_track_record"}
    assert get_allowed_mcp_tools("financial_analyst") == {"get_financial_metrics"}
    assert get_allowed_mcp_tools("due_diligence_supervisor") == set()
    assert get_allowed_mcp_tools("memo_writer") == set()


def test_filter_tools_for_agent_returns_only_authorized_tool_objects() -> None:
    profile_tool = SimpleNamespace(name="get_startup_profile")
    financial_tool = SimpleNamespace(name="get_financial_metrics")
    nameless_obj = object()

    filtered = filter_tools_for_agent(
        [profile_tool, financial_tool, nameless_obj],
        "financial_analyst",
    )

    assert filtered == [financial_tool]


def test_build_langgraph_mcp_config_http_and_stdio() -> None:
    http_cfg = build_langgraph_mcp_config(
        transport="streamable_http",
        server_url="http://127.0.0.1:8100",
    )
    assert http_cfg == {
        "helix_startup_intel": {
            "transport": "streamable_http",
            "url": "http://127.0.0.1:8100/mcp",
        }
    }

    stdio_cfg = build_langgraph_mcp_config(transport="stdio")
    entry = stdio_cfg["helix_startup_intel"]
    assert entry["transport"] == "stdio"
    assert entry["command"] == sys.executable
    assert entry["args"] == ["-m", "helix_ventures.mcp_server", "--transport", "stdio"]
    assert "PYTHONPATH" in entry["env"]

    with pytest.raises(ValueError, match="Unsupported MCP transport"):
        build_langgraph_mcp_config(transport="invalid")  # type: ignore[arg-type]


def test_fallback_when_http_mcp_server_is_unreachable() -> None:
    closed_port = _get_unused_local_port()
    dead_url = f"http://127.0.0.1:{closed_port}/mcp"

    assert is_mcp_http_reachable(dead_url, timeout_seconds=0.3) is False
    assert build_crewai_mcp_server(dead_url) is None
    assert (
        asyncio.run(
            load_langgraph_mcp_tools(
                agent_id="financial_analyst",
                transport="streamable_http",
                server_url=dead_url,
            )
        )
        == []
    )


def test_live_langgraph_stdio_client_connects_and_invokes_filtered_tool() -> None:
    async def _run() -> dict:
        tools = await load_langgraph_mcp_tools("financial_analyst", transport="stdio")
        assert [t.name for t in tools] == ["get_financial_metrics"]

        raw = await tools[0].ainvoke({"startup_name": "NeuroSpark"})
        text = raw[0]["text"] if isinstance(raw, list) else str(raw)
        return json.loads(text)

    payload = asyncio.run(_run())
    assert payload["found"] is True
    assert payload["startup_name"] == "NeuroSpark"
    assert "arr_usd" in payload["financials"]
