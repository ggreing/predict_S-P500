import google.generativeai as genai
from app.core.config import settings
import json

def analyze_news_sentiment(headline: str):
    """
    Analyzes the sentiment of a news headline using the Gemini API to determine a "fear level".
    """
    if not headline:
        return {"fear_level": 0, "reasoning": "No headline provided."}

    try:
        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-1.5-flash') # Using flash for speed

        prompt = f"""
        Analyze the following stock market news headline and determine its "fear level" for an investor.
        The fear level should be an integer between 1 (very low fear, very positive news) and 10 (extreme fear, very negative news).
        Provide your answer in a JSON format with two keys: "fear_level" (int) and "reasoning" (a brief explanation).

        Headline: "{headline}"

        JSON Response:
        """

        response = model.generate_content(prompt)

        # The response text might contain markdown for JSON, so we need to clean it.
        cleaned_text = response.text.strip().replace("```json", "").replace("```", "").strip()

        # Parse the JSON string
        result = json.loads(cleaned_text)
        return result

    except Exception as e:
        print(f"An error occurred during sentiment analysis: {e}")
        # Fallback in case of API error
        return {"fear_level": 5, "reasoning": f"Could not analyze sentiment due to an error: {e}"}

if __name__ == "__main__":
    # Example usage
    sample_headline_positive = "Apple stock soars to new all-time high on strong iPhone sales"
    sample_headline_negative = "Apple shares plunge after missing earnings expectations and warning of supply chain issues"

    print(f"Analyzing positive headline: '{sample_headline_positive}'")
    positive_sentiment = analyze_news_sentiment(sample_headline_positive)
    print(json.dumps(positive_sentiment, indent=2))

    print(f"\nAnalyzing negative headline: '{sample_headline_negative}'")
    negative_sentiment = analyze_news_sentiment(sample_headline_negative)
    print(json.dumps(negative_sentiment, indent=2))
