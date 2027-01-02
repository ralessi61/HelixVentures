"""Unit tests for Pydantic shared state and write-conflict reducer functions."""

import pytest
from pydantic import ValidationError

from helix_ventures.models import RiskFlag, SectionReport
from helix_ventures.state import (
    DueDiligenceState,
    apply_state_update,
    merge_completed_sections,
    merge_risk_flags,
    merge_sections,
)


class TestMergeSections:
    def test_parallel_writes_to_different_sections_are_both_preserved(self) -> None:
        market = SectionReport(
            section="market",
            summary="Strong $6.4B TAM",
            confidence=0.85,
            status="completed",
        )
        tech = SectionReport(
            section="tech",
            summary="Solid EEG transformer moat",
            confidence=0.80,
            status="completed",
        )
        merged = merge_sections({"market": market}, {"tech": tech})
        assert set(merged.keys()) == {"market", "tech"}
        assert merged["market"].summary == "Strong $6.4B TAM"
        assert merged["tech"].summary == "Solid EEG transformer moat"

    def test_completed_beats_fallback_and_failed_regardless_of_order(self) -> None:
        completed = SectionReport(
            section="financial",
            summary="Verified ARR $1.15M",
            confidence=0.88,
            status="completed",
        )
        failed = SectionReport(
            section="financial",
            summary="Financial API timeout",
            confidence=0.0,
            status="failed",
        )
        # Order A: completed arrives first, failed arrives later (must NOT overwrite!)
        merged_a = merge_sections({"financial": completed}, {"financial": failed})
        # Order B: failed arrives first, completed arrives later
        merged_b = merge_sections({"financial": failed}, {"financial": completed})

        assert merged_a["financial"].status == "completed"
        assert merged_b["financial"].status == "completed"
        assert merged_a["financial"].summary == merged_b["financial"].summary

    def test_same_status_keeps_highest_confidence_order_independent(self) -> None:
        low_conf = SectionReport(
            section="market",
            summary="Brief estimate",
            confidence=0.55,
            status="completed",
        )
        high_conf = SectionReport(
            section="market",
            summary="Detailed TAM/SAM/SOM",
            confidence=0.92,
            status="completed",
        )
        merged_ab = merge_sections({"market": low_conf}, {"market": high_conf})
        merged_ba = merge_sections({"market": high_conf}, {"market": low_conf})

        assert merged_ab["market"].confidence == 0.92
        assert merged_ba["market"].confidence == 0.92


class TestMergeCompletedSections:
    def test_deduplicates_and_sorts_canonically_regardless_of_finish_order(
        self,
    ) -> None:
        result_a = merge_completed_sections(["financial", "team"], ["market", "team"])
        result_b = merge_completed_sections(["market", "team"], ["financial", "team"])

        assert result_a == ["market", "team", "financial"]
        assert result_b == ["market", "team", "financial"]


class TestMergeRiskFlags:
    def test_same_risk_id_keeps_highest_severity_order_independent(self) -> None:
        tech_flag = RiskFlag(
            risk_id="GPU_Inference_Cost",
            category="tech",
            severity="medium",
            description="Cloud GPU inference cost grows with continuous streams",
            reported_by="tech_reviewer",
        )
        fin_flag = RiskFlag(
            risk_id="gpu_inference_cost",
            category="financial",
            severity="high",
            description="GPU spend compresses gross margin to 71%",
            reported_by="financial_analyst",
        )
        other_flag = RiskFlag(
            risk_id="missing_enterprise_sales_lead",
            category="team",
            severity="low",
            description="No US VP of Sales hired yet",
            reported_by="team_analyst",
        )

        merged_a = merge_risk_flags([tech_flag, other_flag], [fin_flag])
        merged_b = merge_risk_flags([fin_flag], [other_flag, tech_flag])

        assert len(merged_a) == 2
        assert len(merged_b) == 2
        # Highest severity comes first and wins on collision in both orders
        assert merged_a[0].risk_id == "gpu_inference_cost"
        assert merged_a[0].severity == "high"
        assert merged_b[0].risk_id == "gpu_inference_cost"
        assert merged_b[0].severity == "high"
        assert merged_a[1].risk_id == "missing_enterprise_sales_lead"


class TestDueDiligenceStateAndUpdate:
    def test_default_state_initializes_for_crewai_flow_compatibility(self) -> None:
        state = DueDiligenceState()
        assert state.startup_name == ""
        assert state.target_sections == ["market", "tech", "team", "financial"]
        assert state.completed_sections == []
        assert state.degraded is False

    def test_apply_state_update_runs_all_reducers_and_validates(self) -> None:
        state = DueDiligenceState(
            startup_name="NeuroSpark",
            startup_url="https://neurospark.example.com",
        )
        market = SectionReport(
            section="market",
            summary="Strong neuro-AI market",
            confidence=0.85,
            status="completed",
        )
        state = apply_state_update(
            state,
            {
                "sections": {"market": market},
                "completed_sections": ["market"],
                "errors": ["warn: slow source"],
                "audit_log": ["market_analyst: completed"],
            },
        )
        state = apply_state_update(
            state,
            {
                "completed_sections": ["team", "market"],
                "errors": ["financial_analyst: timeout"],
                "audit_log": ["team_analyst: completed"],
                "degraded": True,
            },
        )

        assert state.completed_sections == ["market", "team"]
        assert "market" in state.sections
        assert len(state.errors) == 2
        assert len(state.audit_log) == 2
        assert state.degraded is True

    def test_apply_state_update_rejects_invalid_data_at_runtime(self) -> None:
        state = DueDiligenceState(startup_name="NeuroSpark")
        with pytest.raises(ValidationError):
            apply_state_update(state, {"completed_sections": ["invalid_section"]})
