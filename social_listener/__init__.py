"""Social Listening: Boolean filters, sentiment scoring, and theme bucketing.

Pipeline:
  raw comments CSV -> boolean filter rules -> VADER sentiment -> theme buckets
  -> Power BI-ready summary CSVs
"""
