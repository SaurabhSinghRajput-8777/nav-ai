"""Sentiment analysis service using TextBlob."""

from textblob import TextBlob


def analyze_sentiment(text: str) -> dict:
    """Analyze the sentiment of a feedback string.

    Returns:
        dict with 'score' (-1.0 to 1.0) and 'label' (positive/neutral/negative).
    """
    blob = TextBlob(text)
    score = blob.sentiment.polarity

    if score > 0.1:
        label = "positive"
    elif score < -0.1:
        label = "negative"
    else:
        label = "neutral"

    return {"score": round(score, 3), "label": label}
