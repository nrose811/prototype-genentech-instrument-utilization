import base64
from datetime import date, timedelta
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from ts_data_app_instrument_tracking.constants import (
    DEVELOPMENT_MODE,
    EMPTY_VALUE,
    RECOMMENDED_LABELS,
)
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
    # Close alert modal if it's open (to prevent conflicts with chart changes)
    if "show_alert_modal" in st.session_state:
        st.session_state["show_alert_modal"] = False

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


def generate_utilization_insights(
    data: pd.DataFrame,
    date_and_file_count_df: pd.DataFrame,
    selected_instrument: str = None,
) -> list:
    """
    Analyze data to detect trends and anomalies in instrument utilization.

    Args:
        data: Full dataset with instrument and file information
        date_and_file_count_df: Aggregated file counts by date
        selected_instrument: The currently selected instrument filter (or None for all)

    Returns:
        List of insight strings to display
    """
    insights = []

    if data.empty or date_and_file_count_df.empty:
        return insights

    # Calculate basic statistics
    total_files = len(data)
    date_range_days = (data["file_created_at"].max() - data["file_created_at"].min()).days + 1
    avg_files_per_day = total_files / max(date_range_days, 1)

    # Insight 1: Overall activity level
    if selected_instrument == "All Instruments" or selected_instrument is None:
        unique_instruments = data[INST_IDENTIFIER_LABEL].nunique()
        if avg_files_per_day > 10:
            insights.append(f"🔥 **High Activity**: Averaging {avg_files_per_day:.1f} files/day across {unique_instruments} instruments")
        elif avg_files_per_day < 2:
            insights.append(f"📉 **Low Activity**: Only {avg_files_per_day:.1f} files/day on average across {unique_instruments} instruments")
    else:
        if avg_files_per_day > 5:
            insights.append(f"🔥 **High Activity**: This instrument averages {avg_files_per_day:.1f} files/day")
        elif avg_files_per_day < 0.5:
            insights.append(f"⚠️ **Low Utilization**: Only {avg_files_per_day:.1f} files/day - instrument may be underutilized")

    # Insight 2: Detect days with zero activity
    if len(date_and_file_count_df) > 0:
        zero_activity_days = len(date_and_file_count_df[date_and_file_count_df["Number of Files Uploaded"] == 0])
        if zero_activity_days > 0:
            zero_pct = (zero_activity_days / len(date_and_file_count_df)) * 100
            if zero_pct > 30:
                insights.append(f"⚠️ **Idle Days**: {zero_activity_days} days ({zero_pct:.0f}%) with no file uploads")

    # Insight 3: Detect spikes (days with unusually high activity)
    if len(date_and_file_count_df) > 3:
        file_counts = date_and_file_count_df["Number of Files Uploaded"]
        mean_count = file_counts.mean()
        std_count = file_counts.std()

        if std_count > 0:
            spikes = date_and_file_count_df[file_counts > mean_count + 2 * std_count]
            if len(spikes) > 0:
                max_spike_date = spikes.loc[spikes["Number of Files Uploaded"].idxmax(), "Date"]
                max_spike_count = spikes["Number of Files Uploaded"].max()
                insights.append(f"📈 **Activity Spike**: {int(max_spike_count)} files on {max_spike_date} (significantly above average)")

    # Insight 4: Trend detection (increasing or decreasing over time)
    if len(date_and_file_count_df) > 7:
        # Split data into first half and second half
        mid_point = len(date_and_file_count_df) // 2
        first_half_avg = date_and_file_count_df.iloc[:mid_point]["Number of Files Uploaded"].mean()
        second_half_avg = date_and_file_count_df.iloc[mid_point:]["Number of Files Uploaded"].mean()

        if second_half_avg > first_half_avg * 1.5:
            pct_increase = ((second_half_avg - first_half_avg) / first_half_avg) * 100
            insights.append(f"📊 **Increasing Trend**: Activity increased {pct_increase:.0f}% in recent period")
        elif second_half_avg < first_half_avg * 0.5:
            pct_decrease = ((first_half_avg - second_half_avg) / first_half_avg) * 100
            insights.append(f"📊 **Decreasing Trend**: Activity decreased {pct_decrease:.0f}% in recent period")

    # Insight 5: Most active instrument type (only for "All Instruments" view)
    if (selected_instrument == "All Instruments" or selected_instrument is None) and INST_TYPE_LABEL in data.columns:
        type_counts = data.groupby(INST_TYPE_LABEL).size().sort_values(ascending=False)
        if len(type_counts) > 0:
            top_type = type_counts.index[0]
            top_count = type_counts.iloc[0]
            top_pct = (top_count / total_files) * 100
            if top_pct > 40:
                insights.append(f"🎯 **Dominant Type**: {top_type} accounts for {top_pct:.0f}% of all files ({top_count} files)")

    # Insight 6: Source type distribution
    if "source_type" in data.columns:
        source_counts = data["source_type"].value_counts()
        if len(source_counts) > 1:
            top_source = source_counts.index[0]
            top_source_pct = (source_counts.iloc[0] / total_files) * 100
            if top_source_pct > 70:
                insights.append(f"📁 **Primary Source**: {top_source_pct:.0f}% of files from {top_source}")

    # If no insights were generated, add a default message
    if len(insights) == 0:
        insights.append("✅ **Steady Activity**: No significant anomalies or trends detected")

    return insights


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
    st.subheader("📊 File Upload Trends")

    # Get the selected instrument from sidebar filter (if any)
    selected_instrument = st.session_state.get(INST_IDENTIFIER_LABEL, None)

    # Check if individual instrument view is enabled
    individual_view = st.session_state.get("individual_instrument_view", False)

    # If individual view is enabled, check chart type
    if individual_view:
        chart_type = st.session_state.get("chart_type", "Line/Bar Chart")

        if chart_type == "Heatmap":
            # Build heatmap for all instruments
            _build_heatmap_chart(
                data=data,
                min_date=min_date,
                max_date=max_date,
            )
        else:
            # Build line/bar chart for selected instruments
            selected_instruments_list = st.session_state.get("selected_instruments", [])

            # If no instruments selected, show a message
            if not selected_instruments_list:
                st.warning("⚠️ Please select at least one instrument to display in the chart.")
                return

            # Build chart for individual instruments
            _build_individual_instruments_chart(
                data=data,
                min_date=min_date,
                max_date=max_date,
                selected_instruments=selected_instruments_list,
            )
    else:
        # Build aggregate chart (existing logic)
        _build_aggregate_chart(
            data=data,
            date_and_file_count_df=date_and_file_count_df,
            min_date=min_date,
            max_date=max_date,
            selected_instrument=selected_instrument,
        )


def _build_aggregate_chart(
    data,
    date_and_file_count_df: pd.DataFrame,
    min_date,
    max_date,
    selected_instrument: str = None,
) -> None:
    """Build and display the aggregate chart (existing behavior)."""
    maximum_num_files = (
        0
        if len(date_and_file_count_df.get("Number of Files Uploaded")) == 0
        else max(date_and_file_count_df.get("Number of Files Uploaded"))
    )
    date_range = max_date - min_date

    # Create chart title based on selected instrument from sidebar
    if selected_instrument:
        chart_title = f"Files Uploaded Over Time - {selected_instrument}"
    else:
        chart_title = "Files Uploaded Over Time"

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
                    title="Month",
                    axis=alt.Axis(
                        labelFontSize=14,
                        titleFontSize=16,
                        titleFontWeight="bold",
                        labelColor="#000000",
                        titleColor="#000000"
                    )
                ),
                alt.Y(
                    "Number of Files Uploaded",
                    axis=(
                        (alt.Axis(
                            tickCount=maximum_num_files,
                            labelFontSize=14,
                            titleFontSize=16,
                            titleFontWeight="bold",
                            labelColor="#000000",
                            titleColor="#000000"
                        ))
                        if maximum_num_files <= 10
                        else alt.Axis(
                            labelFontSize=14,
                            titleFontSize=16,
                            titleFontWeight="bold",
                            labelColor="#000000",
                            titleColor="#000000"
                        )  # Show default y-axis when > 10 files
                        # There is currently a bug in altair that breaks the "tickMinStep" parameter
                        # If that bug is ever fixed, replace this logic with tickMinStep = 1
                    ),
                ),
            )
            .properties(title=chart_title)
        )
    else:
        altair_chart = (
            alt.Chart(date_and_file_count_df)
            .mark_line(interpolate="monotone")
            .encode(
                alt.X(
                    "Date",
                    axis=alt.Axis(
                        format="%Y-%m-%d",
                        tickCount=date_range.days,
                        labelFontSize=14,
                        titleFontSize=16,
                        titleFontWeight="bold",
                        labelColor="#000000",
                        titleColor="#000000"
                    ),
                    title="Date"
                ),
                alt.Y(
                    "Number of Files Uploaded",
                    axis=(
                        (alt.Axis(
                            tickCount=maximum_num_files,
                            labelFontSize=14,
                            titleFontSize=16,
                            titleFontWeight="bold",
                            labelColor="#000000",
                            titleColor="#000000"
                        ))
                        if maximum_num_files <= 10
                        else alt.Axis(
                            labelFontSize=14,
                            titleFontSize=16,
                            titleFontWeight="bold",
                            labelColor="#000000",
                            titleColor="#000000"
                        )  # Show default y-axis when > 10 files
                        # There is currently a bug in altair that breaks the "tickMinStep" parameter
                        # If that bug is ever fixed, replace this logic with tickMinStep = 1
                    ),
                ),
            )
            .properties(title=chart_title)
        )
    file_count = sum(date_and_file_count_df.get("Number of Files Uploaded"))

    # Use the original data directly instead of recreating DataFrame
    dataframe_in_target_range = data

    if maximum_num_files > 0:
        st.altair_chart(altair_chart, width='stretch')

    # Add Utilization Insights section directly under the chart
    st.subheader("💡 Utilization Insights")

    # Generate insights based on the filtered data
    insights = generate_utilization_insights(
        data=data,
        date_and_file_count_df=date_and_file_count_df,
        selected_instrument=selected_instrument,
    )

    # Display insights in an info box
    if insights:
        insights_text = "\n\n".join([f"• {insight}" for insight in insights])
        st.info(insights_text)

    # Show instrument details if a specific instrument is selected from sidebar
    if selected_instrument and not data.empty:
        instrument_info = data.iloc[0]  # Get first row for instrument details
        st.info(
            f"**Instrument Details:** "
            f"{instrument_info.get(INST_TYPE_LABEL, 'N/A')} - "
            f"{instrument_info.get(INST_MODEL_LABEL, 'N/A')} | "
            f"Name: {instrument_info.get(INST_NAME_LABEL, 'N/A')} | "
            f"Serial: {instrument_info.get(SERIAL_NUMBER_LABEL, 'N/A')}"
        )

    # Display metrics in blue info boxes in the same row
    col1, col2 = st.columns(2)

    # Calculate unique instrument count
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

        with col1:
            st.info(f"**Unique Instrument Count:** {instrument_count}")

        # Show the dataframe below the metrics
        st.dataframe(unique_label_count_df)
    else:
        with col1:
            st.info("**Unique Instrument Count:** N/A")

    with col2:
        st.info(f"**File Count:** {file_count:,}")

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


def _build_individual_instruments_chart(
    data,
    min_date,
    max_date,
    selected_instruments: list,
) -> None:
    """Build and display chart with individual instrument trendlines."""
    # Filter data to only include selected instruments
    filtered_data = data[data[INST_IDENTIFIER_LABEL].isin(selected_instruments)]

    if filtered_data.empty:
        st.warning("⚠️ No data available for the selected instruments.")
        return

    # Prepare data for charting
    # Group by date and instrument to get file counts
    if st.session_state.get("bymonth"):
        # Monthly view - create stacked bar chart
        # Ensure file_created_at is datetime
        filtered_data = filtered_data.copy()
        if not pd.api.types.is_datetime64_any_dtype(filtered_data["file_created_at"]):
            filtered_data["file_created_at"] = pd.to_datetime(filtered_data["file_created_at"])

        # Create Month column
        filtered_data["Month"] = filtered_data["file_created_at"].dt.strftime("%Y/%m")

        # Group by Month and Instrument
        monthly_data = (
            filtered_data.groupby(["Month", INST_IDENTIFIER_LABEL])
            .size()
            .reset_index(name="Number of Files Uploaded")
        )

        # Create stacked bar chart
        chart = (
            alt.Chart(monthly_data)
            .mark_bar()
            .encode(
                x=alt.X(
                    "Month:N",
                    title="Month",
                    axis=alt.Axis(
                        labelFontSize=14,
                        titleFontSize=16,
                        titleFontWeight="bold",
                        labelColor="#000000",
                        titleColor="#000000"
                    )
                ),
                y=alt.Y(
                    "Number of Files Uploaded:Q",
                    title="Number of Files Uploaded",
                    axis=alt.Axis(
                        labelFontSize=14,
                        titleFontSize=16,
                        titleFontWeight="bold",
                        labelColor="#000000",
                        titleColor="#000000"
                    )
                ),
                color=alt.Color(
                    f"{INST_IDENTIFIER_LABEL}:N",
                    title="Instrument",
                    legend=alt.Legend(
                        orient="right",
                        titleFontSize=14,
                        labelFontSize=12
                    )
                ),
                tooltip=[
                    alt.Tooltip("Month:N", title="Month"),
                    alt.Tooltip(f"{INST_IDENTIFIER_LABEL}:N", title="Instrument"),
                    alt.Tooltip("Number of Files Uploaded:Q", title="Files"),
                ]
            )
            .properties(
                title="Files Uploaded Over Time by Instrument (Monthly - Stacked)",
                height=400
            )
        )
    else:
        # Daily view - create multi-line chart
        # Ensure file_created_at is datetime type
        filtered_data_copy = filtered_data.copy()
        if not pd.api.types.is_datetime64_any_dtype(filtered_data_copy["file_created_at"]):
            filtered_data_copy["file_created_at"] = pd.to_datetime(filtered_data_copy["file_created_at"])

        # Normalize to date only (remove time component) for consistent grouping
        filtered_data_copy["file_created_at"] = filtered_data_copy["file_created_at"].dt.normalize()

        # Group by date and instrument
        daily_data = (
            filtered_data_copy.groupby(["file_created_at", INST_IDENTIFIER_LABEL])
            .size()
            .reset_index(name="Number of Files Uploaded")
        )

        # Fill in missing dates for each instrument
        # Normalize min_date and max_date to ensure they're datetime64[ns]
        min_date_normalized = pd.to_datetime(min_date).normalize()
        max_date_normalized = pd.to_datetime(max_date).normalize()
        date_range = pd.date_range(start=min_date_normalized, end=max_date_normalized, freq='D')

        all_combinations = pd.MultiIndex.from_product(
            [date_range, selected_instruments],
            names=["file_created_at", INST_IDENTIFIER_LABEL]
        ).to_frame(index=False)

        # Merge with actual data and fill missing values with 0
        daily_data = all_combinations.merge(
            daily_data,
            on=["file_created_at", INST_IDENTIFIER_LABEL],
            how="left"
        ).fillna(0)

        # Create multi-line chart
        date_range_days = (max_date - min_date).days
        chart = (
            alt.Chart(daily_data)
            .mark_line(interpolate="monotone", point=True)
            .encode(
                x=alt.X(
                    "file_created_at:T",
                    title="Date",
                    axis=alt.Axis(
                        format="%Y-%m-%d",
                        tickCount=min(date_range_days, 20),
                        labelFontSize=14,
                        titleFontSize=16,
                        titleFontWeight="bold",
                        labelColor="#000000",
                        titleColor="#000000"
                    )
                ),
                y=alt.Y(
                    "Number of Files Uploaded:Q",
                    title="Number of Files Uploaded",
                    axis=alt.Axis(
                        labelFontSize=14,
                        titleFontSize=16,
                        titleFontWeight="bold",
                        labelColor="#000000",
                        titleColor="#000000"
                    )
                ),
                color=alt.Color(
                    f"{INST_IDENTIFIER_LABEL}:N",
                    title="Instrument",
                    legend=alt.Legend(
                        orient="right",
                        titleFontSize=14,
                        labelFontSize=12
                    )
                ),
                tooltip=[
                    alt.Tooltip("file_created_at:T", title="Date", format="%Y-%m-%d"),
                    alt.Tooltip(f"{INST_IDENTIFIER_LABEL}:N", title="Instrument"),
                    alt.Tooltip("Number of Files Uploaded:Q", title="Files"),
                ]
            )
            .properties(
                title="Files Uploaded Over Time by Instrument (Daily)",
                height=400
            )
        )

    # Display the chart
    st.altair_chart(chart, width='stretch')

    # Add Utilization Insights section directly under the chart
    st.subheader("💡 Utilization Insights")

    total_files = len(filtered_data)
    num_instruments = len(selected_instruments)

    # Create insights text with metrics
    insights_parts = [
        f"**Selected Instruments:** {num_instruments}",
        f"**Total Files:** {total_files:,}",
    ]

    # Add average files per instrument
    if num_instruments > 0:
        avg_files_per_instrument = total_files / num_instruments
        insights_parts.append(f"**Average Files per Instrument:** {avg_files_per_instrument:.1f}")

    # Find most active instrument
    instrument_breakdown = (
        filtered_data.groupby(INST_IDENTIFIER_LABEL)
        .size()
        .reset_index(name="File Count")
        .sort_values("File Count", ascending=False)
    )

    if not instrument_breakdown.empty:
        top_instrument = instrument_breakdown.iloc[0]
        top_instrument_name = top_instrument[INST_IDENTIFIER_LABEL]
        top_instrument_count = top_instrument["File Count"]
        top_instrument_pct = (top_instrument_count / total_files) * 100
        insights_parts.append(
            f"**Most Active Instrument:** {top_instrument_name} ({top_instrument_count:,} files, {top_instrument_pct:.1f}%)"
        )

    # Display insights
    insights_text = "\n\n".join([f"• {part}" for part in insights_parts])
    st.info(insights_text)

    # Show breakdown by instrument (already calculated above)
    st.subheader("📊 Files by Instrument")
    st.dataframe(instrument_breakdown, width='stretch')

    # Show recent files table
    st.subheader("📋 Recent Files")
    recent_files = (
        filtered_data.sort_values(by="file_created_at", ascending=False)
        .head(MAX_DISPLAYED_FILES)
        .reset_index(drop=True)
    )

    total_files_count = len(filtered_data)
    if total_files_count > MAX_DISPLAYED_FILES:
        st.info(
            f"**Performance Optimization**: Showing the {MAX_DISPLAYED_FILES} most recent files "
            f"out of {total_files_count} total files. All files are included in the chart above."
        )
    else:
        st.info(f"📋 Showing all {total_files_count} files.")

    st.dataframe(recent_files)


def _build_heatmap_chart(
    data: pd.DataFrame,
    min_date: datetime,
    max_date: datetime,
) -> None:
    """
    Build a heatmap showing number of files per instrument per week.

    Args:
        data: DataFrame containing file upload data
        min_date: Minimum date for filtering
        max_date: Maximum date for filtering
    """
    if data.empty:
        st.warning("⚠️ No data available for the selected date range.")
        return

    # Ensure file_created_at is datetime
    data_copy = data.copy()
    data_copy["file_created_at"] = pd.to_datetime(data_copy["file_created_at"])

    # Convert min_date and max_date to datetime for comparison
    min_datetime = pd.to_datetime(min_date)
    max_datetime = pd.to_datetime(max_date)

    # Filter data by date range
    filtered_data = data_copy[
        (data_copy["file_created_at"] >= min_datetime) & (data_copy["file_created_at"] <= max_datetime)
    ].copy()

    if filtered_data.empty:
        st.warning("⚠️ No data available for the selected date range.")
        return

    # Add week column (ISO week format: YYYY-Www)
    filtered_data["week"] = filtered_data["file_created_at"].dt.strftime("%Y-W%U")

    # Group by week and instrument
    heatmap_data = (
        filtered_data.groupby(["week", INST_IDENTIFIER_LABEL])
        .size()
        .reset_index(name="File Count")
    )

    # Create the heatmap
    heatmap = (
        alt.Chart(heatmap_data)
        .mark_rect()
        .encode(
            x=alt.X(
                "week:O",
                title="Week",
                axis=alt.Axis(
                    labelAngle=-45,
                    labelFontSize=14,
                    titleFontSize=16,
                    titleFontWeight="bold",
                    labelColor="#000000",
                    titleColor="#000000"
                ),
            ),
            y=alt.Y(
                f"{INST_IDENTIFIER_LABEL}:N",
                title="Instrument",
                sort=alt.EncodingSortField(field="File Count", op="sum", order="descending"),
                axis=alt.Axis(
                    labelFontSize=14,
                    titleFontSize=16,
                    titleFontWeight="bold",
                    labelColor="#000000",
                    titleColor="#000000"
                ),
            ),
            color=alt.Color(
                "File Count:Q",
                scale=alt.Scale(scheme="blues"),
                legend=alt.Legend(
                    title="Files Uploaded",
                    titleFontSize=14,
                    labelFontSize=12
                ),
            ),
            tooltip=[
                alt.Tooltip("week:O", title="Week"),
                alt.Tooltip(f"{INST_IDENTIFIER_LABEL}:N", title="Instrument"),
                alt.Tooltip("File Count:Q", title="Files"),
            ],
        )
        .properties(
            title="Files Uploaded Per Instrument Per Week (Heatmap)",
            height=max(400, len(heatmap_data[INST_IDENTIFIER_LABEL].unique()) * 20),
        )
    )

    # Display the chart
    st.altair_chart(heatmap, use_container_width=True)

    # Add Utilization Insights section
    st.subheader("💡 Utilization Insights")

    total_files = len(filtered_data)
    num_instruments = filtered_data[INST_IDENTIFIER_LABEL].nunique()
    num_weeks = heatmap_data["week"].nunique()

    # Create insights
    insights_parts = [
        f"**Total Instruments:** {num_instruments}",
        f"**Total Files:** {total_files:,}",
        f"**Weeks in Range:** {num_weeks}",
    ]

    # Calculate average files per week
    if num_weeks > 0:
        avg_files_per_week = total_files / num_weeks
        insights_parts.append(f"**Average Files per Week:** {avg_files_per_week:.1f}")

    # Find busiest week
    week_totals = heatmap_data.groupby("week")["File Count"].sum().reset_index()
    if not week_totals.empty:
        busiest_week = week_totals.loc[week_totals["File Count"].idxmax()]
        insights_parts.append(
            f"**Busiest Week:** {busiest_week['week']} ({busiest_week['File Count']:,} files)"
        )

    # Find most active instrument
    instrument_totals = heatmap_data.groupby(INST_IDENTIFIER_LABEL)["File Count"].sum().reset_index()
    if not instrument_totals.empty:
        most_active = instrument_totals.loc[instrument_totals["File Count"].idxmax()]
        most_active_pct = (most_active["File Count"] / total_files) * 100
        insights_parts.append(
            f"**Most Active Instrument:** {most_active[INST_IDENTIFIER_LABEL]} ({most_active['File Count']:,} files, {most_active_pct:.1f}%)"
        )

    # Display insights
    insights_text = "\n\n".join([f"• {part}" for part in insights_parts])
    st.info(insights_text)

    # Show summary table
    st.subheader("📊 Summary by Instrument")
    summary_table = (
        heatmap_data.groupby(INST_IDENTIFIER_LABEL)["File Count"]
        .agg(["sum", "mean", "max"])
        .reset_index()
    )
    summary_table.columns = [INST_IDENTIFIER_LABEL, "Total Files", "Avg Files/Week", "Max Files/Week"]
    summary_table = summary_table.sort_values("Total Files", ascending=False)
    summary_table["Avg Files/Week"] = summary_table["Avg Files/Week"].round(1)
    st.dataframe(summary_table, use_container_width=True)


@st.dialog("Create Alert", width="large")
def _display_alert_creation_modal() -> None:
    """
    Display a modal dialog for creating instrument ingestion alerts.
    This is a prototype feature for TetraScience Alert Management.
    """
    st.markdown("### Configure Instrument Ingestion Alert")
    st.caption("⚠️ **Prototype Feature**: This alert configuration is for demonstration purposes only.")

    # Get available instruments from loaded data
    data = st.session_state.get("data")
    available_instruments = []
    if data is not None and not data.empty and INST_IDENTIFIER_LABEL in data.columns:
        available_instruments = sorted(
            data[INST_IDENTIFIER_LABEL].dropna().unique().tolist()
        )

    # Alert Name
    alert_name = st.text_input(
        label="Alert Name",
        placeholder="e.g., HPLC-001 Low Upload Alert",
        help="Enter a descriptive name for this alert",
    )

    # Data Source Type (fixed for this app)
    st.text_input(
        label="Data Source Type",
        value="Instrument",
        disabled=True,
        help="This app monitors instrument data ingestion",
    )

    # Alert Type Selection
    alert_type = st.selectbox(
        label="Alert Type",
        options=[
            "No Uploads Detected",
            "Upload Rate Below Threshold",
            "Upload Rate Above Threshold",
            "Unusual Upload Pattern",
            "Instrument Offline",
        ],
        help="Select the type of alert condition to monitor",
    )

    # Threshold configuration based on alert type
    threshold_value = None
    threshold_unit = None

    if alert_type == "Upload Rate Below Threshold":
        col1, col2 = st.columns([2, 1])
        with col1:
            threshold_value = st.number_input(
                label="Minimum Upload Rate",
                min_value=1,
                value=10,
                help="Alert when upload rate falls below this value",
            )
        with col2:
            threshold_unit = st.selectbox(
                label="Time Period",
                options=["per hour", "per day", "per week"],
                index=1,
            )

    elif alert_type == "Upload Rate Above Threshold":
        col1, col2 = st.columns([2, 1])
        with col1:
            threshold_value = st.number_input(
                label="Maximum Upload Rate",
                min_value=1,
                value=100,
                help="Alert when upload rate exceeds this value",
            )
        with col2:
            threshold_unit = st.selectbox(
                label="Time Period",
                options=["per hour", "per day", "per week"],
                index=1,
            )

    elif alert_type == "No Uploads Detected":
        threshold_value = st.number_input(
            label="Time Window (hours)",
            min_value=1,
            value=24,
            help="Alert if no uploads detected within this time window",
        )
        threshold_unit = "hours"

    # Source Selection (Instrument)
    source_instrument = st.selectbox(
        label="Instrument",
        options=["All Instruments"] + available_instruments,
        help="Select a specific instrument or monitor all instruments",
    )

    # Alert Delay
    alert_delay = st.number_input(
        label="Alert Delay (minutes)",
        min_value=0,
        value=5,
        help="Delay before sending alert to avoid false alarms from transient issues",
    )

    # Subscribers
    subscribers = st.text_area(
        label="Subscribers",
        placeholder="email1@example.com, email2@example.com",
        help="Enter comma-separated email addresses to receive alerts",
    )

    # Alert Frequency
    alert_frequency = st.selectbox(
        label="Alert Frequency",
        options=["Once", "Every occurrence", "Daily digest"],
        help="How often to send alerts when condition is met",
    )

    # Include Chart Option
    include_chart = st.checkbox(
        label="Include trend chart in alert email",
        value=True,
        help="Attach a visualization of recent upload trends",
    )

    # Business Hours Option
    business_hours_only = st.checkbox(
        label="Send alerts during business hours only (9 AM - 5 PM)",
        value=False,
        help="Suppress alerts outside of business hours",
    )

    # Action Buttons
    st.divider()
    col1, col2 = st.columns(2)

    with col1:
        if st.button("Cancel", use_container_width=True):
            st.session_state["show_alert_modal"] = False
            st.rerun()

    with col2:
        if st.button("Create Alert", type="primary", use_container_width=True):
            # Validate inputs
            if not alert_name:
                st.error("⚠️ Please enter an alert name")
            elif not subscribers:
                st.error("⚠️ Please enter at least one subscriber email")
            else:
                # Show success message (prototype - not actually creating alert)
                st.success(f"✅ Alert '{alert_name}' created successfully!")
                st.info(
                    f"**Alert Configuration:**\n\n"
                    f"- **Type:** {alert_type}\n"
                    f"- **Instrument:** {source_instrument}\n"
                    f"- **Threshold:** {threshold_value} {threshold_unit if threshold_unit else ''}\n"
                    f"- **Delay:** {alert_delay} minutes\n"
                    f"- **Subscribers:** {subscribers}\n\n"
                    f"*Note: This is a prototype. In production, this would integrate with TetraScience Alert Management.*"
                )

                # Close modal after a delay
                import time
                time.sleep(2)
                st.session_state["show_alert_modal"] = False
                st.rerun()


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

        # Show development mode indicator
        if DEVELOPMENT_MODE:
            st.warning(
                "🔧 Development Prototype",
                icon="⚠️",
            )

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

    # Get dropdown data - use current data if dropdown_options_data is empty
    dropdown_data = st.session_state.get("dropdown_options_data")
    if dropdown_data is None or dropdown_data.empty:
        # If no dropdown data yet, use current data (if available)
        current_data = st.session_state.get("data")
        if current_data is not None and not current_data.empty:
            dropdown_data = current_data
        else:
            dropdown_data = pd.DataFrame()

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

        # Add chart view mode toggle
        st.divider()
        st.subheader("Chart View Options")

        chart_view_mode = st.toggle(
            label="Show Individual Instruments",
            help="Toggle between aggregate view (all instruments combined) and individual view (separate line/bar for each instrument)",
            on_change=val_changed,
            key="individual_instrument_view",
            value=False,
        )

        # Show chart type selector when individual view is enabled
        if chart_view_mode:
            chart_type = st.radio(
                label="Chart Type",
                options=["Line/Bar Chart", "Heatmap"],
                index=0,
                key="chart_type",
                on_change=val_changed,
                help="Choose between line/bar charts or a heatmap view showing files per instrument per week",
                horizontal=True,
            )

        # Show multi-select only when individual view is enabled and not heatmap
        if chart_view_mode and st.session_state.get("chart_type", "Line/Bar Chart") != "Heatmap":
            # Get available instruments from loaded data
            data = st.session_state.get("data")
            if data is not None and not data.empty and INST_IDENTIFIER_LABEL in data.columns:
                available_instruments = sorted(
                    data[INST_IDENTIFIER_LABEL].dropna().unique().tolist()
                )

                # Add select all / unselect all buttons
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("Select All", key="select_all_instruments", width='stretch'):
                        st.session_state["selected_instruments"] = available_instruments
                        st.rerun()
                with col2:
                    if st.button("Unselect All", key="unselect_all_instruments", width='stretch'):
                        st.session_state["selected_instruments"] = []
                        st.rerun()

                # Initialize selected instruments if not exists
                if "selected_instruments" not in st.session_state:
                    st.session_state["selected_instruments"] = available_instruments

                # Multi-select for instruments
                selected_instruments = st.multiselect(
                    label="Select Instruments to Display",
                    options=available_instruments,
                    default=st.session_state.get("selected_instruments", available_instruments),
                    key="instruments_multiselect",
                    help="Choose which instruments to show in the chart",
                )

                # Update session state
                st.session_state["selected_instruments"] = selected_instruments

        # Add Alert Management section
        st.divider()
        st.subheader("⚠️ Alert Management")
        st.caption("Prototype: Configure alerts for instrument ingestion trends")

        if st.button("➕ Create New Alert", use_container_width=True, type="primary", key="create_alert_button"):
            st.session_state["show_alert_modal"] = True
            st.rerun()

    # Display Alert Creation Modal (outside sidebar to avoid conflicts)
    if st.session_state.get("show_alert_modal", False):
        _display_alert_creation_modal()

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
        # Update dropdown options data with the newly loaded data
        if "data" in st.session_state and not st.session_state["data"].empty:
            st.session_state["dropdown_options_data"] = st.session_state["data"].copy()
    except Exception as e:
        # Store error in session state to display after rerun
        st.session_state["load_error"] = str(e)
