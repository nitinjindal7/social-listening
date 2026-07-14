"""Keyword-based theme bucketing."""

import re

THEMES = {
    "Pricing": ["price", "pricing", "expensive", "cheap", "cost", "discount", "deal", "value", "worth"],
    "Quality": ["quality", "build", "material", "durable", "sturdy"],
    "Delivery": ["shipping", "delivery", "arrived", "package", "tracking", "late", "delayed", "order"],
    "Support": ["support", "customer service", "refund", "warranty", "response", "help", "ticket"],
}

_WORD_RE = re.compile(r"[a-z0-9']+")


def _tokens(text: str) -> set[str]:
    return set(_WORD_RE.findall(text.lower()))


def theme_for(text: str) -> str:
    tokens = _tokens(text)
    for theme, keywords in THEMES.items():
        if any(kw in tokens or kw in text.lower() for kw in keywords):
            return theme
    return "Other"


def apply(df, text_col: str = "text"):
    df["theme"] = df[text_col].fillna("").apply(theme_for)
    return df
