import os

import pandas as pd
from pyathena.arrow.cursor import ArrowCursor
from pyathena.connection import Connection

# The athena connection is configured through environment variables, with fallbacks to
# hardcoded values for athena in TDP UAT, org simplo-dev.
S3_BUCKET = os.environ.get(
    "ATHENA_S3_OUTPUT_LOCATION", "ts-platform-dev-athena-results"
)
ORG_SLUG_DB_FRIENDLY = os.environ.get("ORG_SLUG", "tetra-data-general").replace(
    "-", "_"
)
S3_OUTPUT_LOCATION = f"s3://{S3_BUCKET}/{ORG_SLUG_DB_FRIENDLY}/"
ATHENA_REGION = os.environ.get("AWS_REGION", "us-west-2")
ATHENA_SCHEMA = ORG_SLUG_DB_FRIENDLY

sql_query = """
WITH attribute_data_v1 AS
(
    SELECT file_id, key
    FROM file_attribute_v1
)
SELECT
    file_attribute_v1.file_id,
    MAX(CASE WHEN key = 'tetra_unique_id' THEN "value" ELSE NULL END) as tetra_unique_id ,
    MAX(CASE WHEN key = 'tetra_instrument_model' THEN "value" ELSE NULL END) as  tetra_instrument_model,
    MAX(CASE WHEN key = 'tetra_instrument_name' THEN "value" ELSE NULL END) as  tetra_instrument_name,
    MAX(created_at) AS file_created_at,
    CURRENT_TIMESTAMP AS record_created_at
FROM file_attribute_v1
INNER JOIN file_info_v1
ON file_attribute_v1.file_id = file_info_v1.file_id
WHERE "type" = 'label' AND ("key" = 'tetra_unique_id' OR "key" = 'tetra_instrument_model' OR "key" = 'tetra_instrument_name')
GROUP BY file_attribute_v1.file_id
"""


@st.cache_resource
def get_athena_connection() -> Connection[ArrowCursor]:
    """
    Returns a connection to Athena.

    It is OK to cache this function because PyAthena follows the DB API 2.0 with a thread
    safety level of 2.
    https://peps.python.org/pep-0249/#threadsafety

    level 2: Threads may share the module and connections.
    """
    return pyathena.connect(
        s3_staging_dir=S3_OUTPUT_LOCATION,
        region_name=ATHENA_REGION,
        schema_name=ATHENA_SCHEMA,
        work_group="primary",
        cursor_class=ArrowCursor,
    )


def query_athena(query: str, params: dict = {}) -> pd.DataFrame:
    """Query Athena and return the result as a Polars DataFrame."""

    if len(query) > 262144:
        raise ValueError("Query length exceeds the maximum allowed limit.")

    con = get_athena_connection()
    cursor = con.cursor()

    query_result = cursor.execute(query, params)
    table = query_result.as_arrow().to_pandas()

    return table
