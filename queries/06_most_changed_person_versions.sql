WITH version_counts AS (
    SELECT person_id, COUNT(*) AS change_count
    FROM stg_person_change
    GROUP BY person_id
),
most_changed AS (
    SELECT person_id, change_count
    FROM version_counts
    QUALIFY RANK() OVER (ORDER BY change_count DESC) = 1
)
SELECT
    p.person_id,
    p.name,
    b.branch_name,
    p.plan,
    p.valid_from,
    p.valid_to,
    p.is_current,
    m.change_count
FROM dim_person AS p
JOIN most_changed AS m ON m.person_id = p.person_id
JOIN dim_branch AS b ON b.branch_sk = p.branch_sk
ORDER BY p.person_id, p.valid_from;
