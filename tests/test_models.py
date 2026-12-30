"""Unit tests for Pydantic data contracts in helix_ventures.models."""

import pytest
from pydantic import ValidationError

from helix_ventures.models import (
    DueDiligenceRequest,
    DueDiligenceResponse,
    ExecutionMetadata,
    RiskFlag,
    SectionReport,
)


class TestDueDiligenceRequest:
    def test_valid_request_strips_whitespace_and_uses_default_framework(self) -> None:
        req = DueDiligenceRequest(
            startup_name="  NeuroSpark  ",
            startup_url="  https://neurospark.example.com  ",
        )
        assert req.startup_name == "NeuroSpark"
        assert req.startup_url == "https://neurospark.example.com"
        assert req.framework == "langgraph"

    def test_startup_name_is_truncated_to_500_chars(self) -> None:
        req = DueDiligenceRequest(
            startup_name="A" * 600,
            startup_url="http://example.com",
            framework="crewai",
        )
        assert len(req.startup_name) == 500
        assert req.framework == "crewai"

    def test_blank_startup_name_raises_validation_error(self) -> None:
        with pytest.raises(ValidationError):
            DueDiligenceRequest(
                startup_name="   ",
                startup_url="https://neurospark.example.com",
            )

    def test_url_without_http_scheme_raises_validation_error(self) -> None:
        with pytest.raises(ValidationError):
            DueDiligenceRequest(
                startup_name="NeuroSpark",
                startup_url="neurospark.example.com",
            )

    def test_invalid_framework_raises_validation_error(self) -> None:
        with pytest.raises(ValidationError):
            DueDiligenceRequest(
                startup_name="NeuroSpark",
                startup_url="https://neurospark.example.com",
                framework="autogen",
            )


class TestExecutionMetadata:
    def test_zero_values_are_allowed_for_offline_or_degraded_runs(self) -> None:
        meta = ExecutionMetadata(total_tokens=0, duration_seconds=0.0)
        assert meta.total_tokens == 0
        assert meta.duration_seconds == 0.0
        assert meta.estimated_cost_usd == 0.0
        assert meta.degraded is False

    def test_negative_tokens_or_duration_raise_validation_error(self) -> None:
        with pytest.raises(ValidationError):
            ExecutionMetadata(total_tokens=-1, duration_seconds=1.0)
        with pytest.raises(ValidationError):
            ExecutionMetadata(total_tokens=10, duration_seconds=-0.5)
        with pytest.raises(ValidationError):
            ExecutionMetadata(
                total_tokens=10, duration_seconds=1.0, estimated_cost_usd=-0.01
            )


class TestDueDiligenceResponse:
    def test_valid_response_and_default_completed_sections(self) -> None:
        meta = ExecutionMetadata(total_tokens=48230, duration_seconds=142.0)
        resp = DueDiligenceResponse(
            final_memo="  # Due Diligence — NeuroSpark  ",
            execution_metadata=meta,
        )
        assert resp.completed_sections == []
        assert resp.final_memo == "# Due Diligence — NeuroSpark"

    def test_blank_final_memo_raises_validation_error(self) -> None:
        meta = ExecutionMetadata(total_tokens=100, duration_seconds=2.5)
        with pytest.raises(ValidationError):
            DueDiligenceResponse(
                completed_sections=["market"],
                final_memo="   ",
                execution_metadata=meta,
            )

    def test_invalid_section_name_in_completed_sections_raises_error(self) -> None:
        meta = ExecutionMetadata(total_tokens=100, duration_seconds=2.5)
        with pytest.raises(ValidationError):
            DueDiligenceResponse(
                completed_sections=["market", "legal"],
                final_memo="# Memo",
                execution_metadata=meta,
            )


class TestSectionReport:
    def test_failed_section_uses_empty_list_defaults(self) -> None:
        report = SectionReport(
            section="financial",
            summary="Unavailable due to API timeout",
            status="failed",
        )
        assert report.section == "financial"
        assert report.key_findings == []
        assert report.sources == []
        assert report.confidence == 0.0
        assert report.status == "failed"

    def test_confidence_bounds_are_enforced(self) -> None:
        with pytest.raises(ValidationError):
            SectionReport(section="market", summary="Valid", confidence=-0.1)
        with pytest.raises(ValidationError):
            SectionReport(section="market", summary="Valid", confidence=1.1)

    def test_blank_summary_raises_validation_error(self) -> None:
        with pytest.raises(ValidationError):
            SectionReport(section="tech", summary="   ", status="completed")


class TestRiskFlag:
    def test_risk_id_is_stripped_and_lowercased(self) -> None:
        flag = RiskFlag(
            risk_id="  Cloud_Cost  ",
            category="tech",
            severity="high",
            description="  High GPU inference spend  ",
            reported_by="  tech_reviewer  ",
        )
        assert flag.risk_id == "cloud_cost"
        assert flag.description == "High GPU inference spend"
        assert flag.reported_by == "tech_reviewer"

    def test_blank_fields_and_invalid_severity_raise_validation_error(self) -> None:
        with pytest.raises(ValidationError):
            RiskFlag(
                risk_id="   ",
                category="market",
                severity="low",
                description="desc",
                reported_by="market_analyst",
            )
        with pytest.raises(ValidationError):
            RiskFlag(
                risk_id="churn",
                category="financial",
                severity="critical",
                description="High churn",
                reported_by="financial_analyst",
            )
