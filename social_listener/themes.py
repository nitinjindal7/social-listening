"""Keyword-based theme bucketing into a handful of Voice-of-Customer themes.

Each comment is assigned to the FIRST theme whose keywords match (priority
order matters); unmatched comments land in 'Other'. Counts are what power the
Power BI theme charts.
"""

import re

THEMES = {
    "Pricing": ["price", "pricing", "expensive", "cheap", "cost", "discount", "deal", "value", "worth", "$"],
    "Quality": ["quality", "build", "material", "durable", "cheap plastic", "sturdy", "flimsy", "craftsmanship"],
    "Delivery": ["shipping", "delivery", "arrived", "package", "tracking", "late", "delayed", "courier", "order"],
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


def _contains(text: str, phrase: str) -> bool:
    return phrase.lower() in text.lower()


def theme_for(text: str) -> str:
    """Return the highest-priority matching theme, or 'Other'."""
    tokens = _tokens(text)
    for theme, keywords in THEMES.items():
        if any(_contains(text, kw) or kw in tokens for kw in keywords):
            return theme
    return "Other"


def competitor_for(text: str):
    """Return competitor key mentioned in text, or None."""
    for key, phrases in _COMPETITORS.items():
        if any(_contains(text, p) for p in phrases):
            return key
    return None


def apply(df, text_col: str = "text"):
    """Add 'theme' and 'competitor' columns to df."""
    df["theme"] = df[text_col].fillna("").apply(theme_for)
    df["competitor"] = df[text_col].fillna("").apply(competitor_for)
    return df
