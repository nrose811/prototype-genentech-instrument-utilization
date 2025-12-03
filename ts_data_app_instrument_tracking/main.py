import base64
from datetime import date, timedelta
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from ts_data_app_instrument_tracking.constants import EMPTY_VALUE, RECOMMENDED_LABELS
from ts_data_app_instrument_tracking.input_data import init_data
from ts_data_app_instrument_tracking.utils import fill_empty_dates

# Constants
SERIAL_NUMBER_LABEL = RECOMMENDED_LABELS.get("instrument_serial_number")
INST_MODEL_LABEL = RECOMMENDED_LABELS.get("instrument_model")
INST_NAME_LABEL = RECOMMENDED_LABELS.get("instrument_name")
INST_TYPE_LABEL = RECOMMENDED_LABELS.get("instrument_type")
INST_IDENTIFIER_LABEL = RECOMMENDED_LABELS.get("instrument_identifier")
DEFAULT_PLOT_BY_MONTH = False
DEFAULT_RELATIVE_DAY_BEFORE_TODAY = 30
MAX_DISPLAYED_FILES = 100  # Maximum number of files to display in the detailed table


@st.cache_data
def get_encoded_logo():
    """Cache the logo encoding to avoid repeated file I/O operations."""
    logo_path = Path(__file__).parents[1].joinpath("images/icon.png")
    return base64.b64encode(open(logo_path, "rb").read()).decode()


@st.cache_data
def get_css_content():
    """Cache CSS content to avoid repeated file I/O operations."""
    css_file_path = Path(__file__).parent / "style.css"
    return css_file_path.read_text()


def show_loading_message(
    message_type: str, date_range_days: int = None, date_range_text: str = None
):
    """
    Display a standardized loading message in the main content placeholder.

    Args:
        message_type: Type of loading message ("initial", "date", "filter")
        date_range_days: Number of days in the date range (for initial and date types)
        date_range_text: Formatted date range string (for date type)
    """
    main_content_placeholder = st.session_state.get("main_content_placeholder")
    if not main_content_placeholder:
        return

    # Common performance guidance
    performance_info = """
        The loading time varies based on the number of files in the selected range.

        <1000 files should take just a few seconds.

        10k files might take 10-30 seconds.

        100k files might take couple minutes.
    """

    # Generate message based on type
    if message_type == "initial":
        message = f"""
🔄 **Loading instrument tracking data for the last {date_range_days} days**
{performance_info}
*You can adjust the date range in the sidebar after loading.*
        """
    elif message_type == "date":
        message = f"""
🔄 **Querying data for {date_range_days} days ({date_range_text})**
{performance_info}
*Tip: Shorter date ranges load faster!*
        """
    elif message_type == "filter":
        message = f"""
🔄 **Updating results with current filters...**
{performance_info}
*Filters are applied at the database level for optimal performance.*
        """
    else:
        message = "🔄 **Loading data...**"

    with main_content_placeholder.container():
        st.info(message.strip())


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
    current_source_type = st.session_state.get("source_type")
    current_file_category = st.session_state.get("file_category")
    current_instrument_type = st.session_state.get(INST_TYPE_LABEL)
    current_instrument_model = st.session_state.get(INST_MODEL_LABEL)
    current_instrument_name = st.session_state.get(INST_NAME_LABEL)
    current_serial_number = st.session_state.get(SERIAL_NUMBER_LABEL)
    current_identifier = st.session_state.get(INST_IDENTIFIER_LABEL)

    # Apply filters for all columns EXCEPT the target column
    if target_column != "source_type" and current_source_type:
        filtered_data = filtered_data[
            filtered_data["source_type"] == current_source_type
        ]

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

    if target_column != INST_IDENTIFIER_LABEL and current_identifier:
        filtered_data = filtered_data[
            filtered_data[INST_IDENTIFIER_LABEL] == current_identifier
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
    source_type = st.session_state.get("source_type")
    file_category = st.session_state.get("file_category")
    instrument_type = st.session_state.get(INST_TYPE_LABEL)
    instrument_model = st.session_state.get(INST_MODEL_LABEL)
    instrument_name = st.session_state.get(INST_NAME_LABEL)
    serial_number = st.session_state.get(SERIAL_NUMBER_LABEL)
    identifier = st.session_state.get(INST_IDENTIFIER_LABEL)

    # Check if we have a valid date range
    if not date_range or len(date_range) != 2:
        return

    # Get the main content placeholder
    main_content_placeholder = st.session_state.get("main_content_placeholder")

    # Show loading message using generalized function
    min_date, max_date = date_range
    date_range_days = (max_date - min_date).days

    if trigger_type == "date":
        date_range_text = (
            f"{min_date.strftime('%Y-%m-%d')} to {max_date.strftime('%Y-%m-%d')}"
        )
        show_loading_message("date", date_range_days, date_range_text)
    else:  # filter
        show_loading_message("filter")

    # Requery with current filters
    try:
        min_date_str = date_range[0].strftime("%Y-%m-%d")
        max_date_str = date_range[1].strftime("%Y-%m-%d")

        init_data(
            min_date=min_date_str,
            max_date=max_date_str,
            source_type=source_type,
            file_category=file_category,
            instrument_type=instrument_type,
            instrument_model=instrument_model,
            instrument_name=instrument_name,
            serial_number=serial_number,
            identifier=identifier,
        )

        # Update dropdown options data when date range changes or on first load
        if trigger_type == "date" or "dropdown_options_data" not in st.session_state:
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
def val_changed() -> None:
    """Base function that runs whenever a parameter, either date selection or a label, is changed."""
    data = st.session_state.get("data")
    date_range = st.session_state.get("date")

    if not date_range or len(date_range) != 2:
        return

    min_date = date_range[0]
    max_date = date_range[1]

    # Get the main content placeholder from session state
    main_content_placeholder = st.session_state.get("main_content_placeholder")

    # Check if data is empty or file_created_at column doesn't exist
    if data is None or data.empty or "file_created_at" not in data.columns:
        # Clear the placeholder and show no data message
        if main_content_placeholder:
            with main_content_placeholder.container():
                st.text(
                    f"No data found in given range {str(min_date)}-{str(max_date)} with the selected parameters."
                )
        return

    # Since data is already filtered by SQL query, we can use it directly
    # Use vectorized operations for better performance
    date_and_file_count = data["file_created_at"].value_counts().to_dict()
    fill_empty_dates(min_date, max_date, date_and_file_count)
    date_and_file_count_df = pd.DataFrame(
        date_and_file_count.items(), columns=["Date", "Number of Files Uploaded"]
    )

    if len(date_and_file_count_df) > 0:
        # Clear the placeholder and display the chart
        if main_content_placeholder:
            with main_content_placeholder.container():
                build_and_display_chart_and_text_info(
                    data,
                    date_and_file_count_df,
                    max_date,
                    min_date,
                )
    else:
        # Clear the placeholder and show no data message
        if main_content_placeholder:
            with main_content_placeholder.container():
                st.text(
                    f"No data found in given range {str(min_date)}-{str(max_date)} with the selected parameters."
                )


def build_and_display_chart_and_text_info(
    data,
    date_and_file_count_df: pd.DataFrame,
    max_date,
    min_date,
) -> None:
    """
    Builds and displays both charts and text information.

    Args:
        data: pandas.DataFrame containing the queried data from file_info and file_attributes
        date_data_val: pandas.DataFrame containing the data for the graph
    """
    maximum_num_files = (
        0
        if len(date_and_file_count_df.get("Number of Files Uploaded")) == 0
        else max(date_and_file_count_df.get("Number of Files Uploaded"))
    )
    date_range = max_date - min_date
    if st.session_state.get("bymonth"):
        # Use vectorized operations for better performance
        # Ensure Date column is datetime type for .dt accessor
        if not pd.api.types.is_datetime64_any_dtype(date_and_file_count_df["Date"]):
            date_and_file_count_df["Date"] = pd.to_datetime(
                date_and_file_count_df["Date"]
            )

        date_and_file_count_df["Month"] = date_and_file_count_df["Date"].dt.strftime(
            "%Y/%m"
        )
        months_val = (
            date_and_file_count_df.groupby("Month")["Number of Files Uploaded"]
            .sum()
            .reset_index()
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
                        else alt.Axis()  # Show default y-axis when > 10 files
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
                        else alt.Axis()  # Show default y-axis when > 10 files
                        # There is currently a bug in altair that breaks the "tickMinStep" parameter
                        # If that bug is ever fixed, replace this logic with tickMinStep = 1
                    ),
                ),
            )
        )
    file_count = sum(date_and_file_count_df.get("Number of Files Uploaded"))

    # Use the original data directly instead of recreating DataFrame
    dataframe_in_target_range = data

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

    # For performance, only display top N most recent files
    unique_instruments_details_df = dataframe_in_target_range.replace(EMPTY_VALUE, "")
    unique_instruments_details_df = (
        unique_instruments_details_df.sort_values(by="file_created_at", ascending=False)
        .head(MAX_DISPLAYED_FILES)  # Limit to top N most recent files
        .reset_index(drop=True)
    )

    # Show user-friendly message about data limitation
    total_files = len(dataframe_in_target_range)
    if total_files > MAX_DISPLAYED_FILES:
        message = f"""
            **Performance Optimization**: For faster loading, we're showing the {MAX_DISPLAYED_FILES} most recent files out of {total_files} total files in the table below. All {total_files} files are included in the charts and metrics above. \n
💡**Tip**: Use filters to narrow down results if you need to see specific files.
        """
        st.info(message.strip())
    else:
        st.info(f"📋 Showing all {total_files} files that match your current filters.")

    st.dataframe(unique_instruments_details_df)


# Main Function (Entry Point)
def main() -> None:
    """The main function of the streamlit app."""
    st.set_page_config(page_title="Instrument Tracking App", layout="wide")

    # Set styles from CSS file to better match TDP (cached)
    css_content = get_css_content()
    st.html(f"<style>{css_content}/style>")

    # Create containers for different sections
    # This is necessary to avoid the title from being displayed last in the main page
    # after a filter is applied.
    header_container = st.container()
    main_content_container = st.container()

    # Create a placeholder for the main content that can be easily cleared
    if "main_content_placeholder" not in st.session_state:
        with main_content_container:
            st.session_state["main_content_placeholder"] = st.empty()

    # Store both the container and placeholder in session state
    st.session_state["main_content_container"] = main_content_container

    # Display app title with icon in the header container
    with header_container:
        # Navigate from this file to the project root, then to images/icon.png
        encoded_logo = get_encoded_logo()
        html_content = f"""
        <div style="display: flex; align-items: center; gap: 15px; margin-bottom: 20px;">
            <img src="data:image/png;base64,{encoded_logo}" style="width: 50px; height: auto;">
            <h1 style="margin: 0; padding: 0;">Instrument Tracking App</h1>
        </div>
        """
        st.markdown(html_content, unsafe_allow_html=True)

        # Add an empty line below the title
        st.markdown("<br>", unsafe_allow_html=True)

    # Initialize session state and data
    if "bymonth" not in st.session_state:
        st.session_state["bymonth"] = DEFAULT_PLOT_BY_MONTH
    if "data" not in st.session_state:
        st.session_state["date"] = (
            date.today() - timedelta(days=DEFAULT_RELATIVE_DAY_BEFORE_TODAY),
            date.today(),
        )
        st.session_state["data"] = pd.DataFrame()
        st.session_state["dropdown_options_data"] = pd.DataFrame()

        main_content_placeholder = st.session_state.get("main_content_placeholder")
        if main_content_placeholder:
            with main_content_placeholder.container():
                st.info(
                    """
👋 **Welcome to the Instrument Tracking App!**

To get started, please select one or more filter conditions from the sidebar:
- **Date Range**: Choose the time period you want to analyze
- **Source Type**: Filter by data source
- **File Category**: Filter by file type
- **Instrument filters**: Filter by type, model, name, serial number, or identifier

Once you've selected your filters, the app will load and display the relevant data.
                """.strip()
                )
    dropdown_data = st.session_state.get("dropdown_options_data")

    # Create sidebar navigation - always visible
    with st.sidebar:
        st.header("Define Uniqueness")
        st.selectbox(
            label="Select a unique label to see the unique instrument count",
            help="The selected label should have values unique per instrument.",
            on_change=val_changed,
            key="unique_label",
            options=[SERIAL_NUMBER_LABEL, INST_NAME_LABEL, INST_IDENTIFIER_LABEL],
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
            label="Source Type",
            help="The source system or method that generated the file",
            on_change=filter_changed,
            key="source_type",
            options=get_adaptive_dropdown_options(dropdown_data, "source_type"),
            index=None,
            placeholder="Select a source type",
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
        st.selectbox(
            label="Instrument Identifier",
            help="Unique identifier for the instrument",
            on_change=filter_changed,
            key=INST_IDENTIFIER_LABEL,
            options=get_adaptive_dropdown_options(dropdown_data, INST_IDENTIFIER_LABEL),
            index=None,
            placeholder="Select an instrument identifier",
        )
        st.toggle(
            label="View By Month",
            on_change=val_changed,
            key="bymonth",
        )

    # Check for load errors and display them
    if "load_error" in st.session_state:
        main_content_placeholder = st.session_state.get("main_content_placeholder")
        if main_content_placeholder:
            with main_content_placeholder.container():
                st.error(f"Error loading data: {st.session_state['load_error']}")
        del st.session_state["load_error"]

    # Show Load Data button only when there's no data loaded
    data = st.session_state.get("data")
    if data is None or data.empty:
        with main_content_container:
            st.button(
                label="Load Data",
                help="Load instrument tracking data for selected date range and filters.",
                on_click=manual_load_data,
                key="load_data_btn",
            )
    else:
        # Data is loaded, display it
        val_changed()


def get_selected_date_range_days():
    """Return the number of days in the selected date range from session state."""
    return (st.session_state["date"][1] - st.session_state["date"][0]).days


def manual_load_data():
    """Manual data loading for when auto-load is disabled."""
    min_date = st.session_state["date"][0].strftime("%Y-%m-%d")
    max_date = st.session_state["date"][1].strftime("%Y-%m-%d")
    try:
        init_data(min_date, max_date)
        st.session_state["dropdown_options_data"] = st.session_state["data"].copy()
    except Exception as e:
        # Store error in session state to display after rerun
        st.session_state["load_error"] = str(e)
