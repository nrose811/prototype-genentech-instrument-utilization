SELECT
    MAX(file_info_v1.file_id) AS file_id,
    MAX(file_info_v1.file_path) AS file_path,
    MAX(file_info_v1.source_type) AS source_type,
    MAX(file_info_v1.category) AS file_category,
    MIN(created_at) AS file_created_at,
    MAX(file_info_v1.record_created_at) AS record_created_at,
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
    ) as instrument_serial_number
FROM
    file_info_v1
    LEFT JOIN file_attribute_v1 ON file_info_v1.file_id = file_attribute_v1.file_id
WHERE
    (%(min_date)s IS NULL OR file_info_v1.created_at >= DATE(%(min_date)s))
    AND (%(max_date)s IS NULL OR file_info_v1.created_at <= DATE(%(max_date)s))
    AND (%(file_category)s IS NULL OR file_info_v1.category = %(file_category)s)
    AND (%(instrument_type)s IS NULL OR file_attribute_v1.file_id IN (
        SELECT file_id FROM file_attribute_v1
        WHERE key = 'instrument_type' AND value = %(instrument_type)s
    ))
    AND (%(instrument_model)s IS NULL OR file_attribute_v1.file_id IN (
        SELECT file_id FROM file_attribute_v1
        WHERE key = 'instrument_model' AND value = %(instrument_model)s
    ))
    AND (%(instrument_name)s IS NULL OR file_attribute_v1.file_id IN (
        SELECT file_id FROM file_attribute_v1
        WHERE key = 'instrument_name' AND value = %(instrument_name)s
    ))
    AND (%(serial_number)s IS NULL OR file_attribute_v1.file_id IN (
        SELECT file_id FROM file_attribute_v1
        WHERE key = 'instrument_serial_number' AND value = %(serial_number)s
    ))
GROUP BY
    file_info_v1.file_id
