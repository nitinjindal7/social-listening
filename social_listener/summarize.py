"""Build summary tables from filtered comments."""

import pandas as pd

_LABELS = ["positive", "neutral", "negative"]


def sentiment_summary(kept: pd.DataFrame) -> pd.DataFrame:
    total = len(kept)
    rows = []
    for theme, grp in kept.groupby("theme"):
        counts = grp["sentiment"].value_counts().reindex(_LABELS, fill_value=0)
        for label, count in counts.items():
            rows.append({
                "theme": theme, "sentiment": label, "count": int(count),
                "share_pct": round(int(count) / len(grp) * 100, 1),
            })
    return pd.DataFrame(rows)


def theme_summary(kept: pd.DataFrame) -> pd.DataFrame:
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
