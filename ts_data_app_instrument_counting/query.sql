WITH attribute_data AS (
    SELECT
        file_id,
        key
    FROM
        file_attribute_v1
)
SELECT
    file_attribute_v1.file_id,
    MAX(
        CASE
            WHEN key = 'tetra_unique_id' THEN "value"
            ELSE NULL
        END
    ) as tetra_unique_id,
    MAX(
        CASE
            WHEN key = 'tetra_instrument_model' THEN "value"
            ELSE NULL
        END
    ) as tetra_instrument_model,
    MAX(
        CASE
            WHEN key = 'tetra_instrument_name' THEN "value"
            ELSE NULL
        END
    ) as tetra_instrument_name,
    MAX(created_at) AS file_created_at,
    CURRENT_TIMESTAMP AS record_created_at
FROM
    file_attribute_v1
    INNER JOIN file_info_v1 ON file_attribute_v1.file_id = file_info_v1.file_id
WHERE
    "type" = 'label'
    AND (
        "key" = 'tetra_unique_id'
        OR "key" = 'tetra_instrument_model'
        OR "key" = 'tetra_instrument_name'
    )
GROUP BY
    file_attribute_v1.file_id
