WITH revenue_by_person_branch AS (
    SELECT
        f.event_id,
        f.quantity * f.unit_price AS revenue,
        historical_branch.branch_name AS scd2_branch,
        current_branch.branch_name AS scd1_branch
    FROM fact_event AS f
    JOIN dim_person AS historical_person ON historical_person.person_sk = f.person_sk
    JOIN dim_branch AS historical_branch ON historical_branch.branch_sk = historical_person.branch_sk
    JOIN dim_person AS current_person
        ON current_person.person_id = historical_person.person_id
        AND current_person.is_current
    JOIN dim_branch AS current_branch ON current_branch.branch_sk = current_person.branch_sk
),
scd2_revenue AS (
    SELECT scd2_branch AS branch_name, SUM(revenue) AS revenue
    FROM revenue_by_person_branch
    GROUP BY scd2_branch
),
scd1_revenue AS (
    SELECT scd1_branch AS branch_name, SUM(revenue) AS revenue
    FROM revenue_by_person_branch
    GROUP BY scd1_branch
)
SELECT
    COALESCE(scd2.branch_name, scd1.branch_name) AS branch_name,
    ROUND(COALESCE(scd2.revenue, 0), 2) AS scd2_revenue,
    ROUND(COALESCE(scd1.revenue, 0), 2) AS scd1_revenue,
    ROUND(COALESCE(scd1.revenue, 0) - COALESCE(scd2.revenue, 0), 2) AS difference
FROM scd2_revenue AS scd2
FULL OUTER JOIN scd1_revenue AS scd1 USING (branch_name)
ORDER BY branch_name;
