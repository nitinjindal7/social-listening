"""Export Power BI-ready dashboard tables (star-ish schema) from scored comments.

Produces data/dashboard/ with:
  fact_comments.csv   - one row per kept comment (measures live here)
  dim_date.csv        - date dimension for time-series visuals
  dim_theme.csv       - theme lookup
  dim_source.csv      - source lookup (youtube / reddit / review)
  summary_*.csv       - pre-aggregated tables for simple visuals
"""

from pathlib import Path

import pandas as pd


def run(scored_csv: str = "data/output/scored_comments.csv",
        dashboard_dir: str = "data/dashboard") -> None:
    out = Path(dashboard_dir)
    out.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(scored_csv, parse_dates=["timestamp"])

    # Fact table: slim, analysis-ready columns.
    fact = df[["comment_id", "source", "timestamp", "text", "sentiment",
               "compound", "theme", "competitor", "filter_reason"]].copy()
    fact["date"] = fact["timestamp"].dt.date
    fact["month"] = fact["timestamp"].dt.to_period("M").astype(str)
    fact["is_negative"] = (fact["sentiment"] == "negative").astype(int)
    fact["is_positive"] = (fact["sentiment"] == "positive").astype(int)
    fact.to_csv(out / "fact_comments.csv", index=False)

    # Date dimension.
    dates = pd.DataFrame({"date": sorted(fact["date"].unique())})
    dates["date"] = pd.to_datetime(dates["date"])
    dates["year"] = dates["date"].dt.year
    dates["month"] = dates["date"].dt.month
    dates["month_name"] = dates["date"].dt.strftime("%b %Y")
    dates["day_of_week"] = dates["date"].dt.day_name()
    dates.to_csv(out / "dim_date.csv", index=False)

    # Theme dimension.
    themes = pd.DataFrame({"theme": sorted(fact["theme"].unique())})
    themes["theme_id"] = range(1, len(themes) + 1)
    themes.to_csv(out / "dim_theme.csv", index=False)

    # Source dimension.
    sources = pd.DataFrame({"source": sorted(fact["source"].unique())})
    sources["source_id"] = range(1, len(sources) + 1)
    sources.to_csv(out / "dim_source.csv", index=False)

    # Copy pre-aggregated summaries for drag-and-drop visuals.
    for name in ["sentiment_summary", "theme_summary", "share_of_voice",
                 "top_complaints", "top_praise", "keyword_frequency"]:
        src = Path("data/output") / f"{name}.csv"
        if src.exists():
            pd.read_csv(src).to_csv(out / f"summary_{name}.csv", index=False)

    print(f"Dashboard tables written to {out}/")
    for f in sorted(out.glob("*.csv")):
        print(f"  {f.name}: {len(pd.read_csv(f))} rows")


if __name__ == "__main__":
    run()
