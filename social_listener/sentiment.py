"""VADER-based sentiment scoring with positive / neutral / negative labels."""

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

_analyzer = SentimentIntensityAnalyzer()

# Thresholds tuned for short social comments.
POSITIVE_THRESHOLD = 0.10
NEGATIVE_THRESHOLD = -0.10


def score(text: str) -> dict:
    """Return compound score and a label for a single text."""
    scores = _analyzer.polarity_scores(text or "")
    compound = scores["compound"]
    if compound >= POSITIVE_THRESHOLD:
        label = "positive"
    elif compound <= NEGATIVE_THRESHOLD:
        label = "negative"
    else:
        label = "neutral"
    return {"compound": compound, "sentiment": label}


def apply(df, text_col: str = "text"):
    """Add 'compound' and 'sentiment' columns to df."""
    results = df[text_col].fillna("").apply(score)
    df["compound"] = results.apply(lambda r: r["compound"])
    df["sentiment"] = results.apply(lambda r: r["sentiment"])
    return df
