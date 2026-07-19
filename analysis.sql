-- Data Quality & SLA Monitoring Analysis
-- Run against reviews.db (loaded from reviews.csv + reviewers.csv)
-- Demonstrates: JOINs, GROUP BY/HAVING, CTEs, window functions, subqueries

-- ============================================================
-- 1. Error rate and volume by document type (baseline KPI view)
-- ============================================================
SELECT
    document_type,
    COUNT(*) AS total_reviewed,
    SUM(CASE WHEN validation_status = 'Fail' THEN 1 ELSE 0 END) AS total_errors,
    ROUND(100.0 * SUM(CASE WHEN validation_status = 'Fail' THEN 1 ELSE 0 END) / COUNT(*), 2) AS error_rate_pct,
    ROUND(AVG(processing_time_minutes), 2) AS avg_processing_minutes
FROM reviews
GROUP BY document_type
ORDER BY error_rate_pct DESC;

-- ============================================================
-- 2. Reviewer performance vs. team, via JOIN + GROUP BY + HAVING
--    Flags reviewers whose error rate exceeds the team average
-- ============================================================
SELECT
    rv.reviewer_id,
    rw.team,
    rw.tenure_months,
    COUNT(*) AS total_reviewed,
    ROUND(100.0 * SUM(CASE WHEN rv.validation_status = 'Fail' THEN 1 ELSE 0 END) / COUNT(*), 2) AS error_rate_pct
FROM reviews rv
JOIN reviewers rw ON rv.reviewer_id = rw.reviewer_id
GROUP BY rv.reviewer_id, rw.team, rw.tenure_months
HAVING error_rate_pct > (
    SELECT ROUND(100.0 * SUM(CASE WHEN validation_status = 'Fail' THEN 1 ELSE 0 END) / COUNT(*), 2)
    FROM reviews
)
ORDER BY error_rate_pct DESC;

-- ============================================================
-- 3. CTE: monthly SLA compliance trend
--    Defines a monthly aggregate, then reports on top of it
-- ============================================================
WITH monthly AS (
    SELECT
        strftime('%Y-%m', review_date) AS review_month,
        COUNT(*) AS total_reviewed,
        SUM(CASE WHEN processing_time_minutes <= sla_target_minutes THEN 1 ELSE 0 END) AS within_sla,
        SUM(CASE WHEN validation_status = 'Fail' THEN 1 ELSE 0 END) AS total_errors
    FROM reviews
    GROUP BY review_month
)
SELECT
    review_month,
    total_reviewed,
    ROUND(100.0 * within_sla / total_reviewed, 2) AS sla_compliance_pct,
    ROUND(100.0 * (total_reviewed - total_errors) / total_reviewed, 2) AS accuracy_pct
FROM monthly
ORDER BY review_month;

-- ============================================================
-- 4. Window functions: month-over-month accuracy change per
--    document type, plus a reviewer accuracy ranking
-- ============================================================
WITH monthly_by_type AS (
    SELECT
        document_type,
        strftime('%Y-%m', review_date) AS review_month,
        ROUND(100.0 * SUM(CASE WHEN validation_status = 'Pass' THEN 1 ELSE 0 END) / COUNT(*), 2) AS accuracy_pct
    FROM reviews
    GROUP BY document_type, review_month
)
SELECT
    document_type,
    review_month,
    accuracy_pct,
    ROUND(accuracy_pct - LAG(accuracy_pct) OVER (
        PARTITION BY document_type ORDER BY review_month
    ), 2) AS pct_change_vs_prior_month
FROM monthly_by_type
ORDER BY document_type, review_month;

-- Reviewer accuracy ranking using RANK()
SELECT
    reviewer_id,
    total_reviewed,
    accuracy_pct,
    RANK() OVER (ORDER BY accuracy_pct DESC) AS accuracy_rank
FROM (
    SELECT
        reviewer_id,
        COUNT(*) AS total_reviewed,
        ROUND(100.0 * SUM(CASE WHEN validation_status = 'Pass' THEN 1 ELSE 0 END) / COUNT(*), 2) AS accuracy_pct
    FROM reviews
    GROUP BY reviewer_id
);

-- ============================================================
-- 5. Root cause breakdown: most common error types among the
--    lowest-accuracy document type (subquery drives the filter)
-- ============================================================
SELECT
    error_type,
    COUNT(*) AS occurrences,
    ROUND(100.0 * COUNT(*) / (
        SELECT COUNT(*) FROM reviews
        WHERE validation_status = 'Fail'
        AND document_type = (
            SELECT document_type FROM reviews
            GROUP BY document_type
            ORDER BY SUM(CASE WHEN validation_status = 'Fail' THEN 1 ELSE 0 END) * 1.0 / COUNT(*) DESC
            LIMIT 1
        )
    ), 2) AS pct_of_errors_in_type
FROM reviews
WHERE validation_status = 'Fail'
AND document_type = (
    SELECT document_type FROM reviews
    GROUP BY document_type
    ORDER BY SUM(CASE WHEN validation_status = 'Fail' THEN 1 ELSE 0 END) * 1.0 / COUNT(*) DESC
    LIMIT 1
)
GROUP BY error_type
ORDER BY occurrences DESC;
