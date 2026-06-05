"""Generate realistic sample comment data so the pipeline runs end-to-end.

Simulates a mixed export: YouTube comments, Reddit comments, and product
reviews about a fictional 'AuroraBuds' product, including spam and off-topic
noise that the filters should catch.
"""

import random
import uuid
from datetime import datetime, timedelta

import pandas as pd

BRAND = "AuroraBuds"

_POSITIVE = [
    "Love my {brand} earbuds, the sound quality is amazing for the price",
    "Battery life is incredible, I charge them once a week",
    "Finally earbuds that actually fit my ears, super comfortable",
    "The noise cancelling is way better than my old pair",
    "Great customer support, they replaced my broken unit in 2 days",
    "Worth every penny, best purchase this year",
    "Crystal clear calls, people say they can't tell I'm on earbuds",
    "Fast shipping and the packaging was really nice",
    "Firmware update fixed all the connectivity issues, thank you",
    "Compared to AirPods these are half the price and sound just as good",
]

_NEGATIVE = [
    "Battery drains so fast, died after 2 hours of use",
    "Terrible customer support, waited a week for a response",
    "One bud stopped charging after a month, very disappointed",
    "Too expensive for what you get, my Sony pair sounds better",
    "Pairing with my phone is a nightmare, keeps dropping",
    "Shipping took 3 weeks and the box was crushed",
    "Mic quality is awful, everyone says I sound muffled",
    "App crashes constantly, can't change the EQ settings",
    "Build quality feels cheap, the plastic creaks",
    "Refund request ignored, worst experience ever",
]

_NEUTRAL = [
    "Anyone else notice the bass is a bit heavy?",
    "Just got mine yesterday, waiting to try them out",
    "Has anyone tried the newer firmware version?",
    "Unboxing video was great, now I need to decide",
    "Are these waterproof? Planning to use them at the gym",
    "Similar to the review I saw last week",
    "Ordered two pairs, one for my brother",
    "How long does the warranty last?",
]

_SPAM = [
    "FREE giveaway! Click link in bio for free AirPods",
    "Check my channel for the best deals on earbuds",
    "Invest in crypto now, guaranteed 10x returns, DM me on whatsapp",
    "Subscribe for more tech reviews and promo codes",
    "Win a free {brand} headset - enter now!",
    "Forex trading signals, DM for details",
]

_OFFTOPIC = [
    "Nice video, keep up the good work",
    "What's your favorite color?",
    "First time watching this channel",
    "lol that was funny",
    "Who else is here from the recommendation?",
    "This channel is blowing up, congrats",
    "Not really my thing but enjoyed it anyway",
    "The lighting in this video is great",
]

_TEMPLATES = {
    "youtube": _POSITIVE * 4 + _NEGATIVE * 4 + _NEUTRAL * 3,
    "reddit": _POSITIVE * 3 + _NEGATIVE * 3 + _NEUTRAL * 3 + _OFFTOPIC,
    "review": _POSITIVE * 5 + _NEGATIVE * 5 + _NEUTRAL * 2,
}

_SPAM_P = 0.08
_OFFTOPIC_P = 0.10


def generate(n: int = 3000, out_path: str = "data/raw/comments_sample.csv", seed: int = 7) -> pd.DataFrame:
    rng = random.Random(seed)
    sources = ["youtube"] * 6 + ["reddit"] * 3 + ["review"] * 1
    rows = []
    base_time = datetime(2025, 11, 1)

    for i in range(n):
        source = rng.choice(sources)
        roll = rng.random()
        if roll < _SPAM_P:
            text = rng.choice(_SPAM).format(brand=BRAND)
        elif roll < _SPAM_P + _OFFTOPIC_P:
            text = rng.choice(_OFFTOPIC)
        else:
            text = rng.choice(_TEMPLATES[source])
            # sprinkle in competitor mentions
            if rng.random() < 0.15:
                comp = rng.choice(["AirPods", "Sony WH-1000XM5", "Bose QuietComfort", "Galaxy Buds", "JBL Tune"])
                text += f" — way better than my old {comp}"

        rows.append({
            "comment_id": uuid.uuid4().hex[:12],
            "source": source,
            "author": f"user_{rng.randint(1000, 99999)}",
            "timestamp": base_time + timedelta(days=rng.randint(0, 50), hours=rng.randint(0, 23)),
            "text": text,
        })

    df = pd.DataFrame(rows).sort_values("timestamp").reset_index(drop=True)
    df.to_csv(out_path, index=False)
    print(f"Wrote {len(df)} sample comments to {out_path}")
    return df


if __name__ == "__main__":
    generate()
