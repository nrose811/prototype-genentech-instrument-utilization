from datetime import date

import pandas as pd
import streamlit as st

from ts_data_app_instrument_counting.main import (
    build_and_display_chart_and_text_info,
    main,
    val_changed,
)


def test_build_and_display_chart():
    """Test Build and Display chart"""
    # Arrange
    st.session_state["bymonth"] = False
    st.session_state["tetra_unique_id"] = None
    st.session_state["tetra_instrument_model"] = None
    st.session_state["tetra_instrument_name"] = None
    data = pd.read_csv("__tests__/data/3f90147d-6534-40f0-96c5-f0d7a924f3a9.csv")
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
    data_in_target_range = [
        {
            "file_id": "84934778-4f45-4c79-83a2-2a8b4e485d23",
            "tetra_unique_id": "tetra_unique_id",
            "tetra_instrument_model": "tetra_instrument_model",
            "tetra_instrument_name": "tetra_instrument_name",
            "file_created_at": "2016-11-17 20:38:32.000",
            "record_created_at": "2024-08-01 21:29:21.910 UTC",
        }
    ]
    # Act
    build_and_display_chart_and_text_info(data, date_data_val, data_in_target_range)

    # Assert
    # No assertion, just testing that no error ocurred.


def test_build_and_display_chart_all_labels():
    """Test Build and Display chart with all labels having values"""
    # Arrange
    st.session_state["bymonth"] = False
    st.session_state["tetra_unique_id"] = "tetra_unique_id"
    st.session_state["tetra_instrument_model"] = "tetra_instrument_model"
    st.session_state["tetra_instrument_name"] = "tetra_instrument_name"
    data = pd.read_csv("__tests__/data/3f90147d-6534-40f0-96c5-f0d7a924f3a9.csv")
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
    data_in_target_range = [
        {
            "file_id": "84934778-4f45-4c79-83a2-2a8b4e485d23",
            "tetra_unique_id": "tetra_unique_id",
            "tetra_instrument_model": "tetra_instrument_model",
            "tetra_instrument_name": "tetra_instrument_name",
            "file_created_at": "2016-11-17 20:38:32.000",
            "record_created_at": "2024-08-01 21:29:21.910 UTC",
        }
    ]

    # Act
    build_and_display_chart_and_text_info(data, date_data_val, data_in_target_range)

    # Assert
    # No assertion, just testing that no error ocurred.


def test_build_and_display_chart_by_month():
    """Test Build and Display chart when month view is enabled"""
    # Arrange
    st.session_state["bymonth"] = True
    st.session_state["tetra_unique_id"] = None
    st.session_state["tetra_instrument_model"] = None
    st.session_state["tetra_instrument_name"] = None
    data = pd.read_csv("__tests__/data/3f90147d-6534-40f0-96c5-f0d7a924f3a9.csv")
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
    data_in_target_range = [
        {
            "file_id": "84934778-4f45-4c79-83a2-2a8b4e485d23",
            "tetra_unique_id": "tetra_unique_id",
            "tetra_instrument_model": "tetra_instrument_model",
            "tetra_instrument_name": "tetra_instrument_name",
            "file_created_at": "2016-11-17 20:38:32.000",
            "record_created_at": "2024-08-01 21:29:21.910 UTC",
        }
    ]
    # Act
    build_and_display_chart_and_text_info(data, date_data_val, data_in_target_range)

    # Assert
    # No assertion, just testing that no error ocurred.


def test_build_and_display_chart_no_data():
    """Test Build and Display chart with no data"""
    # Arrange
    st.session_state["bymonth"] = False
    st.session_state["tetra_unique_id"] = None
    st.session_state["tetra_instrument_model"] = None
    st.session_state["tetra_instrument_name"] = None
    data = pd.read_csv("__tests__/data/3f90147d-6534-40f0-96c5-f0d7a924f3a9.csv")
    date_data_val = pd.DataFrame([], columns=["Date", "Number of Files Uploaded"])
    data_in_target_range = []
    # Act
    build_and_display_chart_and_text_info(data, date_data_val, data_in_target_range)

    # Assert
    # No assertion, just testing that no error ocurred.


def test_build_and_display_chart_no_data_by_month():
    """Test Build and Display chart with no data when month view is enabled"""
    # Arrange
    st.session_state["bymonth"] = True
    st.session_state["tetra_unique_id"] = None
    st.session_state["tetra_instrument_model"] = None
    st.session_state["tetra_instrument_name"] = None
    data = pd.read_csv("__tests__/data/3f90147d-6534-40f0-96c5-f0d7a924f3a9.csv")
    date_data_val = pd.DataFrame([], columns=["Date", "Number of Files Uploaded"])
    data_in_target_range = []
    # Act
    build_and_display_chart_and_text_info(data, date_data_val, data_in_target_range)

    # Assert
    # No assertion, just testing that no error ocurred.


def test_val_changed():
    """Test val_changed function"""
    # Arrange
    st.session_state["bymonth"] = False
    st.session_state["tetra_unique_id"] = None
    st.session_state["tetra_instrument_model"] = None
    st.session_state["tetra_instrument_name"] = None
    st.session_state["data"] = pd.read_csv(
        "__tests__/data/3f90147d-6534-40f0-96c5-f0d7a924f3a9.csv"
    )
    st.session_state["date"] = (date(2024, 6, 23), date(2024, 11, 23))
    # Act
    val_changed()

    # Assert
    # No assertion, just testing that no error ocurred.


def test_val_changed_only_one_date():
    """Test val_changed function with only one date as input"""
    # Arrange
    st.session_state["bymonth"] = False
    st.session_state["tetra_unique_id"] = None
    st.session_state["tetra_instrument_model"] = None
    st.session_state["tetra_instrument_name"] = None
    st.session_state["data"] = pd.read_csv(
        "__tests__/data/3f90147d-6534-40f0-96c5-f0d7a924f3a9.csv"
    )
    st.session_state["date"] = tuple([date(2024, 6, 23)])
    # Act
    val_changed()

    # Assert
    # No assertion, just testing that no error ocurred.


def test_val_changed_no_values_in_target_range():
    """Test val_changed function with no data in the queried range"""
    # Arrange
    st.session_state["bymonth"] = False
    st.session_state["tetra_unique_id"] = None
    st.session_state["tetra_instrument_model"] = None
    st.session_state["tetra_instrument_name"] = None
    st.session_state["data"] = pd.read_csv(
        "__tests__/data/3f90147d-6534-40f0-96c5-f0d7a924f3a9.csv"
    )
    st.session_state["date"] = (date(2022, 6, 23), date(2022, 11, 23))
    # Act
    val_changed()

    # Assert
    # No assertion, just testing that no error ocurred.


def test_main():
    """Test Main"""
    # Arrange
    for key in st.session_state.keys():
        del st.session_state[key]
    st.session_state["bymonth"] = False
    st.session_state["date"] = (date(2024, 6, 23), date(2024, 11, 23))

    # Act
    main()

    # Assert
    # No assertion, just testing that no error ocurred.


def test_main_already_has_data():
    """Test Main when data is already cached in streamlit.session_state"""
    # Arrange
    for key in st.session_state.keys():
        del st.session_state[key]
    st.session_state["bymonth"] = False
    st.session_state["date"] = (date(2024, 6, 23), date(2024, 11, 23))
    st.session_state["data"] = pd.read_csv(
        "__tests__/data/3f90147d-6534-40f0-96c5-f0d7a924f3a9.csv"
    )

    # Act
    main()

    # Assert
    # No assertion, just testing that no error ocurred.
