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
ORG_SLUG_DB_FRIENDLY = os.environ.get("ORG_SLUG", "tetra-data-general").replace(
    "-", "_"
)
S3_OUTPUT_LOCATION = f"s3://{S3_BUCKET}/{ORG_SLUG_DB_FRIENDLY}/"
ATHENA_REGION = os.environ.get("AWS_REGION", "us-west-2")
ATHENA_SCHEMA = ORG_SLUG_DB_FRIENDLY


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
    """Query Athena and return the result as a Pandas DataFrame."""

    if len(query) > 262144:
        raise ValueError("Query length exceeds the maximum allowed limit.")

    con = get_athena_connection()
    cursor = con.cursor()

    query_result = cursor.execute(query, params)
    table = query_result.as_arrow().to_pandas()

    return table


def init_data() -> None:
    """Query Athena and initialize the returned data into Streamlit"""
    sql_query = (
        files("ts_data_app_instrument_counting").joinpath("query.sql").read_text()
    )
    data = query_athena(sql_query)
    data["file_created_at"] = data["file_created_at"].apply(lambda x: x.date())
    st.session_state["data"] = data
    st.session_state["data_in_label_selection"] = data
