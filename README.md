# Data Quality & SLA Monitoring Analysis

A data-quality and SLA-monitoring analysis built on a high-volume document review dataset, modeled on real BPO document-QC operations (mortgage, legal, financial, healthcare, and insurance record types). Built to practice and demonstrate the full analytics workflow: SQL, Python/Pandas, and Excel, applied to root-cause analysis and KPI reporting.

**⚠️ Data note:** All data in this project is synthetically generated (`generate_data.py`, seeded for reproducibility). It does not contain or derive from any real employer's records — it's built to mirror the *shape* of real document-QC operations for practice and portfolio purposes only.

## Dataset

- **47,053 document review records** across 107 business days (Jan–May 2026), 8 reviewers, 5 document types
- Fields: document type, reviewer, region, processing time, SLA target, pass/fail status, error type
- Files: `reviews.csv` (fact table), `reviewers.csv` (dimension table)

## Tools & techniques

| Tool | What it's used for |
|---|---|
| **SQL** (`analysis.sql`, SQLite) | Joins, `GROUP BY`/`HAVING`, CTEs, window functions (`LAG`, `RANK`), correlated subqueries |
| **Python / Pandas** (`analysis.py`) | Data generation, KPI aggregation, root-cause breakdowns, chart generation (Matplotlib) |
| **Excel** (`Data_Quality_KPI_Dashboard.xlsx`) | Live-formula KPI dashboard (`COUNTIFS`/`SUMIFS`/`AVERAGEIFS`) over a 3,000-record sample |

## Key findings

1. **Overall accuracy: 94.9%**, against a 95% internal benchmark — in line with sustained QC performance.
2. **Healthcare and Insurance documents carry the highest error rates** (7.3% and 5.9% vs. 3.8–4.9% for Mortgage/Legal/Financial) — the two most complex document types are the biggest lever for quality improvement.
3. **One reviewer (R06, 9 months' tenure) has a meaningfully higher error rate (8.3%)** than the team average (4.9%) — a JOIN + HAVING query flags this automatically, pointing to a concrete coaching opportunity rather than a vague "watch error rates" recommendation.
4. **SLA compliance sits around 70%** even though accuracy is healthy — processing time, not quality, is the bigger operational bottleneck, and the two metrics needed to be tracked separately to see that.
5. **Missing Field and Data Mismatch account for ~55% of all errors** — a root-cause breakdown (via a nested subquery isolating the worst-performing document type) that turns "we have errors" into "here's the specific failure mode to fix first."

## How each piece was used together

The SQL layer answers the "what's true right now" questions at the database level (rankings, trends, joins across reviewer and review data). The Pandas layer reproduces and extends that analysis in a form suited to charting and further exploration. The Excel dashboard turns the same KPIs into a live, recalculating view — built with formulas referencing raw rows (not pasted-in numbers), so it updates automatically if the underlying data changes, the same way a real operations tracker would need to.

## Files

- `generate_data.py` — synthetic dataset generator
- `reviews.csv`, `reviewers.csv` — the dataset
- `analysis.sql`, `run_sql_analysis.py`, `sql_results.md` — SQL analysis and its output
- `analysis.py` — Pandas analysis and chart generation
- `chart_error_rate_by_type.png`, `chart_monthly_trend.png` — output charts
- `Data_Quality_KPI_Dashboard.xlsx` — Excel KPI dashboard (live formulas)
