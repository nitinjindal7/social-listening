"""Social Listening pipeline: filter -> sentiment -> themes -> summaries.

Usage:
    python -m social_listener.pipeline data/raw/comments_sample.csv
"""

import argparse
from pathlib import Path

import pandas as pd

from . import audit, filters, sentiment, summarize, themes


def run(input_csv: str, out_dir: str = "data/output", audit_dir: str = "data/audit"):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    Path(audit_dir).mkdir(parents=True, exist_ok=True)

    print(f"Loading {input_csv} ...")
    df = pd.read_csv(input_csv)
    print(f"  {len(df)} raw comments")

    filters.apply(df)
    kept_n = df["kept"].sum()
    print(f"  Filters kept {kept_n} ({kept_n / len(df) * 100:.1f}%), dropped {len(df) - kept_n}")
    df[df["kept"]].drop(columns=["kept", "filter_reason"]).to_csv(
        out / "filtered_comments.csv", index=False
    )

    kept = df[df["kept"]].copy()
    sentiment.apply(kept)
    themes.apply(kept)
    print(f"  Sentiment: {kept['sentiment'].value_counts().to_dict()}")
    print(f"  Themes: {kept['theme'].value_counts().to_dict()}")

    summarize.sentiment_summary(kept).to_csv(out / "sentiment_summary.csv", index=False)
    summarize.theme_summary(kept).to_csv(out / "theme_summary.csv", index=False)
    summarize.share_of_voice(kept).to_csv(out / "share_of_voice.csv", index=False)
    summarize.top_complaints(kept).to_csv(out / "top_complaints.csv", index=False)
    summarize.top_praise(kept).to_csv(out / "top_praise.csv", index=False)
    summarize.keyword_frequency(kept).to_csv(out / "keyword_frequency.csv", index=False)
    kept.to_csv(out / "scored_comments.csv", index=False)

    audit.export_audit_sample(kept, str(Path(audit_dir) / "audit_sample.csv"))

    print(f"Outputs written to {out}/ and {audit_dir}/")
    print("Next: open the audit CSV, fill manual_label for ~75 rows,")
    print("      then load the summary CSVs into Power BI.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Social listening pipeline")
    parser.add_argument("input_csv", help="CSV with at least a 'text' column")
    parser.add_argument("--out", default="data/output")
    parser.add_argument("--audit-dir", default="data/audit")
    args = parser.parse_args()
    run(args.input_csv, args.out, args.audit_dir)
