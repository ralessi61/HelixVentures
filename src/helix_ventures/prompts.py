"""Shared AgentCard definitions and prompt builders for LangGraph and CrewAI."""

from pydantic import BaseModel, Field, field_validator

from helix_ventures.models import RiskFlag, SectionName, SectionReport


class AgentCard(BaseModel):
    """Structured representation of an agent card."""

    goal: str
    name: str
    role: str
    backstory: str
    inputs: list[str] = Field(default_factory=list)
    outputs: list[str] = Field(default_factory=list)
    tools: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)
    fallback: str

    @field_validator("goal")
    @classmethod
    def validate_goal(cls, v: str) -> str:
        """Ensure the goal  is not empty."""
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("goal cannot be empty")
        return cleaned

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Ensure the name is not empty."""
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("name cannot be empty")
        return cleaned

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: str) -> str:
        """Ensure the role is not empty."""
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("role cannot be empty")
        return cleaned

    @field_validator("fallback")
    @classmethod
    def validate_fallback(cls, v: str) -> str:
        """Ensure the fallback is not empty."""
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("fallback cannot be empty")
        return cleaned


# Single source of truth for agent definitions across both frameworks:
# LangGraph calls render_system_prompt(AGENT_CARDS["market_analyst"]) to build SystemMessage
# CrewAI reads card = AGENT_CARDS["market_analyst"] and pass Agent(role=card.role, goal=card.goal, backstory=card.backstory, ...)
AGENT_CARDS: dict[str, AgentCard] = {
    "due_diligence_supervisor": AgentCard(
        name="Due Diligence Supervisor",
        role="Investment Due Diligence Coordinator",
        goal=(
            "Scope the four investigation tracks, dispatch specialists in parallel, "
            "audit coverage after fan-in, and trigger memo synthesis."
        ),
        backstory=(
            "Principal at an early-stage VC fund with 12 years of experience "
            "leading investment committee workflows."
        ),
        inputs=["startup_name", "startup_url"],
        outputs=["target_sections", "degraded"],
        tools=[],
        constraints=[
            "Do not run web searches or query MCP databases.",
            "Do not draft the final investment memo directly.",
        ],
        fallback="Proceed to memo synthesis in degraded mode if one or more analysts fail.",
    ),
    "market_analyst": AgentCard(
        name="Market Analyst",
        role="Early-Stage Market & Competitive Analyst",
        goal=(
            "Estimate TAM/SAM/SOM, industry tailwinds, positioning, "
            "go-to-market dynamics, and top 3 competitors."
        ),
        backstory=(
            "Former Gartner and McKinsey analyst specializing in early-stage "
            "B2B SaaS and deep-tech market sizing."
        ),
        inputs=["startup_name", "startup_url"],
        outputs=["sections['market']", "risk_flags"],
        tools=["web_search", "get_startup_profile"],
        constraints=[
            "Do not audit technical architecture or code.",
            "Do not evaluate founder CVs or model financial runway.",
        ],
        fallback="Declare missing market data explicitly and lower confidence instead of fabricating figures.",
    ),
    "tech_reviewer": AgentCard(
        name="Tech Reviewer",
        role="Technical Architecture & Code Reviewer",
        goal=(
            "Assess the startup's technical architecture, code quality, "
            "and technology stack for scalability and maintainability."
        ),
        backstory=(
            "Senior software engineer with experience in reviewing and auditing "
            "early-stage startups' codebases and technical designs."
        ),
        inputs=["startup_name", "startup_url"],
        outputs=["sections['tech']", "risk_flags"],
        tools=["web_search", "get_startup_profile"],
        constraints=[
            "Do not evaluate market positioning or financial metrics.",
            "Do not assess founder backgrounds or team dynamics.",
        ],
        fallback="Declare missing technical data explicitly and lower confidence instead of fabricating assessments.",
    ),
    "team_analyst": AgentCard(
        name="Team Analyst",
        role="Founder & Team Evaluation Specialist",
        goal=(
            "Evaluate the founding team's experience, track record, and "
            "ability to execute on the startup's vision."
        ),
        backstory=(
            "Former startup founder and angel investor with a focus on "
            "founder-market fit and team dynamics."
        ),
        inputs=["startup_name", "startup_url"],
        outputs=["sections['team']", "risk_flags"],
        tools=["web_search", "get_founder_track_record"],
        constraints=[
            "Do not assess market size or technical architecture.",
            "Do not model financial projections or runway.",
        ],
        fallback="Declare missing team data explicitly and lower confidence instead of fabricating assessments.",
    ),
    "financial_analyst": AgentCard(
        name="Financial Analyst",
        role="Early-Stage Financial Modeling Specialist",
        goal=(
            "Analyze the startup's financials, burn rate, runway, and "
            "funding history to assess financial health."
        ),
        backstory=(
            "Chartered financial analyst with experience in early-stage "
            "startup financial modeling and due diligence."
        ),
        inputs=["startup_name", "startup_url"],
        outputs=["sections['financial']", "risk_flags"],
        tools=["get_financial_metrics", "web_search"],
        constraints=[
            "Do not evaluate market positioning or technical architecture.",
            "Do not assess founder backgrounds or team dynamics.",
        ],
        fallback="Declare missing financial data explicitly and lower confidence instead of fabricating figures.",
    ),
    "memo_writer": AgentCard(
        name="Memo Writer",
        role="Investment Memo Drafting Specialist",
        goal=(
            "Synthesize findings from all analysts into a coherent investment "
            "memo with clear recommendations."
        ),
        backstory=(
            "Experienced investment analyst and writer with a track record of "
            "producing high-quality investment memos for venture capital firms."
        ),
        inputs=["sections", "risk_flags", "degraded"],
        outputs=["final_memo"],
        tools=[],
        constraints=[
            "Do not conduct independent research or analysis.",
            "Do not fabricate data or conclusions.",
        ],
        fallback="Draft the memo based on available sections and clearly indicate any gaps in analysis.",
    ),
}

ALL_SECTIONS: tuple[SectionName, ...] = ("market", "tech", "team", "financial")

# 1:1 to defs in tools.py
SECTION_FOCUS: dict[SectionName, str] = {
    "market": "TAM/SAM/SOM, industry tailwinds, go-to-market, and top 3 competitors.",
    "tech": "Architecture, tech stack, IP/moat, scalability, and security risks.",
    "team": "Founders' track record, founder-market fit, leadership, and hiring gaps.",
    "financial": "Funding history, ARR, growth, burn rate, runway, CAC/LTV, and margins.",
}

ANTI_HALLUCINATION_RULE = (
    "Work only with provided context and tool outputs. "
    "Never invent numbers or fabricate data."
)


def render_system_prompt(agent_id: str) -> str:
    """Build the system prompt for an agent from its AgentCard in AGENT_CARDS.

    Raises KeyError if ``agent_id`` is not defined.
    """
    if not agent_id:
        raise ValueError("agent_id cannot be empty")
    card = AGENT_CARDS[agent_id]
    formatted_constraints = "\n".join(f"- {c}" for c in card.constraints)

    return (
        f"You are {card.name}, a {card.role}.\n\n"
        f"Goal: {card.goal}\n\n"
        f"Backstory: {card.backstory}\n\n"
        f"Constraints:\n{formatted_constraints}\n\n"
        f"Fallback: {card.fallback}\n\n"
        f"{ANTI_HALLUCINATION_RULE}"
    )


def build_analyst_task_prompt(
    section: SectionName,
    startup_name: str,
    startup_url: str,
    supervisor_brief: str = "",
) -> str:
    """Build the shared task prompt for a specialist due diligence analyst."""
    # Used as HumanMessage in LangGraph and Task.description in CrewAI:
    brief_block = (
        f"Supervisor Brief: {supervisor_brief}\n\n" if supervisor_brief else ""
    )
    focus = SECTION_FOCUS.get(section, "")
    return (
        f"You are a {section} analyst for {startup_name} ({startup_url}).\n\n"
        f"{brief_block}"
        f"focus on the {focus} section of the due diligence process. \n\n"
        "Your task is to investigate and report on the assigned section. \n\n"
        "Provide a structured summary, key findings, sources and risk flags . \n\n"
        "If you encounter missing data, explicitly note it and lower your confidence score.\n\n "
        f"{ANTI_HALLUCINATION_RULE}"
    )


def build_memo_writer_prompt(
    startup_name: str,
    startup_url: str,
    sections: dict[str, SectionReport],
    completed_sections: list[SectionName],
    risk_flags: list[RiskFlag],
    errors: list[str] | None = None,
) -> str:
    """Build the synthesis prompt for the Memo Writer from consolidated shared state."""
    missing_sections = [s for s in ALL_SECTIONS if s not in completed_sections]
    formatted_sections = (
        "\n\n".join(
            f"### {name.upper()} (status={r.status}, confidence={r.confidence:.2f})\n"
            f"Summary: {r.summary}\n"
            f"Key Findings: {'; '.join(r.key_findings) or 'None'}\n"
            f"Sources: {', '.join(r.sources) or 'None'}"
            for name, r in sections.items()
        )
        or "No sections available."
    )

    formatted_risks = (
        "\n".join(
            f"- [{rf.severity.upper()}] {rf.risk_id} ({rf.category}, by {rf.reported_by}): {rf.description}"
            for rf in risk_flags
        )
        or "None."
    )

    formatted_errors = "\n".join(f"- {err}" for err in (errors or [])) or "None."
    completed_text = ", ".join(completed_sections) if completed_sections else "None"
    missing_text = ", ".join(missing_sections) if missing_sections else "None"

    return (
        f"Draft the Investment Committee Due Diligence Memo for {startup_name} ({startup_url}).\n\n"
        f"Completed sections: {completed_text}\n"
        f"Missing / unavailable sections: {missing_text}\n\n"
        f"## Consolidated Analyst Sections\n{formatted_sections}\n\n"
        f"## Consolidated Risk Flags\n{formatted_risks}\n\n"
        f"## Execution Errors / Notes\n{formatted_errors}\n\n"
        "Required Markdown structure:\n"
        f"- `# Due Diligence — {startup_name}`\n"
        "- `## Executive Summary` (3-5 concise sentences)\n"
        "- One `##` section per completed area (Market, Tech, Team, Financial)\n"
        "- `## Risk Matrix` (prioritized by severity)\n"
        "- `## Data Gaps & Unavailable Sections` (mandatory whenever any section is missing)\n"
        "- `## Investment Recommendation` (Invest / Conditional / Pass with clear rationale)\n\n"
        f"{ANTI_HALLUCINATION_RULE}"
    )
