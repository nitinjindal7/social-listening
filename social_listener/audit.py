"""Export a random sample of scored comments for manual accuracy audit.

Pick ~50-100 rows, eyeball the VADER label vs your own judgement, and count
mismatches to estimate real-world precision before trusting the dashboards.
"""

import pandas as pd


def export_audit_sample(df: pd.DataFrame, out_path: str, n: int = 75, seed: int = 42) -> pd.DataFrame:
    sample = (
        df.sample(n=min(n, len(df)), random_state=seed)
        [["source", "author", "text", "sentiment", "compound", "theme"]]
    )
    sample["manual_label"] = ""  # fill in: positive / neutral / negative
    sample.to_csv(out_path, index=False)
    return sample
