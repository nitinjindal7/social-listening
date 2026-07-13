# Social Listening — YouTube / Reddit / Review Comment Monitor

Lightweight sentiment + keyword monitoring for exported social comments.
VADER sentiment, Boolean filters, Power BI dashboards. No transformers.

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Usage

```bash
.venv/bin/python -m social_listener.pipeline data/raw/comments_sample.csv
```

Outputs land in `data/output/`.

## Outputs

- `scored_comments.csv` — every comment with sentiment, theme, competitor
- `sentiment_summary.csv` — pos/neu/neg counts overall and per theme
- `theme_summary.csv` — volume + sentiment mix per theme
- `share_of_voice.csv` — focal product vs competitors

## Manual audit

`data/audit/audit_sample.csv` contains ~75 random rows with a blank
`manual_label` column. Fill it in to spot-check VADER accuracy.
