"""Keyword-based theme bucketing."""

import re

THEMES = {
    "Pricing": ["price", "pricing", "expensive", "cheap", "cost", "discount", "deal", "value", "worth"],
    "Quality": ["quality", "build", "material", "durable", "sturdy"],
    "Delivery": ["shipping", "delivery", "arrived", "package", "tracking", "late", "delayed", "order"],
    "Support": ["support", "customer service", "refund", "warranty", "response", "help", "ticket", "agent", "chat"],
    "Battery": ["battery", "charging", "charge", "drain", "power bank"],
    "Sound": ["sound", "audio", "bass", "treble", "noise cancelling", "mic", "microphone", "call quality"],
    "Connectivity": ["bluetooth", "pairing", "connect", "connection", "app", "firmware", "lag", "drop"],
}

_COMPETITORS = {
    "competitor_apple": ["airpods", "apple", "iphone"],
    "competitor_sony": ["sony", "wh-1000", "wf-1000"],
    "competitor_bose": ["bose", "quietcomfort"],
    "competitor_samsung": ["galaxy buds", "samsung buds"],
    "competitor_jbl": ["jbl"],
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


def _contains(text: str, phrase: str) -> bool:
    return phrase.lower() in text.lower()


def competitor_for(text: str):
    for key, phrases in _COMPETITORS.items():
        if any(_contains(text, p) for p in phrases):
            return key
    return None


def apply(df, text_col: str = "text"):
    df["theme"] = df[text_col].fillna("").apply(theme_for)
    df["competitor"] = df[text_col].fillna("").apply(competitor_for)
    return df
