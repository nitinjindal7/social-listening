"""Build Power BI-ready summary tables from filtered comments."""

import re
from collections import Counter

import pandas as pd

_WORD_RE = re.compile(r"[a-z0-9']+")
_STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "is", "are", "was", "were", "be",
    "to", "of", "in", "on", "for", "with", "at", "by", "it", "its", "this",
    "that", "these", "those", "i", "you", "we", "they", "he", "she", "my",
    "your", "our", "their", "me", "him", "her", "us", "them", "as", "so",
    "if", "then", "than", "just", "not", "no", "yes", "do", "does", "did",
    "have", "has", "had", "will", "would", "can", "could", "should", "very",
    "really", "got", "get", "im", "ive", "dont", "cant", "thats",
    "what", "when", "where", "who", "how", "why", "all", "any", "some",
    "one", "two", "also", "there", "here", "up", "out", "about", "into",
    "from", "over", "after", "before", "too", "still", "much", "more",
    "like", "even", "only", "now", "way", "thing", "things", "lot", "lots",
    "people", "video", "comment", "channel", "watch", "listening", "thanks",
    "thank", "please", "hi", "hello", "hey", "oh", "yeah", "yep", "nope",
}

_LABELS = ["positive", "neutral", "negative"]


def _top_terms(texts, per_bucket: int = 10) -> "pd.DataFrame":
    """Top unigrams+bigrams across a set of comment texts."""
    words = Counter()
    for text in texts:
        tokens = [
            t for t in _WORD_RE.findall(text.lower())
            if t not in _STOPWORDS and len(t) > 2
        ]
        words.update(tokens)
        words.update(" ".join(tokens[i:i + 2]) for i in range(len(tokens) - 1))
    return pd.DataFrame(words.most_common(per_bucket), columns=["term", "count"])


def sentiment_summary(kept: pd.DataFrame) -> pd.DataFrame:
    """Sentiment counts overall and per theme."""
    total = len(kept)
    rows = []

    overall = kept["sentiment"].value_counts().reindex(_LABELS, fill_value=0)
    for label, count in overall.items():
        rows.append({
            "theme": "ALL", "sentiment": label, "count": int(count),
            "share_pct": round(int(count) / total * 100, 1) if total else 0.0,
        })

    for theme, grp in kept.groupby("theme"):
        counts = grp["sentiment"].value_counts().reindex(_LABELS, fill_value=0)
        for label, count in counts.items():
            rows.append({
                "theme": theme, "sentiment": label, "count": int(count),
                "share_pct": round(int(count) / len(grp) * 100, 1),
            })

    return pd.DataFrame(rows).sort_values(["theme", "sentiment"])


def theme_summary(kept: pd.DataFrame) -> pd.DataFrame:
    """Comment volume and sentiment mix per theme."""
    rows = []
    for theme, grp in kept.groupby("theme"):
        counts = grp["sentiment"].value_counts()
        total = len(grp)
        rows.append({
            "theme": theme,
            "comments": total,
            "positive": int(counts.get("positive", 0)),
            "neutral": int(counts.get("neutral", 0)),
            "negative": int(counts.get("negative", 0)),
            "negative_pct": round(counts.get("negative", 0) / total * 100, 1) if total else 0.0,
        })
    return pd.DataFrame(rows).sort_values("comments", ascending=False)


def share_of_voice(kept: pd.DataFrame) -> pd.DataFrame:
    """Focal product vs competitor mentions -> Share of Voice table."""
    rows = [{"brand": "Focal Product (AuroraBuds)", "mentions": len(kept)}]
    name_map = {
        "competitor_apple": "Apple / AirPods",
        "competitor_sony": "Sony",
        "competitor_bose": "Bose",
        "competitor_samsung": "Samsung Galaxy Buds",
        "competitor_jbl": "JBL",
    }
    for key, n in kept["competitor"].value_counts().items():
        if key and key != "":
            rows.append({"brand": name_map.get(key, key), "mentions": int(n)})
    df = pd.DataFrame(rows)
    df["share_of_voice_pct"] = (df["mentions"] / df["mentions"].sum() * 100).round(1)
    return df.sort_values("mentions", ascending=False)


def _complaint_terms(kept: pd.DataFrame) -> pd.DataFrame:
    """Top terms inside negative comments per theme."""
    neg = kept[kept["sentiment"] == "negative"]
    frames = []
    for theme, grp in neg.groupby("theme"):
        terms = _top_terms(grp["text"], per_bucket=15)
        terms.insert(0, "theme", theme)
        frames.append(terms)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=["theme", "term", "count"])


def _praise_terms(kept: pd.DataFrame) -> pd.DataFrame:
    """Top terms inside positive comments per theme."""
    pos = kept[kept["sentiment"] == "positive"]
    frames = []
    for theme, grp in pos.groupby("theme"):
        terms = _top_terms(grp["text"], per_bucket=15)
        terms.insert(0, "theme", theme)
        frames.append(terms)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=["theme", "term", "count"])


def top_complaints(kept: pd.DataFrame) -> pd.DataFrame:
    return _complaint_terms(kept)


def top_praise(kept: pd.DataFrame) -> pd.DataFrame:
    return _praise_terms(kept)


def keyword_frequency(kept: pd.DataFrame, n: int = 50) -> pd.DataFrame:
    """Top unigrams across all kept comments (keyword monitor view)."""
    words = Counter()
    for text in kept["text"]:
        tokens = [
            t for t in _WORD_RE.findall(text.lower())
            if t not in _STOPWORDS and len(t) > 2
        ]
        words.update(tokens)
    return pd.DataFrame(words.most_common(n), columns=["keyword", "count"])
