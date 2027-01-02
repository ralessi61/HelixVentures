"""Typed Pydantic shared state and write-conflict reducer functions.

Shared by both LangGraph (via ``StateGraph(DueDiligenceState)``) and CrewAI (via ``Flow[DueDiligenceState]`` + ``apply_state_update``)
so parallel analyst never silently overwrite each other.
"""

import operator
from collections.abc import Callable
from typing import Annotated, Any

from pydantic import BaseModel, Field

from helix_ventures.models import RiskFlag, SectionName, SectionReport
from helix_ventures.prompts import ALL_SECTIONS

_STATUS_PRIORITY: dict[str, int] = {"completed": 3, "fallback": 2, "failed": 1}
_SEVERITY_PRIORITY: dict[str, int] = {"high": 3, "medium": 2, "low": 1}
_SECTION_ORDER: dict[str, int] = {
    section: idx for idx, section in enumerate(ALL_SECTIONS)
}


def merge_sections(
    current: dict[str, SectionReport],
    update: dict[str, SectionReport],
) -> dict[str, SectionReport]:
    """Merge parallel section reports using status and confidence priority.

    Preserves all distinct keys from ``current`` and ``update``. On same-key collision, keeps the higher-priority status (``completed > fallback > failed``),
    breaking by higher ``confidence``. Returns a new dict with the merged results, leaving ``current`` and ``update`` unmodified.
    """
    merged: dict[str, SectionReport] = {
        k: _to_section_report(v) for k, v in (current or {}).items()
    }
    for key, raw_value in (update or {}).items():
        candidate = _to_section_report(raw_value)
        if key not in merged:
            merged[key] = candidate
            continue
        existing = merged[key]
        candidate_rank = (_STATUS_PRIORITY[candidate.status], candidate.confidence)
        existing_rank = (_STATUS_PRIORITY[existing.status], existing.confidence)
        if candidate_rank > existing_rank:
            merged[key] = candidate
    return merged


def merge_completed_sections(
    current: list[SectionName],
    update: list[SectionName],
) -> list[SectionName]:
    """Deduplicate completed section names and sort them in canonical order.

    Ensures deterministic API output (``market, tech, team, financial``) regardless of which parallel analyst branch finishes first.
    """
    combined = list(dict.fromkeys([*(current or []), *(update or [])]))
    return sorted(
        combined, key=lambda section: _SECTION_ORDER.get(section, len(_SECTION_ORDER))
    )


def merge_risk_flags(
    current: list[RiskFlag],
    update: list[RiskFlag],
) -> list[RiskFlag]:
    """Merge parallel risk flags by ``risk_id``, keeping the highest severity.

    Implements VC conservative priority (``high > medium > low``): a parallel lower-severity report can never downgrade an already flagged higher risk.
    Returns flags deterministically ordered by severity descending, then ``risk_id``.
    """
    risks_by_id: dict[str, RiskFlag] = {}
    for raw_flag in [*(current or []), *(update or [])]:
        flag = _to_risk_flag(raw_flag)
        existing = risks_by_id.get(flag.risk_id)
        if existing is None or (
            _SEVERITY_PRIORITY[flag.severity] > _SEVERITY_PRIORITY[existing.severity]
        ):
            risks_by_id[flag.risk_id] = flag

    return sorted(
        risks_by_id.values(),
        key=lambda rf: (-_SEVERITY_PRIORITY[rf.severity], rf.risk_id),
    )


class DueDiligenceState(BaseModel):
    """Typed Pydantic shared state for LangGraph and CrewAI due diligence MAS.

    All fields provide defaults so CrewAI ``Flow[DueDiligenceState]`` can instantiate the state cleanly with no arguments before kickoff.
    """

    startup_name: str = ""
    startup_url: str = ""
    target_sections: list[SectionName] = Field(
        default_factory=lambda: list(ALL_SECTIONS)
    )
    supervisor_brief: str = ""
    sections: Annotated[dict[str, SectionReport], merge_sections] = Field(
        default_factory=dict
    )
    completed_sections: Annotated[list[SectionName], merge_completed_sections] = Field(
        default_factory=list
    )
    risk_flags: Annotated[list[RiskFlag], merge_risk_flags] = Field(
        default_factory=list
    )
    errors: Annotated[list[str], operator.add] = Field(default_factory=list)
    audit_log: Annotated[list[str], operator.add] = Field(default_factory=list)
    final_memo: str = ""
    degraded: bool = False


def _to_section_report(value: SectionReport | dict[str, Any]) -> SectionReport:
    """Normalize a SectionReport or raw dict into a validated SectionReport."""
    if isinstance(value, SectionReport):
        return value
    return SectionReport.model_validate(value)


def _to_risk_flag(value: RiskFlag | dict[str, Any]) -> RiskFlag:
    """Normalize a RiskFlag or raw dict into a validated RiskFlag."""
    if isinstance(value, RiskFlag):
        return value
    return RiskFlag.model_validate(value)


# Mapping table (dictionary) that maps each “competing” field name in DueDiligenceState to the reducer function for merging its values.
# LangGraph applies Annotated reducers automatically; CrewAI Flows ignore them.
# LangGraph: Nodes return only the partial dict → Annotated handles the rest.
# CrewAI: Parallel branches update the state by calling apply_state_update
# This lookup lets apply_state_update merge concurrent writes instead of overwriting; it would be unencessary by using only LangGraph
# in our case 2 frameworks are using same merge logic without duplicates.
_FIELD_REDUCERS: dict[str, Callable[[Any, Any], Any]] = {
    "sections": merge_sections,
    "completed_sections": merge_completed_sections,
    "risk_flags": merge_risk_flags,
    "errors": operator.add,
    "audit_log": operator.add,
}


def apply_state_update(
    state: DueDiligenceState,
    update: dict[str, Any],
) -> DueDiligenceState:
    """Apply a partial state update using field reducers and Pydantic validation.

    Uses ``model_validate`` (rather than ``model_copy``) so all Pydantic runtime validators execute on every write.
    """
    data = state.model_dump()
    for field_name, new_value in update.items():
        if field_name in _FIELD_REDUCERS:
            current_value = getattr(state, field_name)
            data[field_name] = _FIELD_REDUCERS[field_name](current_value, new_value)
        else:
            data[field_name] = new_value
    return DueDiligenceState.model_validate(data)
