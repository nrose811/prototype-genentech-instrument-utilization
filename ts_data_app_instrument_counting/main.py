from importlib.resources import files

import streamlit as st
import pandas as pd
import numpy as np
import copy
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta
import altair as alt


def main():
    """The main function of the streamlit app."""

    st.set_page_config(layout="wide")

    # Set styles from CSS file to better match TDP
    # Includes: change the typeface and also remove the rainbow top header bar
    css_file_path = files("ts_data_app_instrument_counting").joinpath("style.css")
    css_content = css_file_path.read_text()
    st.html(f"<style>{css_content}/style>")
    if "data" not in st.session_state:
        st.session_state["data"] = pd.read_csv(
            "__tests__\\data\\3f90147d-6534-40f0-96c5-f0d7a924f3a9.csv"
        )

    with st.sidebar:
        st.date_input(
            label="Select Date Range", value=(), on_change=val_changed, key="date"
        )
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
        date_data_with_empty = copy.deepcopy(date_data)
        fill_empty_dates(min_date, max_date, date_data_with_empty)
        date_data_val = pd.DataFrame(
            date_data_with_empty.items(), columns=["Dates", "Number of Files Uploaded"]
        )
        build_and_display_chart_and_text_info(data, date_data_val, data_in_target_range)
        print(data_in_target_range)


def build_and_display_chart_and_text_info(data, date_data_val, data_in_target_range):
    maximum_num_files = (
        0
        if len(date_data_val.get("Number of Files Uploaded")) == 0
        else max(date_data_val.get("Number of Files Uploaded"))
    )
    altair_chart = (
        alt.Chart(date_data_val)
        .mark_line(interpolate="monotone")
        .encode(
            alt.X(
                "Dates",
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


def in_parameters(min_date: date, max_date: date, date: date, entry_data: dict) -> bool:
    in_date_range = False
    tetra_unique_id = st.session_state.get("tetra_unique_id")
    tetra_instrument_model = st.session_state.get("tetra_instrument_model")
    tetra_instrument_name = st.session_state.get("tetra_instrument_name")
    if min_date <= date and date <= max_date:
        in_date_range = True
    if not tetra_unique_id or entry_data["tetra_unique_id"] == tetra_unique_id:
        id_match = True
    if (
        not tetra_instrument_model
        or entry_data["tetra_instrument_model"] == tetra_instrument_model
    ):
        model_match = True
    if (
        not tetra_instrument_name
        or entry_data["tetra_instrument_name"] == tetra_unique_id
    ):
        name_match = True
    return in_date_range and id_match and model_match and name_match


def fill_empty_dates(min_date: date, max_date: date, date_data: dict):
    if len(date_data) > 0:
        while min_date <= max_date:
            if min_date not in date_data:
                date_data[min_date] = 0
            min_date += timedelta(1)
