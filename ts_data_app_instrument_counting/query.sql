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
            WHEN key = 'instrument_type' THEN "value"
            ELSE NULL
        END
    ) as instrument_type,
    MAX(
        CASE
            WHEN key = 'instrument_model' THEN "value"
            ELSE NULL
        END
    ) as instrument_model,
    MAX(
        CASE
            WHEN key = 'instrument_name' THEN "value"
            ELSE NULL
        END
    ) as instrument_name,
    MAX(
        CASE
            WHEN key = 'instrument_serial_number' THEN "value"
            ELSE NULL
        END
    ) as instrument_serial_number,
    MIN(created_at) AS file_created_at,
    CURRENT_TIMESTAMP AS record_created_at,
    MAX(category) AS file_category
FROM
    file_attribute_v1
    INNER JOIN file_info_v1 ON file_attribute_v1.file_id = file_info_v1.file_id
WHERE
    (%(min_date)s IS NULL OR file_info_v1.record_created_at >= DATE(%(min_date)s))
    AND (%(max_date)s IS NULL OR file_info_v1.record_created_at <= DATE(%(max_date)s))
-- Additional filters can be added here:
--     AND "type" = 'label'
--     AND (
--         "key" = 'instrument_type'
--         OR "key" = 'instrument_serial_number'
--         OR "key" = 'instrument_model'
--         OR "key" = 'instrument_name'
--     )
GROUP BY
    file_attribute_v1.file_id
