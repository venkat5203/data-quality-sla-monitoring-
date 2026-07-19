# SQL Analysis Results

### Query 1: Error rate & avg processing time by document type
```
document_type  total_reviewed  total_errors  error_rate_pct  avg_processing_minutes
   Healthcare            7131           519            7.28                   15.47
    Insurance            7170           423            5.90                   11.91
        Legal            9272           455            4.91                   17.00
     Mortgage           14047           626            4.46                   12.78
    Financial            9433           361            3.83                   10.20
```

### Query 2: Reviewers whose error rate exceeds the overall average (JOIN + HAVING + subquery)
```
reviewer_id      team  tenure_months  total_reviewed  error_rate_pct
        R06 QC Team B              9            4874            8.27
        R05 QC Team B             14            5459            5.90
        R08 QC Team B             16            5690            5.47
        R04 QC Team B             19            6169            5.37
```

### Query 3: Monthly SLA compliance & accuracy trend (CTE)
```
review_month  total_reviewed  sla_compliance_pct  accuracy_pct
     2026-01            9669               70.71         94.97
     2026-02            8920               70.76         94.93
     2026-03            9588               70.32         95.05
     2026-04            9715               70.42         94.87
     2026-05            9161               70.83         94.84
```

### Query 4: Month-over-month accuracy change by document type (window function: LAG)
```
document_type review_month  accuracy_pct  pct_change_vs_prior_month
    Financial      2026-01         96.01                        NaN
    Financial      2026-02         96.58                       0.57
    Financial      2026-03         95.88                      -0.70
    Financial      2026-04         96.10                       0.22
    Financial      2026-05         96.36                       0.26
   Healthcare      2026-01         91.67                        NaN
   Healthcare      2026-02         92.98                       1.31
   Healthcare      2026-03         93.10                       0.12
   Healthcare      2026-04         93.31                       0.21
   Healthcare      2026-05         92.63                      -0.68
    Insurance      2026-01         94.91                        NaN
    Insurance      2026-02         94.70                      -0.21
    Insurance      2026-03         94.32                      -0.38
    Insurance      2026-04         94.02                      -0.30
    Insurance      2026-05         92.58                      -1.44
```

### Query 5: Reviewer accuracy ranking (window function: RANK)
```
reviewer_id  total_reviewed  accuracy_pct  accuracy_rank
        R01            6529         96.91              1
        R07            6355         96.35              2
        R02            6122         95.26              3
        R03            5855         95.00              4
        R04            6169         94.63              5
        R08            5690         94.53              6
        R05            5459         94.10              7
        R06            4874         91.73              8
```

### Query 6: Root-cause breakdown of errors in the worst-performing document type (nested subquery)
```
         error_type  occurrences  pct_of_errors_in_type
      Missing Field          150                  28.90
      Data Mismatch          127                  24.47
Incomplete Document          120                  23.12
     Rule Violation           79                  15.22
   Formatting Error           43                   8.29
```
