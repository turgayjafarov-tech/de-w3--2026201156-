SELECT i.source_item_id, i.title, i.category
FROM dim_item AS i
WHERE NOT EXISTS (
    SELECT 1
    FROM fact_event AS f
    WHERE f.item_sk = i.item_sk
)
ORDER BY i.source_item_id;
