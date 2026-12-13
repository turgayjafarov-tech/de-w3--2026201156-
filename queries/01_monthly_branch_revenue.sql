WITH monthly_branch AS (
    SELECT
        b.branch_name,
        d.month_start,
        COUNT(*) AS event_count,
        SUM(f.quantity * f.unit_price) AS revenue
    FROM fact_event AS f
    JOIN dim_branch AS b ON b.branch_sk = f.event_branch_sk
    JOIN dim_date AS d ON d.date_sk = f.date_sk
    GROUP BY b.branch_name, d.month_start
)
SELECT branch_name, month_start, event_count, ROUND(revenue, 2) AS revenue
FROM monthly_branch
ORDER BY month_start, branch_name;
