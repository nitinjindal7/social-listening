"""Boolean-style filter rules to isolate relevant comments."""

import re

RELEVANCE_RULES = [
    ("product_mentions", ["aurora", "aurorabuds", "headphone", "earbuds", "battery", "charging"], []),
    ("feature_pain_points", ["sound", "noise", "mic", "bluetooth", "connect", "app", "firmware"], []),
    ("purchase_intent", ["buy", "price", "shipping", "delivery", "order", "refund", "warranty", "support"], []),
]

SPAM_RULES = [
    ("giveaways_and_ads", ["giveaway", "free airpods", "promo code", "discount code", "link in bio"], []),
    ("crypto_scam", ["crypto", "bitcoin", "forex", "investment", "dm me", "whatsapp"], []),
    ("bot_gibberish", ["check my channel", "subscribe for more", "follow me"], []),
]

_WORD_RE = re.compile(r"[a-z0-9']+")


def _tokens(text: str) -> set[str]:
    return set(_WORD_RE.findall(text.lower()))


def _matches(text_tokens: set[str], phrases: list[str]) -> bool:
    return any(phrase in text_tokens for phrase in phrases)


def evaluate(text: str) -> dict:
    tokens = _tokens(text)
    matched_spam = next(
        (name for name, inc, _ in SPAM_RULES if _matches(tokens, inc)),
        None,
    )
    if matched_spam:
        return {"kept": False, "reason": f"spam:{matched_spam}"}
    matched = next(
        (name for name, inc, _ in RELEVANCE_RULES if _matches(tokens, inc)),
        None,
    )
    return {"kept": matched is not None, "reason": f"relevant:{matched}" if matched else "off_topic"}


def apply(df, text_col: str = "text"):
    results = df[text_col].fillna("").apply(evaluate)
    df["kept"] = results.apply(lambda r: r["kept"])
    df["filter_reason"] = results.apply(lambda r: r["reason"])
    return df
