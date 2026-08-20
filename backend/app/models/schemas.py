from pydantic import BaseModel, Field # type: ignore
from typing import Optional


class AnalyzeRequest(BaseModel):
    project_path: str
    agents: list[str] = Field(default_factory=lambda: ["project_analyzer","security_analyzer"])
    ollama_model: str | None = None


class SecurityFinding(BaseModel):
    severity: str
    category: str
    file: str
    line: int | None = None
    description: str


class SecuritySummary(BaseModel):
    risk_level: str
    counts: dict[str, int]
    files_scanned: int
    truncated: bool
    findings: list[SecurityFinding]
    report_markdown: str


class AnalyzeResponse(BaseModel):
    project_name: str
    root_path: str
    generated_at: str
    stats: dict
    technologies: dict
    navigation: dict
    security: SecuritySummary
    report_markdown: str
    report_file: str


class HealthResponse(BaseModel):
    ollama_available: bool
    ollama_host: str
    ollama_model: str