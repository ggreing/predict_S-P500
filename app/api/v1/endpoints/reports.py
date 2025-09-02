from fastapi import APIRouter, HTTPException
from app.api.v1.utils.report_analyzer import get_latest_filing_text, analyze_report_with_gemini
from app.api.v1.schemas.report import ReportAnalysis
from datetime import datetime

router = APIRouter()

@router.get("/{ticker}/analyze", response_model=ReportAnalysis)
def analyze_latest_report(ticker: str, report_type: str = "10-K"):
    """
    Fetches and analyzes the latest 10-K or 10-Q report for a given stock ticker.
    """
    if report_type not in ["10-K", "10-Q"]:
        raise HTTPException(status_code=400, detail="Invalid report type. Must be '10-K' or '10-Q'.")

    report_text, filed_at_str = get_latest_filing_text(ticker, filing_type=report_type)

    if not report_text:
        return ReportAnalysis(
            ticker=ticker,
            report_type=report_type,
            filed_at=datetime.now().date(),
            summary="",
            risks=[],
            opportunities=[],
            sentiment="Unknown",
            error=f"Could not find a recent {report_type} for {ticker}."
        )

    analysis = analyze_report_with_gemini(report_text)

    # Ensure filed_at is a date object
    try:
        filed_at_date = datetime.strptime(filed_at_str, '%Y-%m-%d').date()
    except (ValueError, TypeError):
        filed_at_date = datetime.now().date()

    return ReportAnalysis(
        ticker=ticker,
        report_type=report_type,
        filed_at=filed_at_date,
        summary=analysis.get("summary", ""),
        risks=analysis.get("risks", []),
        opportunities=analysis.get("opportunities", []),
        sentiment=analysis.get("sentiment", "Unknown"),
        error=analysis.get("error_details")
    )
