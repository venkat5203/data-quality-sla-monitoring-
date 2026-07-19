"""
Python/Pandas analysis: data-quality KPIs, root-cause analysis, and SLA tracking.
Companion to analysis.sql (same dataset, Pandas-native approach).
"""
import pandas as pd
import matplotlib.pyplot as plt

reviews = pd.read_csv("reviews.csv", parse_dates=["review_date"])
reviewers = pd.read_csv("reviewers.csv")

# ---- Overall KPIs -----------------------------------------------------
overall_accuracy = (reviews.validation_status == "Pass").mean()
sla_met = (reviews.processing_time_minutes <= reviews.sla_target_minutes).mean()
avg_daily_volume = reviews.groupby("review_date").size().mean()

print(f"Overall accuracy: {overall_accuracy:.2%}")
print(f"SLA compliance:   {sla_met:.2%}")
print(f"Avg daily volume (team): {avg_daily_volume:.0f} records/day")

# ---- Root cause analysis: error type distribution ----------------------
error_breakdown = (
    reviews[reviews.validation_status == "Fail"]
    .groupby("error_type").size()
    .sort_values(ascending=False)
)
error_breakdown_pct = (error_breakdown / error_breakdown.sum() * 100).round(1)

# ---- KPI by document type ----------------------------------------------
kpi_by_type = reviews.groupby("document_type").agg(
    total_reviewed=("review_id", "count"),
    error_rate_pct=("validation_status", lambda s: round((s == "Fail").mean() * 100, 2)),
    avg_processing_min=("processing_time_minutes", lambda s: round(s.mean(), 2)),
).sort_values("error_rate_pct", ascending=False)

# ---- Monthly trend -------------------------------------------------------
reviews["review_month"] = reviews.review_date.dt.to_period("M").astype(str)
monthly_trend = reviews.groupby("review_month").agg(
    total_reviewed=("review_id", "count"),
    accuracy_pct=("validation_status", lambda s: round((s == "Pass").mean() * 100, 2)),
    sla_compliance_pct=("processing_time_minutes",
        lambda s: round((s <= reviews.loc[s.index, "sla_target_minutes"]).mean() * 100, 2)),
)

# ---- Charts ---------------------------------------------------------------
plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")

fig, ax = plt.subplots(figsize=(7, 4.5))
kpi_by_type["error_rate_pct"].sort_values().plot(kind="barh", ax=ax, color="#4C72B0")
ax.set_xlabel("Error rate (%)")
ax.set_ylabel("")
ax.set_title("Error Rate by Document Type")
plt.tight_layout()
plt.savefig("chart_error_rate_by_type.png", dpi=150)
plt.close()

fig, ax = plt.subplots(figsize=(7, 4.5))
monthly_trend["accuracy_pct"].plot(marker="o", ax=ax, color="#55A868", label="Accuracy %")
monthly_trend["sla_compliance_pct"].plot(marker="s", ax=ax, color="#C44E52", label="SLA Compliance %")
ax.set_ylabel("%")
ax.set_xlabel("Month")
ax.set_title("Monthly Accuracy & SLA Compliance Trend")
ax.legend()
plt.tight_layout()
plt.savefig("chart_monthly_trend.png", dpi=150)
plt.close()

# ---- Save summary tables for the README / Excel workbook ----------------
kpi_by_type.to_csv("kpi_by_document_type.csv")
monthly_trend.to_csv("monthly_trend.csv")
error_breakdown_pct.to_csv("error_breakdown_pct.csv", header=["pct_of_total_errors"])

print("\nTop error types (% of all errors):")
print(error_breakdown_pct.to_string())
print("\nCharts saved: chart_error_rate_by_type.png, chart_monthly_trend.png")
