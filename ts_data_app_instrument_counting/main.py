from datetime import datetime
from importlib.resources import files

import altair as alt
import pandas as pd
import streamlit as st

from ts_data_app_instrument_counting.input_data import query_athena
from ts_data_app_instrument_counting.utils import fill_empty_dates, in_parameters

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


def main():
    """The main function of the streamlit app."""

    st.set_page_config(layout="wide")

    # Set styles from CSS file to better match TDP
    # Includes: change the typeface and also remove the rainbow top header bar
    css_file_path = files("ts_data_app_instrument_counting").joinpath("style.css")
    css_content = css_file_path.read_text()
    st.html(f"<style>{css_content}/style>")
    if "data" not in st.session_state:
        # st.session_state["data"] = pd.read_csv(
        #     "3f90147d-6534-40f0-96c5-f0d7a924f3a9.csv"
        # )
        query_athena(sql_query)

    with st.sidebar:
        st.date_input(label="Date Range", value=(), on_change=val_changed, key="date")
        st.text_input(
            label="tetra_unique_id", on_change=val_changed, key="tetra_unique_id"
        )
        st.text_input(
            label="tetra_instrument_model",
            on_change=val_changed,
            key="tetra_instrument_model",
        )
        st.text_input(
            label="tetra_instrument_name",
            on_change=val_changed,
            key="tetra_instrument_name",
        )
        st.toggle(label="View By Month", on_change=val_changed, key="bymonth")


def val_changed():
    data = st.session_state.get("data")
    date_val = st.session_state.get("date")
    if len(date_val) == 2:
        min_date = date_val[0]
        max_date = date_val[1]
        date_data = {}
        data_in_target_range = []
        for entry in data.iterrows():
            entry_data = entry[1]
            date = datetime.fromisoformat(entry_data.get("file_created_at")).date()
            if in_parameters(min_date, max_date, date, entry_data):
                data_in_target_range.append(entry_data)
                if date not in date_data:
                    date_data[date] = 0
                date_data[date] += 1
        fill_empty_dates(min_date, max_date, date_data)
        date_data_val = pd.DataFrame(
            date_data.items(), columns=["Date", "Number of Files Uploaded"]
        )
        build_and_display_chart_and_text_info(data, date_data_val, data_in_target_range)


def build_and_display_chart_and_text_info(data, date_data_val, data_in_target_range):
    maximum_num_files = (
        0
        if len(date_data_val.get("Number of Files Uploaded")) == 0
        else max(date_data_val.get("Number of Files Uploaded"))
    )
    if st.session_state.get("bymonth"):
        months = {}
        for date in date_data_val.iterrows():
            date_key = date[1].get("Date")
            date_val = date[1].get("Number of Files Uploaded")
            month_year = f"{date_key.year}/{date_key.month}"
            if month_year not in months:
                months[month_year] = 0
            months[month_year] += date_val

        months_val = pd.DataFrame(
            months.items(), columns=["Month", "Number of Files Uploaded"]
        )
        maximum_num_files = (
            0
            if len(months_val.get("Number of Files Uploaded")) == 0
            else max(months_val.get("Number of Files Uploaded"))
        )

        altair_chart = (
            alt.Chart(months_val)
            .mark_bar()
            .encode(
                alt.X(
                    "Month",
                ),
                alt.Y(
                    "Number of Files Uploaded",
                    axis=(
                        (alt.Axis(tickCount=maximum_num_files))
                        if maximum_num_files <= 10
                        else None
                        # There is currently a bug in altair that breaks the "tickMinStep" parameter
                        # If that bug is ever fixed, replace this logic with tickMinStep = 1
                    ),
                ),
            )
        )
    else:
        altair_chart = (
            alt.Chart(date_data_val)
            .mark_line(interpolate="monotone")
            .encode(
                alt.X(
                    "Date",
                ),
                alt.Y(
                    "Number of Files Uploaded",
                    axis=(
                        (alt.Axis(tickCount=maximum_num_files))
                        if maximum_num_files <= 10
                        else None
                        # There is currently a bug in altair that breaks the "tickMinStep" parameter
                        # If that bug is ever fixed, replace this logic with tickMinStep = 1
                    ),
                ),
            )
        )
    file_count = sum(date_data_val.get("Number of Files Uploaded"))
    dataframe_in_target_range = pd.DataFrame(
        data_in_target_range, columns=data.columns.values.tolist()
    )
    instrument_count = len(
        dataframe_in_target_range.drop_duplicates(
            subset=[
                "tetra_unique_id",
                "tetra_instrument_model",
                "tetra_instrument_name",
            ]
        ).index
    )
    if maximum_num_files > 0:
        st.altair_chart(altair_chart, use_container_width=True)
    if not (
        st.session_state.get("tetra_unique_id")
        and st.session_state.get("tetra_instrument_model")
        and st.session_state.get("tetra_instrument_name")
    ):
        st.text(f"Total Number of Unique Instruments Uploading: {instrument_count}")
    st.text(f"Number of Files Uploaded in Selected Time Period: {file_count}")
