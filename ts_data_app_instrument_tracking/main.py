import base64
from datetime import date, timedelta
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from ts_data_app_instrument_tracking.constants import EMPTY_VALUE, RECOMMENDED_LABELS
from ts_data_app_instrument_tracking.input_data import init_data
from ts_data_app_instrument_tracking.utils import fill_empty_dates

SERIAL_NUMBER_LABEL = RECOMMENDED_LABELS.get("instrument_serial_number")
INST_MODEL_LABEL = RECOMMENDED_LABELS.get("instrument_model")
INST_NAME_LABEL = RECOMMENDED_LABELS.get("instrument_name")
INST_TYPE_LABEL = RECOMMENDED_LABELS.get("instrument_type")
LOGO_IMAGE = Path(__file__).parents[1].joinpath("images/icon.png")
ENCODED_LOGO_IMAGE = base64.b64encode(open(LOGO_IMAGE, "rb").read()).decode()


# Utility Functions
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


@st.cache_data
def get_cached_dropdown_options(data_hash: str, base_data: pd.DataFrame, target_column: str) -> list:
    """
    Cached version of dropdown options processing for better performance.

    Args:
        data_hash: Hash of the base data for cache invalidation
        base_data: The unfiltered base data to get options from
        target_column: The column to get options for

    Returns:
        List of available options for the target column
    """
    if base_data is None or base_data.empty:
        return []

    if target_column in base_data.columns:
        col_data = base_data[target_column]
        return (
            col_data.dropna().drop_duplicates().sort_values().tolist()
            if col_data is not None and not col_data.empty
            else []
        )
    else:
        return []


def get_adaptive_dropdown_options(base_data: pd.DataFrame, target_column: str):
    """
    Get dropdown options for target_column that are compatible with current filter selections.

    Args:
        base_data: The unfiltered base data to get options from
        target_column: The column to get options for

    Returns:
        List of available options for the target column
    """
    if base_data is None or base_data.empty:
        return []

    # Start with all data
    filtered_data = base_data.copy()

    # Get current filter selections
    current_file_category = st.session_state.get("file_category")
    current_instrument_type = st.session_state.get(INST_TYPE_LABEL)
    current_instrument_model = st.session_state.get(INST_MODEL_LABEL)
    current_instrument_name = st.session_state.get(INST_NAME_LABEL)
    current_serial_number = st.session_state.get(SERIAL_NUMBER_LABEL)

    # Apply filters for all columns EXCEPT the target column
    if target_column != "file_category" and current_file_category:
        filtered_data = filtered_data[
            filtered_data["file_category"] == current_file_category
        ]

    if target_column != INST_TYPE_LABEL and current_instrument_type:
        filtered_data = filtered_data[
            filtered_data[INST_TYPE_LABEL] == current_instrument_type
        ]

    if target_column != INST_MODEL_LABEL and current_instrument_model:
        filtered_data = filtered_data[
            filtered_data[INST_MODEL_LABEL] == current_instrument_model
        ]

    if target_column != INST_NAME_LABEL and current_instrument_name:
        filtered_data = filtered_data[
            filtered_data[INST_NAME_LABEL] == current_instrument_name
        ]

    if target_column != SERIAL_NUMBER_LABEL and current_serial_number:
        filtered_data = filtered_data[
            filtered_data[SERIAL_NUMBER_LABEL] == current_serial_number
        ]

    # Get unique values for the target column from the filtered data
    return get_deduplicated_data_in_a_column(filtered_data, target_column)


# Event Handlers and Callbacks
def requery_data(trigger_type: str = "filter") -> None:
    """
    Unified function to handle all data requerying with loading messages.

    Args:
        trigger_type: Either "date" or "filter" to customize the loading message
    """
    # Get current filter values
    date_range = st.session_state.get("date")
    file_category = st.session_state.get("file_category")
    instrument_type = st.session_state.get(INST_TYPE_LABEL)
    instrument_model = st.session_state.get(INST_MODEL_LABEL)
    instrument_name = st.session_state.get(INST_NAME_LABEL)
    serial_number = st.session_state.get(SERIAL_NUMBER_LABEL)

    # Check if we have a valid date range
    if not date_range or len(date_range) != 2:
        return

    min_date = date_range[0]
    max_date = date_range[1]
    date_range_days = (max_date - min_date).days

    # Get the main content placeholder from session state
    main_content_placeholder = st.session_state.get("main_content_placeholder")

    # Show loading message with time estimate
    if main_content_placeholder:
        # Estimate loading time based on date range
        if date_range_days <= 30:
            time_estimate = "This should take 10-20 seconds."
        elif date_range_days <= 90:
            time_estimate = "This may take 20-40 seconds."
        elif date_range_days <= 365:
            time_estimate = "This may take 30-60 seconds."
        else:
            time_estimate = "This may take 1-2 minutes due to the large date range."

        # Customize message based on trigger type
        if trigger_type == "date":
            date_range_text = (
                f"{min_date.strftime('%Y-%m-%d')} to {max_date.strftime('%Y-%m-%d')}"
            )
            message = f"""
            🔄 **Querying data for {date_range_days} days ({date_range_text})**

            {time_estimate}

            *Tip: Shorter date ranges load faster!*
            """
        else:  # filter
            message = f"""
            🔄 **Updating results with current filters...**

            {time_estimate}

            *Filters are applied at the database level for optimal performance.*
            """

        with main_content_placeholder.container():
            st.info(message)

    # Requery with current filters
    try:
        min_date_str = date_range[0].strftime("%Y-%m-%d")
        max_date_str = date_range[1].strftime("%Y-%m-%d")

        init_data(
            min_date=min_date_str,
            max_date=max_date_str,
            file_category=file_category,
            instrument_type=instrument_type,
            instrument_model=instrument_model,
            instrument_name=instrument_name,
            serial_number=serial_number,
        )

        # Update dropdown options data when date range changes
        if trigger_type == "date":
            st.session_state["dropdown_options_data"] = st.session_state["data"].copy()

        # Update the display with new data
        val_changed()

    except Exception as e:
        if main_content_placeholder:
            with main_content_placeholder.container():
                st.error(f"Error querying data: {str(e)}")


def date_range_changed() -> None:
    """Handle date range changes with loading message and requerying."""
    requery_data(trigger_type="date")


def filter_changed() -> None:
    """Handle filter changes with loading message and requerying."""
    requery_data(trigger_type="filter")


# Business Logic Functions
@st.cache_data
def process_date_aggregation(data_hash: str, data: pd.DataFrame, min_date, max_date) -> pd.DataFrame:
    """
    Cached function to process date aggregation for better performance.

    Args:
        data_hash: Hash of the data for cache invalidation
        data: The filtered data from the database
        min_date: Minimum date for filling empty dates
        max_date: Maximum date for filling empty dates

    Returns:
        DataFrame with date and file count aggregation
    """
    # Use vectorized operations for better performance
    date_and_file_count = data['file_created_at'].value_counts().to_dict()
    fill_empty_dates(min_date, max_date, date_and_file_count)

    return pd.DataFrame(
        date_and_file_count.items(), columns=["Date", "Number of Files Uploaded"]
    )


def val_changed() -> None:
    """Base function that runs whenever a parameter, either date selection or a label, is changed."""
    data = st.session_state.get("data")
    date_range = st.session_state.get("date")

    if not date_range or len(date_range) != 2:
        return

    min_date = date_range[0]
    max_date = date_range[1]

    # Since data is already filtered by SQL query, we can use it directly
    # Use cached processing for better performance
    data_hash = str(hash(str(data.values.tobytes()) + str(min_date) + str(max_date)))
    date_and_file_count_df = process_date_aggregation(data_hash, data, min_date, max_date)
    data_in_target_range = data.to_dict('records')  # Convert to list of dicts efficiently

    # Get the main content placeholder from session state
    main_content_placeholder = st.session_state.get("main_content_placeholder")

    if len(date_and_file_count_df) > 0:
        # Clear the placeholder and display the chart
        if main_content_placeholder:
            main_content_placeholder.empty()  # Clear existing content first
            with main_content_placeholder.container():
                build_and_display_chart_and_text_info(
                    data,
                    date_and_file_count_df,
                    data_in_target_range,
                    max_date,
                    min_date,
                )
    else:
        # Clear the placeholder and show no data message
        if main_content_placeholder:
            main_content_placeholder.empty()  # Clear existing content first
            with main_content_placeholder.container():
                st.text(
                    f"No data found in given range {str(min_date)}-{str(max_date)} with the selected parameters."
                )


def main() -> None:
    """The main function of the streamlit app."""
    st.set_page_config(page_title="Instrument Tracking App", layout="wide")

    # Set styles from CSS file to better match TDP
    css_file_path = Path(__file__).parent / "style.css"
    css_content = css_file_path.read_text()
    st.html(f"<style>{css_content}/style>")

    # Create containers for different sections
    # This is necessary to avoid the title from being displayed last in the main page
    # after a filter is applied.
    header_container = st.container()
    main_content_container = st.container()

    # Store the main content container in session state so it can be accessed by val_changed
    st.session_state["main_content_placeholder"] = main_content_container

    # Display app title with icon in the header container
    with header_container:
        # Navigate from this file to the project root, then to images/icon.png
        html_content = f"""
        <div style="display: flex; align-items: center; gap: 15px; margin-bottom: 20px;">
            <img src="data:image/png;base64,{ENCODED_LOGO_IMAGE}" style="width: 50px; height: auto;">
            <h1 style="margin: 0; padding: 0;">Instrument Tracking App</h1>
        </div>
        """
        st.markdown(html_content, unsafe_allow_html=True)

        # Add an empty line below the title
        st.markdown("<br>", unsafe_allow_html=True)

    # Initialize session state for date range
    if "date" not in st.session_state:
        st.session_state["date"] = (
            date.today() - timedelta(days=90),  # Default to last 90 days
            date.today(),
        )

    # Initialize session state for view by month (default to True)
    if "bymonth" not in st.session_state:
        st.session_state["bymonth"] = True

    # Initialize data on first load
    if "data" not in st.session_state:
        # Show loading message
        with st.session_state["main_content_placeholder"].container():
            date_range_days = (st.session_state["date"][1] - st.session_state["date"][0]).days

            # Estimate loading time based on date range
            if date_range_days <= 30:
                time_estimate = "This should take 10-20 seconds."
            elif date_range_days <= 90:
                time_estimate = "This may take 20-40 seconds."
            elif date_range_days <= 365:
                time_estimate = "This may take 30-60 seconds."
            else:
                time_estimate = "This may take 1-2 minutes due to the large date range."

            st.info(
                f"""
            🔄 **Loading instrument tracking data for the last {date_range_days} days**

            {time_estimate}

            *You can adjust the date range in the sidebar after loading.*
            """
            )

        # Pass both min and max dates to init_data for optimized querying
        min_date = st.session_state["date"][0].strftime("%Y-%m-%d")
        max_date = st.session_state["date"][1].strftime("%Y-%m-%d")
        init_data(min_date, max_date)

        # Display results (val_changed will clear the loading message)
        val_changed()

    # Load unfiltered data for dropdown options (only once)
    if "dropdown_options_data" not in st.session_state:
        min_date = st.session_state["date"][0].strftime("%Y-%m-%d")
        max_date = st.session_state["date"][1].strftime("%Y-%m-%d")
        # Load data without any filters for dropdown options
        init_data(min_date, max_date)
        st.session_state["dropdown_options_data"] = st.session_state["data"].copy()

    data = st.session_state.get("data")
    dropdown_data = st.session_state.get("dropdown_options_data")

    # The rest of the main content will appear in the main content container
    with main_content_container:
        # This is where all the charts and data will be displayed
        pass  # The actual content is generated by val_changed()

    with st.sidebar:
        st.header("Define Uniqueness")
        st.selectbox(
            label="Select a unique label to see the unique instrument count",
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
            help=("File creation date"),
            on_change=date_range_changed,
            key="date",
        )
        st.selectbox(
            label="File Category",
            on_change=filter_changed,
            key="file_category",
            options=get_adaptive_dropdown_options(dropdown_data, "file_category"),
            index=None,
            placeholder="Select a file category",
        )
        st.selectbox(
            label="Instrument Type",
            help=(
                "Instrument category like 'Bioreactor', 'Plate Reader', "
                "'Cell Counter', etc."
            ),
            on_change=filter_changed,
            key=INST_TYPE_LABEL,
            options=get_adaptive_dropdown_options(dropdown_data, INST_TYPE_LABEL),
            index=None,
            placeholder="Select a instrument type",
        )
        st.selectbox(
            label="Instrument Model",
            help="Vendor defined instrument model name",
            on_change=filter_changed,
            key=INST_MODEL_LABEL,
            options=get_adaptive_dropdown_options(dropdown_data, INST_MODEL_LABEL),
            index=None,
            placeholder="Select a instrument model",
        )
        st.selectbox(
            label="Instrument Name",
            help="Customer defined human-readable instrument name",
            on_change=filter_changed,
            key=INST_NAME_LABEL,
            options=[
                name
                for name in get_adaptive_dropdown_options(
                    dropdown_data, INST_NAME_LABEL
                )
                if name
            ],
            index=None,
            placeholder="Select a instrument name",
        )
        st.selectbox(
            label="Serial Number",
            help="Serial number of the instrument",
            on_change=filter_changed,
            key=SERIAL_NUMBER_LABEL,
            options=get_adaptive_dropdown_options(dropdown_data, SERIAL_NUMBER_LABEL),
            index=None,
            placeholder="Select a instrument serial number",
        )
        st.toggle(
            label="View By Month",
            on_change=val_changed,
            key="bymonth",
        )


def build_and_display_chart_and_text_info(
    data,
    date_and_file_count_df: pd.DataFrame,
    data_in_target_range,
    max_date,
    min_date,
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
    st.dataframe(unique_instruments_details_df)


if __name__ == "__main__":
    main()
