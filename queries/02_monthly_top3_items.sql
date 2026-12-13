WITH item_month_revenue AS (
    SELECT
        d.month_start,
        i.source_item_id,
        i.title,
        SUM(f.quantity * f.unit_price) AS revenue
    FROM fact_event AS f
    JOIN dim_item AS i ON i.item_sk = f.item_sk
    JOIN dim_date AS d ON d.date_sk = f.date_sk
    GROUP BY d.month_start, i.source_item_id, i.title
),
ranked_items AS (
    SELECT
        *,
        RANK() OVER (PARTITION BY month_start ORDER BY revenue DESC) AS revenue_rank
    FROM item_month_revenue
)
SELECT month_start, source_item_id, title, ROUND(revenue, 2) AS revenue, revenue_rank
FROM ranked_items
WHERE revenue_rank <= 3
ORDER BY month_start, revenue_rank, source_item_id;
