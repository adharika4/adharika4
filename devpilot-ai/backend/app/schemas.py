from pydantic import BaseModel, Field, HttpUrl
from typing import Optional

class AnalyzeRequest(BaseModel):
    repo_url: str = Field(..., min_length=1, max_length=500)
    issue: str = Field(..., min_length=12, max_length=4000)

class FileFinding(BaseModel):
    path: str
    reason: str
    confidence: str = "medium"

class AnalysisReport(BaseModel):
    analysis_id: str
    repository: str
    issue: str
    summary: str
    assumptions: list[str]
    relevant_files: list[FileFinding]
    implementation_steps: list[str]
    risks: list[str]
    acceptance_criteria: list[str]
    test_plan: list[str]
    critic_feedback: list[str]
    validation_status: str
    mode: str
