"""Social Listening pipeline: filter -> sentiment -> themes -> summaries."""

import sys

import pandas as pd

from . import filters, sentiment, summarize, themes


def run(input_csv: str, out_dir: str = "data/output"):
    df = pd.read_csv(input_csv)
    print(f"Loaded {len(df)} comments")

    filters.apply(df)
    kept = df[df["kept"]].copy()
    print(f"Kept {len(kept)} after filters")

    sentiment.apply(kept)
    themes.apply(kept)
    print(kept["sentiment"].value_counts().to_dict())
    print(kept["theme"].value_counts().to_dict())

    import pathlib
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    kept.to_csv(out / "scored_comments.csv", index=False)
    summarize.sentiment_summary(kept).to_csv(out / "sentiment_summary.csv", index=False)
    summarize.theme_summary(kept).to_csv(out / "theme_summary.csv", index=False)
    summarize.share_of_voice(kept).to_csv(out / "share_of_voice.csv", index=False)
    summarize.top_complaints(kept).to_csv(out / "top_complaints.csv", index=False)
    summarize.top_praise(kept).to_csv(out / "top_praise.csv", index=False)
    summarize.keyword_frequency(kept).to_csv(out / "keyword_frequency.csv", index=False)
    df[df["kept"]].drop(columns=["kept", "filter_reason"]).to_csv(
        out / "filtered_comments.csv", index=False
    )
    print(f"Outputs written to {out}/")


if __name__ == "__main__":
    run(sys.argv[1])
