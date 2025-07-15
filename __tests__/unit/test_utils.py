from datetime import date, datetime

import pandas as pd
import pytest

from ts_data_app_instrument_counting.utils import fill_empty_dates

dummy_data = pd.read_csv(
    "__tests__/data/3f90147d-6534-40f0-96c5-f0d7a924f3a9.csv"
)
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
