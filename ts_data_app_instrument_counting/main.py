import base64
from datetime import date, timedelta
from importlib.resources import files

import altair as alt
import pandas as pd
import streamlit as st

from ts_data_app_instrument_counting.constants import EMPTY_VALUE, RECOMMENDED_LABELS
from ts_data_app_instrument_counting.input_data import init_data
from ts_data_app_instrument_counting.utils import (
    date_data_point_in_user_selection,
    fill_empty_dates,
)

SERIAL_NUMBER_LABEL = RECOMMENDED_LABELS.get("instrument_serial_number")
INST_MODEL_LABEL = RECOMMENDED_LABELS.get("instrument_model")
INST_NAME_LABEL = RECOMMENDED_LABELS.get("instrument_name")
INST_TYPE_LABEL = RECOMMENDED_LABELS.get("instrument_type")
DEFAULT_PLOT_BY_MONTH = True
DEFAULT_RELATIVE_DAY_BEFORE_TODAY = 250
MAX_ROWS_DETAILED_DATA = 50


def get_deduplicated_data_in_a_column(data: pd.DataFrame, col: str):
    """
    Returns a deduplicated data frame with the specified label.

    Args:
        data: pandas.DataFrame containing the queried data from file_info and
        file_attributes
        col: The col to filter the data by

    Returns:
        A deduplicated data frame with the specified label
    """
    if col in data.columns:
        col_data = data.get(col)
        return (
            col_data.drop_duplicates().sort_values()
            if col_data is not None and not col_data.empty
            else []
        )
    else:
        print(f"Label '{col}' not found in the data.")
        return []


def main() -> None:
    """The main function of the streamlit app."""
    st.set_page_config(page_title="Instrument Tracking App", layout="wide")

    # Set styles from CSS file to better match TDP
    # Includes: change the typeface and also remove the rainbow top header bar
    css_file_path = files("ts_data_app_instrument_counting").joinpath("style.css")
    css_content = css_file_path.read_text()
    st.html(f"<style>{css_content}/style>")

    # Display app title with icon in main view
    icon_path = files("ts_data_app_instrument_counting").joinpath("../images/icon.png")
    st.markdown(
        f"""
            <div class='header-container'>
            <img src="data:image/png;base64,{base64.b64encode(open(icon_path, "rb").read()).decode()}" width="58" />
                <div>
                    <div class="title">Instrument Tracking App</div>
                    <div class="subheader">Track unique instruments</div>
                </div>
            </div>
        """,
        unsafe_allow_html=True,
    )

    if "bymonth" not in st.session_state:
        st.session_state["bymonth"] = DEFAULT_PLOT_BY_MONTH
    if "data" not in st.session_state:
        init_data()
        st.session_state["date"] = (
            date.today() - timedelta(days=DEFAULT_RELATIVE_DAY_BEFORE_TODAY),
            date.today(),
        )
        val_changed()
    data = st.session_state.get("data")

    with st.sidebar:
        st.header("Define Uniqueness")
        st.selectbox(
            label="Select an unique label",
            help="The selected label should have values unique per instrument.",
            on_change=val_changed,
            key="unique_label",
            options=[SERIAL_NUMBER_LABEL, INST_NAME_LABEL],
            index=None,
            placeholder="Select a label",
        )

        st.header("Filters")
        st.date_input(
            label="Date Range",
            on_change=val_changed,
            key="date",
        )
        st.selectbox(
            label="File Category",
            on_change=val_changed,
            key="file_category",
            options=get_deduplicated_data_in_a_column(data, "file_category"),
            index=None,
            placeholder="Select a file category",
        )
        st.selectbox(
            label="Instrument Type",
            help="Instrument category like 'Bioreactor', 'Plate Reader', 'Cell Counter', etc.",
            on_change=val_changed,
            key=INST_TYPE_LABEL,
            options=get_deduplicated_data_in_a_column(data, INST_TYPE_LABEL),
            index=None,
            placeholder="Select a instrument type",
        )
        st.selectbox(
            label="Instrument Model",
            help="Vendor defined instrument model name",
            on_change=val_changed,
            key=INST_MODEL_LABEL,
            options=get_deduplicated_data_in_a_column(data, INST_MODEL_LABEL),
            index=None,
            placeholder="Select a instrument model",
        )
        st.selectbox(
            label="Instrument Name",
            help="Customer defined human-readable instrument name",
            on_change=val_changed,
            key=INST_NAME_LABEL,
            options=[
                name
                for name in get_deduplicated_data_in_a_column(data, INST_NAME_LABEL)
                if name
            ],
            index=None,
            placeholder="Select a instrument name",
        )
        st.selectbox(
            label="Serial Number",
            help="Serial number of the instrument",
            on_change=val_changed,
            key=SERIAL_NUMBER_LABEL,
            options=get_deduplicated_data_in_a_column(data, SERIAL_NUMBER_LABEL),
            index=None,
            placeholder="Select a instrument serial number",
        )
        st.toggle(
            label="View By Month",
            on_change=val_changed,
            key="bymonth",
        )


def val_changed() -> None:
    """Base function that runs whenever a parameter, either date selection or a label, is changed."""
    data = st.session_state.get("data")
    date_range = st.session_state.get("date")
    if len(date_range) == 2:
        min_date = date_range[0]
        max_date = date_range[1]
        date_and_file_count = {}
        data_in_target_range = []
        for entry in data.iterrows():
            entry_data = entry[1]
            date = entry_data.get("file_created_at")
            if date_data_point_in_user_selection(min_date, max_date, date, entry_data):
                data_in_target_range.append(entry_data)
                if date not in date_and_file_count:
                    date_and_file_count[date] = 0
                date_and_file_count[date] += 1
        fill_empty_dates(min_date, max_date, date_and_file_count)
        date_and_file_count_df = pd.DataFrame(
            date_and_file_count.items(), columns=["Date", "Number of Files Uploaded"]
        )
        if len(date_and_file_count_df) > 0:
            build_and_display_chart_and_text_info(
                data, date_and_file_count_df, data_in_target_range, max_date, min_date
            )
        elif len(date_and_file_count_df) == 0:
            st.text(
                f"No data found in given range {str(min_date)}-{str(max_date)} with the selected parameters."
            )


def build_and_display_chart_and_text_info(
    data, date_and_file_count_df: pd.DataFrame, data_in_target_range, max_date, min_date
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
        if len(date_and_file_count_df.get("Number of Files Uploaded")) == 0
        else max(date_and_file_count_df.get("Number of Files Uploaded"))
    )
    date_range = max_date - min_date
    if st.session_state.get("bymonth"):
        months = {}
        for date in date_and_file_count_df.iterrows():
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
            alt.Chart(date_and_file_count_df)
            .mark_line(interpolate="monotone")
            .encode(
                alt.X(
                    "Date",
                    axis=alt.Axis(format="%Y-%m-%d", tickCount=date_range.days),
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
    file_count = sum(date_and_file_count_df.get("Number of Files Uploaded"))

    dataframe_in_target_range = pd.DataFrame(
        data_in_target_range, columns=data.columns.values.tolist()
    )

    if maximum_num_files > 0:
        st.altair_chart(altair_chart, use_container_width=True)

    col1, col2 = st.columns(2)
    if st.session_state.get("unique_label"):
        unique_label_count_df = (
            dataframe_in_target_range[st.session_state.get("unique_label")]
            .value_counts()
            .reset_index()
        )
        unique_label_count_df.columns = [
            st.session_state.get("unique_label"),
            "File Count",
        ]
        unique_label_count_df = unique_label_count_df.sort_values(
            by=st.session_state.get("unique_label")
        ).reset_index(drop=True)
        instrument_count = (
            len(unique_label_count_df.index) - 1
            if EMPTY_VALUE
            in unique_label_count_df[st.session_state.get("unique_label")].values
            else len(unique_label_count_df.index)
        )

        col1.metric(
            label="Unique Instrument Count",
            help="Empty values are excluded",
            value=instrument_count,
            border=True,
        )
        st.dataframe(unique_label_count_df)
    else:
        col1.metric(
            label="Unique Instrument Count",
            help="Select a unique label to see the unique instrument count",
            value="N/A",
            border=True,
        )

    col2.metric(
        label="File Count",
        value=file_count,
        border=True,
    )

    unique_instruments_details_df = dataframe_in_target_range.replace(EMPTY_VALUE, "")
    unique_instruments_details_df = unique_instruments_details_df.sort_values(
        by="file_created_at", ascending=False
    ).reset_index(drop=True)
    st.text(
        f"First {MAX_ROWS_DETAILED_DATA} Files After Filtering Ordered By Last Created Date"
    )
    st.dataframe(unique_instruments_details_df.head(MAX_ROWS_DETAILED_DATA))
