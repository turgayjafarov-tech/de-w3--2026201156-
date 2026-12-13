WITH monthly_branch AS (
    SELECT
        b.branch_name,
        d.month_start,
        COUNT(*) AS event_count
    FROM fact_event AS f
    JOIN dim_branch AS b ON b.branch_sk = f.event_branch_sk
    JOIN dim_date AS d ON d.date_sk = f.date_sk
    GROUP BY b.branch_name, d.month_start
),
with_previous_month AS (
    SELECT
        *,
        LAG(event_count) OVER (PARTITION BY branch_name ORDER BY month_start) AS previous_count
    FROM monthly_branch
)
SELECT
    branch_name,
    month_start,
    event_count,
    previous_count,
    ROUND((event_count - previous_count) * 100.0 / NULLIF(previous_count, 0), 2) AS growth_pct
FROM with_previous_month
ORDER BY branch_name, month_start;
