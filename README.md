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
