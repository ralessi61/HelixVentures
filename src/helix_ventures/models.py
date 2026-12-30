"""Models for structured requests and responses in the Helix Ventures due diligence process."""
from typing import Literal

from pydantic import BaseModel, Field, field_validator

SectionName = Literal["market", "tech", "team", "financial"]

class DueDiligenceRequest(BaseModel):
    """Structured request for due diligence on a startup."""
    startup_name: str
    startup_url: str
    framework: Literal["langgraph", "crewai"] = "langgraph"

    @field_validator("startup_name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Ensure the startup name is not empty and truncate to 500 characters."""
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("startup_name cannot be empty")
        return cleaned[:500]

    @field_validator("startup_url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        """Ensure the URL starts with http:// or https://."""
        cleaned = v.strip()
        if not cleaned.startswith(("http://", "https://")):
            raise ValueError("startup_url must start with http:// or https://")
        return cleaned


class ExecutionMetadata(BaseModel):
    """Metadata about the execution of a due diligence request."""
    total_tokens: int = Field(ge=0)
    duration_seconds: float = Field(ge=0.0)
    framework: Literal["langgraph", "crewai"] = "langgraph"
    estimated_cost_usd: float = Field(default=0.0, ge=0.0)
    degraded: bool = False


class DueDiligenceResponse(BaseModel):
    """Response from POST."""
    completed_sections: list[SectionName] = Field(default_factory=list)
    final_memo: str
    execution_metadata: ExecutionMetadata

    @field_validator("final_memo")
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Ensure the final memo is not empty."""
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("final_memo cannot be empty")
        return cleaned    
    

class SectionReport(BaseModel): 
    """Structured report for a specific section of the due diligence process."""
    section: SectionName
    summary: str
    key_findings: list[str] = Field(default_factory=list)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0) #default 0 for failed sections
    sources: list[str]= Field(default_factory=list)
    status: Literal["completed", "fallback", "failed"] = "failed"

    @field_validator("summary")
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Ensure the summary is not empty."""
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("summary cannot be empty")
        return cleaned    


class RiskFlag(BaseModel): 
    """Structured representation of a risk flag identified during due diligence."""
    risk_id: str
    category: SectionName
    severity: Literal["low", "medium", "high"]
    description: str
    reported_by: str

    @field_validator("risk_id")
    @classmethod
    def validate_risk(cls, v: str) -> str:
        """Ensure the risk_id is not empty."""
        cleaned = v.strip().lower()
        if not cleaned:
            raise ValueError("risk_id cannot be empty")
        return cleaned   


    @field_validator("description")
    @classmethod
    def validate_descr(cls, v: str) -> str:
        """Ensure the description is not empty."""
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("description cannot be empty")
        return cleaned   


    @field_validator("reported_by")
    @classmethod
    def validate_reported(cls, v: str) -> str:
        """Ensure the reported_by is not empty."""
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("reported_by cannot be empty")
        return cleaned               