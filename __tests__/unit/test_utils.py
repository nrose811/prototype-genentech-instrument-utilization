from datetime import date, datetime

import pandas as pd
import pytest
import streamlit as st

from ts_data_app_instrument_counting.utils import (
    date_data_point_in_user_selection,
    fill_empty_dates,
    narrow_label_selection_based_on_user_input,
)

dummy_data = pd.read_csv("__tests__/data/3f90147d-6534-40f0-96c5-f0d7a924f3a9.csv")
dummy_data["file_created_at"] = dummy_data["file_created_at"].apply(
    lambda x: datetime.fromisoformat(x).date()
)


def test_fill_dates():
    """Test fill_dates"""
    # Arrange
    min_date = date(2016, 11, 15)
    max_date = date(2016, 11, 20)
    date_data = {date(2016, 11, 17): 1}
    expected = {
        date(2016, 11, 15): 0,
        date(2016, 11, 16): 0,
        date(2016, 11, 17): 1,
        date(2016, 11, 18): 0,
        date(2016, 11, 19): 0,
        date(2016, 11, 20): 0,
    }

    # Act
    result = fill_empty_dates(min_date, max_date, date_data)

    # Assert
    assert result == expected


def test_fill_dates_no_data():
    """Test fill_dates without data"""
    # Arrange
    min_date = date(2016, 11, 15)
    max_date = date(2016, 11, 20)
    date_data = {}
    expected = {}

    # Act
    result = fill_empty_dates(min_date, max_date, date_data)

    # Assert
    assert result == expected


def test_fill_dates_one_day_range_no_data():
    """Test fill_dates with a one day range and no data"""
    # Arrange
    min_date = date(2016, 11, 15)
    max_date = date(2016, 11, 15)
    date_data = {}
    expected = {}

    # Act
    result = fill_empty_dates(min_date, max_date, date_data)

    # Assert
    assert result == expected


def test_fill_dates_one_day_range():
    """Test fill_dates with a one day range"""
    # Arrange
    min_date = date(2016, 11, 15)
    max_date = date(2016, 11, 15)
    date_data = {date(2016, 11, 15): 2}
    expected = {date(2016, 11, 15): 2}

    # Act
    result = fill_empty_dates(min_date, max_date, date_data)

    # Assert
    assert result == expected


DATE_DATA_POINT_IN_USER_SELECTION_INPUT = [
    (
        date(2016, 11, 15),
        date(2016, 11, 20),
        date(2016, 11, 16),
        {
            "tetra_unique_id": "tetra_unique_id",
            "tetra_instrument_model": "tetra_instrument_model",
            "tetra_instrument_name": None,
        },
        {
            "tetra_unique_id": None,
            "tetra_instrument_model": None,
            "tetra_instrument_name": None,
        },
        True,
    ),
    (
        date(2016, 11, 15),
        date(2016, 11, 20),
        date(2016, 11, 23),
        {
            "tetra_unique_id": "tetra_unique_id",
            "tetra_instrument_model": "tetra_instrument_model",
            "tetra_instrument_name": None,
        },
        {
            "tetra_unique_id": "tetra_unique_id",
            "tetra_instrument_model": None,
            "tetra_instrument_name": None,
        },
        False,
    ),
    (
        date(2016, 11, 15),
        date(2016, 11, 20),
        date(2016, 11, 17),
        {
            "tetra_unique_id": "tetra_unique_id",
            "tetra_instrument_model": "tetra_instrument_model",
            "tetra_instrument_name": None,
        },
        {
            "tetra_unique_id": "tetra_unique_id",
            "tetra_instrument_model": None,
            "tetra_instrument_name": None,
        },
        True,
    ),
    (
        date(2016, 11, 15),
        date(2016, 11, 20),
        date(2016, 11, 17),
        {
            "tetra_unique_id": "not_tetra_unique_id",
            "tetra_instrument_model": "tetra_instrument_model",
            "tetra_instrument_name": None,
        },
        {
            "tetra_unique_id": "tetra_unique_id",
            "tetra_instrument_model": None,
            "tetra_instrument_name": None,
        },
        False,
    ),
    (
        date(2016, 11, 15),
        date(2016, 11, 20),
        date(2016, 11, 17),
        {
            "tetra_unique_id": "tetra_unique_id",
            "tetra_instrument_model": "tetra_instrument_model",
            "tetra_instrument_name": None,
        },
        {
            "tetra_unique_id": "tetra_unique_id",
            "tetra_instrument_model": "tetra_instrument_model",
            "tetra_instrument_name": None,
        },
        True,
    ),
    (
        date(2016, 11, 15),
        date(2016, 11, 20),
        date(2016, 11, 17),
        {
            "tetra_unique_id": "tetra_unique_id",
            "tetra_instrument_model": "not_tetra_instrument_model",
            "tetra_instrument_name": None,
        },
        {
            "tetra_unique_id": "tetra_unique_id",
            "tetra_instrument_model": "tetra_instrument_model",
            "tetra_instrument_name": None,
        },
        False,
    ),
    (
        date(2016, 11, 15),
        date(2016, 11, 20),
        date(2016, 11, 17),
        {
            "tetra_unique_id": "tetra_unique_id",
            "tetra_instrument_model": "tetra_instrument_model",
            "tetra_instrument_name": "tetra_instrument_name",
        },
        {
            "tetra_unique_id": "tetra_unique_id",
            "tetra_instrument_model": "tetra_instrument_model",
            "tetra_instrument_name": "tetra_instrument_name",
        },
        True,
    ),
    (
        date(2016, 11, 15),
        date(2016, 11, 20),
        date(2016, 11, 17),
        {
            "tetra_unique_id": "tetra_unique_id",
            "tetra_instrument_model": "tetra_instrument_model",
            "tetra_instrument_name": "not_tetra_instrument_name",
        },
        {
            "tetra_unique_id": "tetra_unique_id",
            "tetra_instrument_model": "tetra_instrument_model",
            "tetra_instrument_name": "tetra_instrument_name",
        },
        False,
    ),
]


@pytest.mark.parametrize(
    "min_date, max_date, date_input, entry_data, label_input, expected",
    DATE_DATA_POINT_IN_USER_SELECTION_INPUT,
)
def test_date_data_point_in_user_selection(
    min_date: date,
    max_date: date,
    date_input: date,
    entry_data: dict,
    label_input: dict,
    expected: bool,
):
    """Test date_data_point_in_user_selection"""
    # Arrange
    st.session_state["tetra_unique_id"] = label_input["tetra_unique_id"]
    st.session_state["tetra_instrument_model"] = label_input["tetra_instrument_model"]
    st.session_state["tetra_instrument_name"] = label_input["tetra_instrument_name"]

    # Act
    result = date_data_point_in_user_selection(
        min_date, max_date, date_input, entry_data
    )

    # Assert
    assert result == expected


def test_narrow_label_selection_based_on_user_input():
    """Test test_narrow_label_selection_based_on_user_input"""
    st.session_state["tetra_unique_id"] = "10"
    st.session_state["tetra_instrument_model"] = "ab"
    st.session_state["tetra_instrument_name"] = "test_machine"

    output = narrow_label_selection_based_on_user_input(dummy_data)

    assert output.equals(dummy_data[1::])


def test_narrow_label_selection_based_on_user_input_without_label_values():
    """Test test_narrow_label_selection_based_on_user_input without any label values"""
    st.session_state["tetra_unique_id"] = None
    st.session_state["tetra_instrument_model"] = None
    st.session_state["tetra_instrument_name"] = None

    output = narrow_label_selection_based_on_user_input(dummy_data)

    assert output.equals(dummy_data)
