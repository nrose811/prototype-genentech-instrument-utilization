from datetime import date, datetime

import pandas as pd
import streamlit as st

from ts_data_app_instrument_tracking.constants import RECOMMENDED_LABELS
from ts_data_app_instrument_tracking.main import (
    build_and_display_chart_and_text_info,
    date_range_changed,
    main,
    val_changed,
)

SERIAL_NUMBER_LABEL = RECOMMENDED_LABELS.get("instrument_serial_number")
INST_MODEL_LABEL = RECOMMENDED_LABELS.get("instrument_model")
INST_NAME_LABEL = RECOMMENDED_LABELS.get("instrument_name")
INST_TYPE_LABEL = RECOMMENDED_LABELS.get("instrument_type")
INST_IDENTIFIER_LABEL = RECOMMENDED_LABELS.get("instrument_identifier")

dummy_data = pd.read_csv("__tests__/data/3f90147d-6534-40f0-96c5-f0d7a924f3a9.csv")
dummy_data["file_created_at"] = dummy_data["file_created_at"].apply(
    lambda x: datetime.fromisoformat(x).date()
)
# Create complete mock data that matches what the SQL query returns
dumy_data_from_query = pd.read_csv(
    "__tests__/data/3f90147d-6534-40f0-96c5-f0d7a924f3a9.csv"
)
dumy_data_from_query["file_created_at"] = dumy_data_from_query["file_created_at"].apply(
    lambda x: datetime.fromisoformat(x)
)
# Add missing columns that the SQL query returns
dumy_data_from_query["file_path"] = "/path/to/file"
dumy_data_from_query["source_type"] = "test_source"
dumy_data_from_query["file_category"] = "test_category"
dumy_data_from_query["instrument_type"] = "test_type"


def test_build_and_display_chart():
    """Test Build and Display chart"""
    # Arrange
    st.session_state["bymonth"] = False
    st.session_state[SERIAL_NUMBER_LABEL] = None
    st.session_state[INST_TYPE_LABEL] = None
    st.session_state[INST_MODEL_LABEL] = None
    st.session_state[INST_NAME_LABEL] = None
    st.session_state[INST_IDENTIFIER_LABEL] = None
    data = dummy_data
    date_data_val = pd.DataFrame(
        [
            (date(2016, 11, 15), 0),
            (date(2016, 11, 16), 0),
            (date(2016, 11, 17), 1),
            (date(2016, 11, 18), 0),
            (date(2016, 11, 19), 0),
            (date(2016, 11, 20), 0),
        ],
        columns=["Date", "Number of Files Uploaded"],
    )

    min_date, max_date = (date(2024, 6, 23), date(2024, 11, 23))
    # Act
    build_and_display_chart_and_text_info(data, date_data_val, max_date, min_date)

    # Assert
    # No assertion, just testing that no error ocurred.


def test_build_and_display_chart_all_labels():
    """Test Build and Display chart with all labels having values"""
    # Arrange
    st.session_state["bymonth"] = False
    st.session_state[SERIAL_NUMBER_LABEL] = "instrument_serial_number"
    st.session_state[INST_TYPE_LABEL] = "instrument_type"
    st.session_state[INST_MODEL_LABEL] = "instrument_model"
    st.session_state[INST_NAME_LABEL] = "instrument_name"
    st.session_state[INST_IDENTIFIER_LABEL] = "instrument_identifier"
    data = dummy_data
    date_data_val = pd.DataFrame(
        [
            (date(2016, 11, 15), 0),
            (date(2016, 11, 16), 0),
            (date(2016, 11, 17), 1),
            (date(2016, 11, 18), 0),
            (date(2016, 11, 19), 0),
            (date(2016, 11, 20), 0),
        ],
        columns=["Date", "Number of Files Uploaded"],
    )

    min_date, max_date = (date(2024, 6, 23), date(2024, 11, 23))
    # Act
    build_and_display_chart_and_text_info(data, date_data_val, max_date, min_date)

    # Assert
    # No assertion, just testing that no error ocurred.


def test_build_and_display_chart_by_month():
    """Test Build and Display chart when month view is enabled"""
    # Arrange
    st.session_state["bymonth"] = True
    st.session_state[SERIAL_NUMBER_LABEL] = None
    st.session_state[INST_TYPE_LABEL] = None
    st.session_state[INST_MODEL_LABEL] = None
    st.session_state[INST_NAME_LABEL] = None
    st.session_state[INST_IDENTIFIER_LABEL] = None
    data = dummy_data
    date_data_val = pd.DataFrame(
        [
            (date(2016, 11, 15), 0),
            (date(2016, 11, 16), 0),
            (date(2016, 11, 17), 1),
            (date(2016, 11, 18), 0),
            (date(2016, 11, 19), 0),
            (date(2016, 11, 20), 0),
        ],
        columns=["Date", "Number of Files Uploaded"],
    )

    min_date, max_date = (date(2024, 6, 23), date(2024, 11, 23))
    # Act
    build_and_display_chart_and_text_info(data, date_data_val, max_date, min_date)

    # Assert
    # No assertion, just testing that no error ocurred.


def test_build_and_display_chart_no_data():
    """Test Build and Display chart with no data"""
    # Arrange
    st.session_state["bymonth"] = False
    st.session_state[SERIAL_NUMBER_LABEL] = None
    st.session_state[INST_TYPE_LABEL] = None
    st.session_state[INST_MODEL_LABEL] = None
    st.session_state[INST_NAME_LABEL] = None
    st.session_state[INST_IDENTIFIER_LABEL] = None
    data = dummy_data
    date_data_val = pd.DataFrame([], columns=["Date", "Number of Files Uploaded"])

    min_date, max_date = (date(2024, 6, 23), date(2024, 11, 23))
    # Act
    build_and_display_chart_and_text_info(data, date_data_val, max_date, min_date)

    # Assert
    # No assertion, just testing that no error ocurred.


def test_build_and_display_chart_no_data_by_month():
    """Test Build and Display chart with no data when month view is enabled"""
    # Arrange
    st.session_state["bymonth"] = True
    st.session_state[SERIAL_NUMBER_LABEL] = None
    st.session_state[INST_TYPE_LABEL] = None
    st.session_state[INST_MODEL_LABEL] = None
    st.session_state[INST_NAME_LABEL] = None
    st.session_state[INST_IDENTIFIER_LABEL] = None
    data = dummy_data
    date_data_val = pd.DataFrame([], columns=["Date", "Number of Files Uploaded"])

    max_date, min_date = (date(2024, 6, 23), date(2024, 11, 23))
    # Act
    build_and_display_chart_and_text_info(data, date_data_val, max_date, min_date)

    # Assert
    # No assertion, just testing that no error ocurred.


def test_val_changed():
    """Test val_changed function"""
    # Arrange
    st.session_state["bymonth"] = False
    st.session_state[SERIAL_NUMBER_LABEL] = None
    st.session_state[INST_TYPE_LABEL] = None
    st.session_state[INST_MODEL_LABEL] = None
    st.session_state[INST_NAME_LABEL] = None
    st.session_state[INST_IDENTIFIER_LABEL] = None
    st.session_state["data"] = dummy_data
    st.session_state["date"] = (date(2024, 6, 23), date(2024, 11, 23))
    # Create a mock container and store it in session state
    st.session_state["main_content_container"] = st.container()
    # Act
    val_changed()

    # Assert
    # No assertion, just testing that no error ocurred.


def test_val_changed_only_one_date():
    """Test val_changed function with only one date as input"""
    # Arrange
    st.session_state["bymonth"] = False
    st.session_state[SERIAL_NUMBER_LABEL] = None
    st.session_state[INST_TYPE_LABEL] = None
    st.session_state[INST_MODEL_LABEL] = None
    st.session_state[INST_NAME_LABEL] = None
    st.session_state[INST_IDENTIFIER_LABEL] = None
    st.session_state["data"] = dummy_data
    st.session_state["date"] = tuple([date(2024, 6, 23)])
    # Create a mock container and store it in session state
    st.session_state["main_content_container"] = st.container()
    # Act
    val_changed()

    # Assert
    # No assertion, just testing that no error ocurred.


def test_val_changed_no_values_in_target_range():
    """Test val_changed function with no data in the queried range"""
    # Arrange
    st.session_state["bymonth"] = False
    st.session_state[SERIAL_NUMBER_LABEL] = None
    st.session_state[INST_TYPE_LABEL] = None
    st.session_state[INST_MODEL_LABEL] = None
    st.session_state[INST_NAME_LABEL] = None
    st.session_state[INST_IDENTIFIER_LABEL] = None
    st.session_state["data"] = dummy_data
    st.session_state["date"] = (date(2022, 6, 23), date(2022, 11, 23))
    # Create a mock container and store it in session state
    st.session_state["main_content_container"] = st.container()
    # Act
    val_changed()

    # Assert
    # No assertion, just testing that no error ocurred.


def test_main(mocker):
    """Test Main"""
    # Arrange
    for key in st.session_state.keys():
        del st.session_state[key]
    st.session_state["bymonth"] = False
    st.session_state["date"] = (date(2024, 6, 23), date(2024, 11, 23))
    mocker.patch(
        "ts_data_app_instrument_tracking.input_data.query_athena",
        return_value=dumy_data_from_query,
    )
    # Act
    main()

    # Assert
    # No assertion, just testing that no error ocurred.


def test_main_already_has_data(mocker):
    """Test Main when data is already cached in streamlit.session_state"""
    # Arrange
    for key in st.session_state.keys():
        del st.session_state[key]
    st.session_state["bymonth"] = False
    st.session_state["date"] = (date(2024, 6, 23), date(2024, 11, 23))
    st.session_state["data"] = dummy_data

    # Mock database calls to avoid requiring AWS credentials
    mocker.patch(
        "ts_data_app_instrument_tracking.input_data.query_athena",
        return_value=dumy_data_from_query,
    )

    # Act
    main()

    # Assert
    # No assertion, just testing that no error ocurred.


def test_main_with_labels(mocker):
    """Test Main when labels have values"""
    # Arrange
    for key in st.session_state.keys():
        del st.session_state[key]
    st.session_state["bymonth"] = False
    st.session_state["date"] = (date(2024, 6, 23), date(2024, 11, 23))
    st.session_state["data"] = dummy_data
    st.session_state[SERIAL_NUMBER_LABEL] = "TEST-001"
    st.session_state[INST_TYPE_LABEL] = "test_type"
    st.session_state[INST_MODEL_LABEL] = "ab"
    st.session_state[INST_NAME_LABEL] = "test_machine"
    st.session_state[INST_IDENTIFIER_LABEL] = "TEST-ID-001"

    # Mock database calls to avoid requiring AWS credentials
    mocker.patch(
        "ts_data_app_instrument_tracking.input_data.query_athena",
        return_value=dumy_data_from_query,
    )

    # Act
    main()

    # Assert
    # No assertion, just testing that no error ocurred.


def test_date_range_changed(mocker):
    """Test date_range_changed function"""
    # Arrange
    for key in st.session_state.keys():
        del st.session_state[key]
    st.session_state["date"] = (date(2024, 6, 23), date(2024, 11, 23))
    st.session_state["main_content_container"] = st.container()
    st.session_state["main_content_placeholder"] = st.container()

    # Mock the init_data function to avoid actual database calls
    # We need to set up session state data for val_changed to work
    def mock_init_data_side_effect(*args, **kwargs):
        st.session_state["data"] = dummy_data

    mock_init_data = mocker.patch(
        "ts_data_app_instrument_tracking.main.init_data",
        side_effect=mock_init_data_side_effect,
    )
    mock_val_changed = mocker.patch("ts_data_app_instrument_tracking.main.val_changed")

    # Act
    date_range_changed()

    # Assert
    mock_init_data.assert_called_once_with(
        min_date="2024-06-23",
        max_date="2024-11-23",
        file_category=None,
        source_type=None,
        instrument_type=None,
        instrument_model=None,
        instrument_name=None,
        serial_number=None,
        identifier=None,
    )
    mock_val_changed.assert_called_once()


def test_main_with_instrument_identifier(mocker):
    """Test Main when instrument_identifier has a value"""
    # Arrange
    for key in st.session_state.keys():
        del st.session_state[key]
    st.session_state["bymonth"] = False
    st.session_state["date"] = (date(2024, 6, 23), date(2024, 11, 23))
    st.session_state["data"] = dummy_data
    st.session_state[INST_IDENTIFIER_LABEL] = "TEST-ID-001"

    # Mock database calls to avoid requiring AWS credentials
    mocker.patch(
        "ts_data_app_instrument_tracking.input_data.query_athena",
        return_value=dumy_data_from_query,
    )

    # Act
    main()

    # Assert
    # No assertion, just testing that no error occurred.
