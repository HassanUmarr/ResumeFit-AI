from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class AnalyzeRequest(BaseModel):
    resumeText: str = Field(..., min_length=1)
    field: str = Field(..., min_length=1)

class ATSIssue(BaseModel):
    severity: str  # "low" | "medium" | "high"
    message: str

class AnalyzeResponse(BaseModel):
    field: str
    overallScore: int
    subscores: Dict[str, int]
    matchedSkills: List[str]
    missingSkills: List[str]
    atsIssues: List[ATSIssue]
    highlights: List[str]
    suggestions: List[str]
    debug: Optional[Dict[str, Any]] = None
