from pydantic import BaseModel
from typing import Optional, List
from datetime import date

class ReportAnalysis(BaseModel):
    ticker: str
    report_type: str
    filed_at: date
    summary: str
    risks: List[str]
    opportunities: List[str]
    sentiment: str # e.g., "Bullish", "Bearish", "Neutral"
    error: Optional[str] = None
