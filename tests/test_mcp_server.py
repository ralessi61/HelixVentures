"""Unit and protocol-dispatch tests for the custom Helix Ventures MCP server."""

import asyncio
import json

import pytest

from helix_ventures.mcp_server import (
    get_financial_metrics,
    get_founder_track_record,
    get_startup_profile,
    mcp,
)


def test_mcp_server_registers_all_three_expected_tools() -> None:
    tools = asyncio.run(mcp.list_tools())
    tool_names = {tool.name for tool in tools}

    assert tool_names == {
        "get_startup_profile",
        "get_financial_metrics",
        "get_founder_track_record",
    }


def test_get_startup_profile_returns_neurospark_profile() -> None:
    payload = json.loads(get_startup_profile("NeuroSpark"))

    assert payload["found"] is True
    assert payload["startup_name"] == "NeuroSpark"
    assert payload["startup_url"] == "https://neurospark.example.com"
    assert payload["profile"]["founded_year"] == 2023
    assert "PyTorch" in payload["profile"]["declared_tech_stack"]


def test_get_financial_metrics_matches_partial_name_case_insensitive() -> None:
    payload = json.loads(get_financial_metrics("gridpulse"))

    assert payload["found"] is True
    assert payload["startup_name"] == "GridPulse AI"
    assert "arr_usd" in payload["financials"]
    assert "runway_months" in payload["financials"]
    assert "monthly_burn_usd" in payload["financials"]


def test_get_founder_track_record_returns_aegiscloud_founders() -> None:
    payload = json.loads(get_founder_track_record("AegisCloud"))

    assert payload["found"] is True
    assert payload["startup_name"] == "AegisCloud"
    founder_names = [f["name"] for f in payload["team"]["founders"]]
    assert "Anthony Stark" in founder_names


@pytest.mark.parametrize("bad_name", ["", "   ", "NonExistentStartup"])
def test_unknown_and_empty_startup_names_return_clean_not_found_json(
    bad_name: str,
) -> None:
    for tool_fn in (
        get_startup_profile,
        get_financial_metrics,
        get_founder_track_record,
    ):
        payload = json.loads(tool_fn(bad_name))
        assert payload["found"] is False
        assert "not found" in payload["error"].lower()
        assert "neurospark" in payload["available_startups"]


def test_fastmcp_call_tool_dispatches_via_protocol() -> None:
    content_blocks, _ = asyncio.run(
        mcp.call_tool("get_financial_metrics", {"startup_name": "NeuroSpark"})
    )

    assert len(content_blocks) == 1
    payload = json.loads(content_blocks[0].text)
    assert payload["found"] is True
    assert payload["startup_name"] == "NeuroSpark"
    assert "arr_usd" in payload["financials"]
