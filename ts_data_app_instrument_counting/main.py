from datetime import datetime, timedelta
from importlib.resources import files

import altair as alt
import pandas as pd
import streamlit as st

from ts_data_app_instrument_counting.input_data import init_data
from ts_data_app_instrument_counting.utils import (
    date_data_point_in_user_selection,
    fill_empty_dates,
    narrow_label_selection_based_on_user_input,
)


def main() -> None:
    """The main function of the streamlit app."""

    st.set_page_config(layout="wide")

    # Set styles from CSS file to better match TDP
    # Includes: change the typeface and also remove the rainbow top header bar
    css_file_path = files("ts_data_app_instrument_counting").joinpath("style.css")
    css_content = css_file_path.read_text()
    st.html(f"<style>{css_content}/style>")
    demo_data = pd.read_csv(
        files("ts_data_app_instrument_counting").joinpath("demo.csv"),
        keep_default_na=False,
    )
    demo_data["file_created_at"] = demo_data["file_created_at"].apply(
        lambda x: datetime.fromisoformat(x).date()
    )
    demo_data["tetra_instrument_name"] = demo_data["tetra_instrument_name"]
    st.session_state["data"] = demo_data
    if "data" not in st.session_state:
        init_data()
    data = st.session_state.get("data")

    data_in_label_selection = narrow_label_selection_based_on_user_input(data)
    with st.sidebar:
        st.date_input(label="Date Range", value=(), on_change=val_changed, key="date")
        st.selectbox(
            label="tetra_unique_id",
            on_change=val_changed,
            key="tetra_unique_id",
            options=data_in_label_selection.get("tetra_unique_id").drop_duplicates(),
            index=None,
            placeholder="Select a tetra_unique_id",
        )
        st.selectbox(
            label="tetra_instrument_model",
            on_change=val_changed,
            key="tetra_instrument_model",
            options=data_in_label_selection.get(
                "tetra_instrument_model"
            ).drop_duplicates(),
            index=None,
            placeholder="Select a tetra_instrument_model",
        )
        st.selectbox(
            label="tetra_instrument_name",
            on_change=val_changed,
            key="tetra_instrument_name",
            options=[
                name
                for name in data_in_label_selection.get("tetra_instrument_name")
                .drop_duplicates()
                .tolist()
                if name
            ],
            index=None,
            placeholder="Select a tetra_instrument_name",
        )
        st.toggle(label="View By Month", on_change=val_changed, key="bymonth")


def val_changed() -> None:
    """Base function that runs whenever a parameter, either date selection or a label, is changed."""
    data = st.session_state.get("data")
    date_val = st.session_state.get("date")
    if len(date_val) == 2:
        min_date = date_val[0]
        max_date = date_val[1]
        date_data = {}
        data_in_target_range = []
        for entry in data.iterrows():
            entry_data = entry[1]
            date = entry_data.get("file_created_at")
            if date_data_point_in_user_selection(min_date, max_date, date, entry_data):
                data_in_target_range.append(entry_data)
                if date not in date_data:
                    date_data[date] = 0
                date_data[date] += 1
        fill_empty_dates(min_date, max_date, date_data)
        date_data_val = pd.DataFrame(
            date_data.items(), columns=["Date", "Number of Files Uploaded"]
        )
        if len(date_data_val) > 0:
            build_and_display_chart_and_text_info(
                data, date_data_val, data_in_target_range, max_date, min_date
            )
        elif len(date_data_val) == 0:
            st.text(
                f"No data found in given range {str(min_date)}-{str(max_date)} with the selected parameters."
            )


def build_and_display_chart_and_text_info(
    data, date_data_val, data_in_target_range, max_date, min_date
) -> None:
    """
    Builds and displays both charts and text information.

    Args:
        data: pandas.DataFrame containing the queried data from file_info and file_attributes
        date_data_val: pandas.DataFrame containing the data for the graph
        data_in_target_range: Array that contains the full selection of input data that was used to construct date_data_val
    """
    maximum_num_files = (
        0
        if len(date_data_val.get("Number of Files Uploaded")) == 0
        else max(date_data_val.get("Number of Files Uploaded"))
    )
    date_range = max_date - min_date
    if st.session_state.get("bymonth"):
        months = {}
        for date in date_data_val.iterrows():
            date_key = date[1].get("Date")
            date_val = date[1].get("Number of Files Uploaded")
            month_with_leading_0 = f"0{date_key.month}"
            month_year = f"{date_key.year}/{date_key.month if date_key.month >= 10 else month_with_leading_0}"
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
                    axis=(
                        (alt.Axis(tickCount=date_range.days))
                        if date_range <= timedelta(days=10)
                        else None
                    ),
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
