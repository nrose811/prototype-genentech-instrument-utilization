SELECT DISTINCT
    fi.file_id,
    fi.file_path,
    fi.source_type,
    fi.category AS file_category,
    fi.created_at AS file_created_at,
    fi.record_created_at,
    fa_type.value as instrument_type,
    fa_model.value as instrument_model,
    fa_name.value as instrument_name,
    fa_serial.value as instrument_serial_number
FROM
    file_info_v1 fi
    LEFT JOIN file_attribute_v1 fa_type ON fi.file_id = fa_type.file_id AND fa_type.key = 'instrument_type'
    LEFT JOIN file_attribute_v1 fa_model ON fi.file_id = fa_model.file_id AND fa_model.key = 'instrument_model'
    LEFT JOIN file_attribute_v1 fa_name ON fi.file_id = fa_name.file_id AND fa_name.key = 'instrument_name'
    LEFT JOIN file_attribute_v1 fa_serial ON fi.file_id = fa_serial.file_id AND fa_serial.key = 'instrument_serial_number'
WHERE
    (%(min_date)s IS NULL OR fi.created_at >= DATE(%(min_date)s))
    AND (%(max_date)s IS NULL OR fi.created_at <= DATE(%(max_date)s))
    AND (%(file_category)s IS NULL OR fi.category = %(file_category)s)
    AND (%(instrument_type)s IS NULL OR fa_type.value = %(instrument_type)s)
    AND (%(instrument_model)s IS NULL OR fa_model.value = %(instrument_model)s)
    AND (%(instrument_name)s IS NULL OR fa_name.value = %(instrument_name)s)
    AND (%(serial_number)s IS NULL OR fa_serial.value = %(serial_number)s)
