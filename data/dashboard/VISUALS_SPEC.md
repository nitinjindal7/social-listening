# Power BI Voice-of-Customer Dashboard — Build Spec

Import every CSV in this folder via **Get Data → Text/CSV**. Power BI will
auto-detect relationships on `theme`, `source`, and `date`; verify them in
Model view. Suggested model:

- `fact_comments` (1) → `dim_theme` (many) on `theme`
- `fact_comments` (1) → `dim_source` (many) on `source`
- `fact_comments` (1) → `dim_date` (many) on `date` (set as Date table)
- `summary_*` tables can be used standalone (no relationships needed)

## DAX measures (create in fact_comments)

```dax
Total Comments = COUNTROWS(fact_comments)

Positive % =
DIVIDE(
    CALCULATE(COUNTROWS(fact_comments), fact_comments[sentiment] = "positive"),
    COUNTROWS(fact_comments)
)

Negative % =
DIVIDE(
    CALCULATE(COUNTROWS(fact_comments), fact_comments[sentiment] = "negative"),
    COUNTROWS(fact_comments)
)

Avg Sentiment Score = AVERAGE(fact_comments[compound])

Comments per Theme = COUNTROWS(fact_comments)   -- use with dim_theme[theme] slicer
```

## Page 1 — Executive Overview

| Visual | Table / Fields |
|---|---|
| Card | `Total Comments`, `Positive %`, `Negative %` |
| Donut chart | `fact_comments[sentiment]` + `Total Comments` |
| Line chart | `dim_date[month_name]` (X) + `Total Comments` (Y), line per `sentiment` |
| Slicers | `dim_source[source]`, `dim_theme[theme]`, date range on `dim_date` |

## Page 2 — Theme Deep-Dive

| Visual | Fields |
|---|---|
| Bar chart | `dim_theme[theme]` vs `Total Comments`, sorted desc; color by `sentiment` (stacked) |
| Table | `summary_theme_summary`: theme, comments, negative_pct — conditional red fill on `negative_pct > 40` |
| Bar chart | `summary_top_complaints`: `term` (Y) vs `count` (X), `theme` slicer |
| Bar chart | `summary_top_praise`: same shape, positive terms |

## Page 3 — Share of Voice & Keywords

| Visual | Fields |
|---|---|
| Treemap / bar | `summary_share_of_voice`: `brand` vs `share_of_voice_pct` |
| Word cloud / bar | `summary_keyword_frequency`: `keyword` vs `count` (top 25) |
| Table | `fact_comments` filtered `competitor <> blank` — drill into raw mentions |

## Tips

- Set `sentiment` column colors: positive = green, neutral = gray, negative = red
  (Format → Data colors).
- Add a bookmark/button filter for "negative comments only" to jump from the
  theme chart to the complaint table.
- `text` column is in the fact table — enable "Q&A" or use it in tooltips.
