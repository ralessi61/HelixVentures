"""Unit tests for reproducible mock search and Tavily fallback in helix_ventures.tools."""

import pytest

from helix_ventures import tools


def test_mock_search_ranks_financials_first_for_neurospark(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("USE_REAL_TAVILY", "false")
    results = tools.web_search_core("NeuroSpark ARR burn runway funding", max_results=3)

    assert len(results) == 3
    assert results[0]["title"] == "NeuroSpark — financials"
    assert "arr_usd" in results[0]["content"]
    assert results[0]["url"].startswith("https://")


def test_mock_search_matches_partial_name_and_tech_section(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("USE_REAL_TAVILY", "false")
    results = tools.web_search_core("GridPulse tech stack architecture", max_results=2)

    assert len(results) == 2
    assert results[0]["title"] == "GridPulse AI — tech"
    assert "TimescaleDB" in results[0]["content"]


def test_mock_search_unknown_startup_returns_explicit_empty_match(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("USE_REAL_TAVILY", "false")
    results = tools.web_search_core("UnknownStartup XYZ market", max_results=4)

    assert len(results) == 1
    assert results[0]["title"] == "No mock startup match"
    assert "No mock data found" in results[0]["content"]


def test_real_tavily_falls_back_to_mock_when_api_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("USE_REAL_TAVILY", "true")
    monkeypatch.delenv("TAVILY_API_KEY", raising=False)

    results = tools.web_search_core("AegisCloud founders CEO CTO", max_results=2)

    assert len(results) == 2
    assert results[0]["title"] == "AegisCloud — team"
    assert "Anthony Stark" in results[0]["content"]
