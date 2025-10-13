import os
from importlib.resources import files

import pandas as pd
import pyathena
import streamlit as st
from pyathena.arrow.cursor import ArrowCursor
from pyathena.connection import Connection

from ts_data_app_instrument_tracking.constants import EMPTY_VALUE

# The athena connection is configured through environment variables, with fallbacks to
# hardcoded values for athena in TDP DEV, org tetra-data-general-2.
S3_BUCKET = os.environ.get(
    "ATHENA_S3_OUTPUT_LOCATION", "ts-platform-dev-athena-results"
)
ORG_SLUG_DB_FRIENDLY = os.environ.get("ORG_SLUG", "tetra-data-general-2").replace(
    "-", "_"
)
S3_OUTPUT_LOCATION = f"s3://{S3_BUCKET}/{ORG_SLUG_DB_FRIENDLY}/"
ATHENA_REGION = os.environ.get("AWS_REGION", "us-east-2")
ATHENA_SCHEMA = ORG_SLUG_DB_FRIENDLY

MAX_QUERY_LENGTH = 262144  # Maximum length of the SQL query string


@st.cache_resource
def get_athena_connection() -> Connection[ArrowCursor]:
    """
    Returns a connection to Athena.

    It is OK to cache this function because PyAthena follows the DB API 2.0 with a thread
    safety level of 2.
    https://peps.python.org/pep-0249/#threadsafety

    level 2: Threads may share the module and connections.

    For local connection, make sure you have a valid sso token locally by
    running `aws sso login` in the terminal.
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

    if len(query) > MAX_QUERY_LENGTH:
        raise ValueError("Query length exceeds the maximum allowed limit.")

    con = get_athena_connection()
    cursor = con.cursor()

    query_result = cursor.execute(query, params)
    table = query_result.as_arrow().to_pandas()

    return table


def init_data(
    min_date: str = None,
    max_date: str = None,
    source_type: str = None,
    file_category: str = None,
    instrument_type: str = None,
    instrument_model: str = None,
    instrument_name: str = None,
    serial_number: str = None,
    identifier: str = None,
) -> None:
    """Query Athena and initialize the returned data into Streamlit

    Args:
        min_date: Optional minimum date string in 'YYYY-MM-DD' format to filter
                 file_info_v1 records by record_created_at
        max_date: Optional maximum date string in 'YYYY-MM-DD' format to filter
                 file_info_v1 records by record_created_at
        source_type: Optional source type filter
        file_category: Optional file category filter
        instrument_type: Optional instrument type filter
        instrument_model: Optional instrument model filter
        instrument_name: Optional instrument name filter
        serial_number: Optional serial number filter
        identifier: Optional instrument identifier filter
    """
    sql_query = (
        files("ts_data_app_instrument_tracking").joinpath("query.sql").read_text()
    )

    # Convert EMPTY_VALUE back to empty string for SQL query
    # This ensures that when users select "__empty__" from dropdowns,
    # it matches the COALESCE(column, '') = '' conditions in the SQL
    def convert_empty_value(value):
        return "" if value == EMPTY_VALUE else value

    # Build parameters dictionary
    params = {
        "min_date": min_date,
        "max_date": max_date,
        "source_type": convert_empty_value(source_type),
        "file_category": convert_empty_value(file_category),
        "instrument_type": convert_empty_value(instrument_type),
        "instrument_model": convert_empty_value(instrument_model),
        "instrument_name": convert_empty_value(instrument_name),
        "serial_number": convert_empty_value(serial_number),
        "identifier": convert_empty_value(identifier),
    }

    data = query_athena(sql_query, params)

    # Optimize date conversion using vectorized operations
    if not data.empty and "file_created_at" in data.columns:
        # Use pandas dt accessor for better performance on datetime columns
        if pd.api.types.is_datetime64_any_dtype(data["file_created_at"]):
            data["file_created_at"] = data["file_created_at"].dt.date
        else:
            # Fallback for non-datetime types
            data["file_created_at"] = data["file_created_at"].apply(
                lambda x: x.date() if hasattr(x, "date") else x
            )

    data = data.replace("", EMPTY_VALUE)
    st.session_state["data"] = data
