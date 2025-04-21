import os
from importlib.resources import files

import pandas as pd
import pyathena
import streamlit as st
from pyathena.arrow.cursor import ArrowCursor
from pyathena.connection import Connection

# The athena connection is configured through environment variables, with fallbacks to
# hardcoded values for athena in TDP UAT, org simplo-dev.
S3_BUCKET = os.environ.get(
    "ATHENA_S3_OUTPUT_LOCATION", "ts-platform-dev-athena-results"
)
ORG_SLUG_DB_FRIENDLY = os.environ.get("ORG_SLUG", "tetra-data-general-2").replace(
    "-", "_"
)
S3_OUTPUT_LOCATION = f"s3://{S3_BUCKET}/{ORG_SLUG_DB_FRIENDLY}/"
ATHENA_REGION = os.environ.get("AWS_REGION", "us-east-2")
ATHENA_SCHEMA = ORG_SLUG_DB_FRIENDLY


# @st.cache_resource
def get_athena_connection() -> Connection[ArrowCursor]:
    """
    Returns a connection to Athena.

    It is OK to cache this function because PyAthena follows the DB API 2.0 with a thread
    safety level of 2.
    https://peps.python.org/pep-0249/#threadsafety

    level 2: Threads may share the module and connections.
    """
    cursor = pyathena.connect(
        s3_staging_dir=S3_OUTPUT_LOCATION,
        region_name=ATHENA_REGION,
        schema_name=ATHENA_SCHEMA,
        work_group="primary",
        cursor_class=ArrowCursor,
    ).cursor()
    sql_query = (
        files("ts_data_app_instrument_counting").joinpath("query.sql").read_text()
    )
    print(cursor.execute(sql_query))


if __name__ == "__main__":
    get_athena_connection()
