WITH file_attributes AS (
    SELECT
        file_id,
        MAX(CASE WHEN key = 'instrument_type' THEN value END) as instrument_type,
        MAX(CASE WHEN key = 'instrument_model' THEN value END) as instrument_model,
        MAX(CASE WHEN key = 'instrument_name' THEN value END) as instrument_name,
        MAX(CASE WHEN key = 'instrument_serial_number' THEN value END) as instrument_serial_number,
        MAX(CASE WHEN key = 'instrument_identifier' THEN value END) as instrument_identifier
    FROM file_attribute_v1
    WHERE key IN ('instrument_type', 'instrument_model', 'instrument_name', 'instrument_serial_number', 'instrument_identifier')
    GROUP BY file_id
)
SELECT
    fi.file_id,
    fi.file_path,
    fi.source_type,
    fi.category AS file_category,
    fi.created_at AS file_created_at,
    fi.record_created_at,
    COALESCE(fa.instrument_type, '') as instrument_type,
    COALESCE(fa.instrument_model, '') as instrument_model,
    COALESCE(fa.instrument_name, '') as instrument_name,
    COALESCE(fa.instrument_serial_number, '') as instrument_serial_number,
    COALESCE(fa.instrument_identifier, '') as instrument_identifier
FROM file_info_v1 fi
LEFT JOIN file_attributes fa ON fi.file_id = fa.file_id
WHERE
    (%(min_date)s IS NULL OR fi.created_at >= DATE(%(min_date)s))
    AND (%(max_date)s IS NULL OR fi.created_at <= DATE(%(max_date)s))
    AND (%(file_category)s IS NULL OR fi.category = %(file_category)s)
    AND (%(source_type)s IS NULL OR fi.source_type = %(source_type)s)
    AND (%(instrument_type)s IS NULL OR COALESCE(fa.instrument_type, '') = %(instrument_type)s)
    AND (%(instrument_model)s IS NULL OR COALESCE(fa.instrument_model, '') = %(instrument_model)s)
    AND (%(instrument_name)s IS NULL OR COALESCE(fa.instrument_name, '') = %(instrument_name)s)
    AND (%(serial_number)s IS NULL OR COALESCE(fa.instrument_serial_number, '') = %(serial_number)s)
    AND (%(identifier)s IS NULL OR COALESCE(fa.instrument_identifier, '') = %(identifier)s)
