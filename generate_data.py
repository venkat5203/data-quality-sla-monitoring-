"""
Synthetic dataset generator for the Data Quality & SLA Monitoring project.

IMPORTANT: This data is entirely synthetic. It does not contain, reference,
or derive from any real employer's records. It is built to realistically
mirror the SHAPE of high-volume document QC work (document types, error
categories, SLA structure) described in the resume, for portfolio/practice
purposes only.
"""
import numpy as np
import pandas as pd
from datetime import date, timedelta

rng = np.random.default_rng(42)

# ---- Reference data -------------------------------------------------
DOC_TYPES = ["Mortgage", "Legal", "Financial", "Healthcare", "Insurance"]
SLA_TARGET_MIN = {"Mortgage": 15, "Legal": 20, "Financial": 12, "Healthcare": 18, "Insurance": 14}
BASE_ERROR_RATE = {"Mortgage": 0.045, "Legal": 0.050, "Financial": 0.040, "Healthcare": 0.075, "Insurance": 0.065}
REGIONS = ["North", "South", "East", "West"]
ERROR_TYPES = ["Missing Field", "Data Mismatch", "Incomplete Document", "Rule Violation", "Formatting Error"]
ERROR_TYPE_WEIGHTS = [0.30, 0.25, 0.20, 0.15, 0.10]

reviewers = pd.DataFrame({
    "reviewer_id": [f"R{str(i).zfill(2)}" for i in range(1, 9)],
    "team": ["QC Team A", "QC Team A", "QC Team A", "QC Team B", "QC Team B", "QC Team B", "QC Team A", "QC Team B"],
    "tenure_months": [30, 26, 22, 19, 14, 9, 27, 16],
    # per-reviewer error-rate multiplier vs. document-type baseline (1.0 = average)
    "error_multiplier": [0.60, 0.85, 0.95, 1.00, 1.10, 1.55, 0.70, 1.05],
    # avg daily volume per reviewer
    "avg_daily_volume": [61, 58, 55, 57, 52, 47, 60, 54],
})

# ---- Business days, Jan 1 - May 29 2026 ------------------------------
start, end = date(2026, 1, 1), date(2026, 5, 29)
all_days = pd.date_range(start, end, freq="B")  # business days only

rows = []
review_id = 1
for day in all_days:
    for _, rev in reviewers.iterrows():
        daily_n = max(0, int(rng.normal(rev.avg_daily_volume, 6)))
        doc_types_today = rng.choice(DOC_TYPES, size=daily_n, p=[0.30, 0.20, 0.20, 0.15, 0.15])
        regions_today = rng.choice(REGIONS, size=daily_n)
        for doc_type, region in zip(doc_types_today, regions_today):
            sla = SLA_TARGET_MIN[doc_type]
            proc_time = max(1.0, rng.normal(sla * 0.85, sla * 0.28))
            err_rate = min(0.95, BASE_ERROR_RATE[doc_type] * rev.error_multiplier)
            is_fail = rng.random() < err_rate
            error_type = rng.choice(ERROR_TYPES, p=ERROR_TYPE_WEIGHTS) if is_fail else None
            rows.append((
                review_id, f"DOC-{review_id:06d}", day.date().isoformat(), doc_type,
                rev.reviewer_id, region, round(proc_time, 1), sla,
                "Fail" if is_fail else "Pass", error_type,
            ))
            review_id += 1

reviews = pd.DataFrame(rows, columns=[
    "review_id", "record_id", "review_date", "document_type", "reviewer_id",
    "client_region", "processing_time_minutes", "sla_target_minutes",
    "validation_status", "error_type",
])

reviews.to_csv("reviews.csv", index=False)
reviewers.drop(columns=["error_multiplier", "avg_daily_volume"]).to_csv("reviewers.csv", index=False)

print(f"Generated {len(reviews):,} review records across {reviews.review_date.nunique()} business days "
      f"and {reviews.reviewer_id.nunique()} reviewers.")
print(f"Overall accuracy: {(reviews.validation_status == 'Pass').mean():.1%}")
print(reviews.groupby("document_type")["validation_status"].apply(lambda s: (s == "Fail").mean()).round(3))
