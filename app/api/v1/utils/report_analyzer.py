import google.generativeai as genai
from edgar import Company, set_identity
from app.core.config import settings
import json
from datetime import datetime

# Set the user agent for SEC requests
set_identity("Stock Predictor Pro <contact@stockpredictor.pro>")

def get_latest_filing_text(ticker: str, filing_type: str = "10-K"):
    """
    Fetches the text of the latest filing for a given ticker.
    """
    try:
        company = Company(ticker)
        # Get the latest filing of the specified type
        filings = company.get_filings(form=filing_type)
        if not filings:
            return None, None

        latest_filing = filings.latest()
        if not latest_filing:
            return None, None

        # Debugging: print attributes of the filing object
        print("Attributes of latest_filing object:", dir(latest_filing))

        # The .text() method provides cleaned, readable text
        # Let's try to get the filing date from a different attribute, e.g. 'filing_date'
        filing_date = getattr(latest_filing, 'filing_date', 'N/A')

        return latest_filing.text(), filing_date

    except Exception as e:
        print(f"An error occurred while fetching filing for {ticker}: {e}")
        return None, None

def analyze_report_with_gemini(report_text: str):
    """
    Analyzes the text of a 10-K/10-Q report using Gemini API.
    """
    if not report_text:
        return {"summary": "No text provided.", "risks": [], "opportunities": [], "sentiment": "N/A"}

    # Truncate the text to avoid exceeding Gemini's token limit
    max_chars = 15000
    truncated_text = report_text[:max_chars]

    try:
        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-1.5-flash')

        prompt = f"""
        Analyze the following text from a company's financial report (10-K or 10-Q).
        Based on the text, provide a brief summary, identify key risks and opportunities for investors,
        and determine the overall sentiment (Bullish, Bearish, or Neutral).

        Provide your answer in a JSON format with four keys: "summary" (string), "risks" (a list of strings),
        "opportunities" (a list of strings), and "sentiment" (string).

        Report Text:
        ---
        {truncated_text}
        ---

        JSON Response:
        """

        response = model.generate_content(prompt)
        cleaned_text = response.text.strip().replace("```json", "").replace("```", "").strip()
        result = json.loads(cleaned_text)
        return result

    except Exception as e:
        print(f"An error occurred during report analysis: {e}")
        return {
            "summary": "Could not analyze the report due to an error.",
            "risks": [],
            "opportunities": [],
            "sentiment": "Unknown",
            "error_details": str(e)
        }

if __name__ == "__main__":
    # Example usage
    sample_ticker = "AAPL"
    print(f"Fetching latest 10-K for {sample_ticker}...")
    report_text, filed_at = get_latest_filing_text(sample_ticker)

    if report_text:
        print(f"Report filed on: {filed_at}")
        print("Analyzing report with Gemini...")
        analysis = analyze_report_with_gemini(report_text)
        print(json.dumps(analysis, indent=2))
    else:
        print(f"Could not fetch 10-K for {sample_ticker}")
