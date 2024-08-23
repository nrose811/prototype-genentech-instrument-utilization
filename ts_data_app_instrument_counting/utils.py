from datetime import date, timedelta

import pandas as pd
import streamlit as st


def date_data_point_in_user_selection(
    min_date: date, max_date: date, input_date: date, entry_data: pd.Series
) -> bool:
    """
    Determines if a certain date value is within the user's selection


    Args:
        min_date: datetime.date, lower bound of the date range (inclusive)
        max_date: datetime.date, upper bound of the date range (inclusive)
        input_date: datetime.date, date value that is being checked
        entry_data: pandas.Series, data associated with date value

    Returns: bool
        True if:
        - The date is within the selected date range
        - The values for tetra_unique_id, tetra_instrument_model, and tetra_instrument_name are either omitted by the user or
        match those associated with the input date
        Otherwise, false
    """
    in_date_range, id_match, model_match, name_match = False, False, False, False

    # grab user input
    user_input_tetra_unique_id = st.session_state.get("tetra_unique_id")
    user_input_tetra_instrument_model = st.session_state.get("tetra_instrument_model")
    user_input_tetra_instrument_name = st.session_state.get("tetra_instrument_name")

    # check if user input exists, if it does check whether the datapoint's value matches
    if min_date <= input_date and input_date <= max_date:
        in_date_range = True
    if (
        not user_input_tetra_unique_id
        or entry_data["tetra_unique_id"] == user_input_tetra_unique_id
    ):
        id_match = True
    if (
        not user_input_tetra_instrument_model
        or entry_data["tetra_instrument_model"] == user_input_tetra_instrument_model
    ):
        model_match = True
    if (
        not user_input_tetra_instrument_name
        or entry_data["tetra_instrument_name"] == user_input_tetra_instrument_name
    ):
        name_match = True
    return in_date_range and id_match and model_match and name_match


def narrow_label_selection_based_on_user_input(data: pd.DataFrame) -> pd.DataFrame:
    """
    Determines if a certain date value is within the user's selection


    Args:
        data: pd.Dataframe, input data from Athena

    Returns: pandas.DataFrame, contains values that are in the user's selection of
    "tetra_unique_id", "tetra_instrument_model", and "tetra_instrument_name".
    """
    in_selection_data = data

    # grab user input
    user_input_tetra_unique_id = st.session_state.get("tetra_unique_id")
    user_input_tetra_instrument_model = st.session_state.get("tetra_instrument_model")
    user_input_tetra_instrument_name = st.session_state.get("tetra_instrument_name")

    if user_input_tetra_unique_id:
        in_selection_data = in_selection_data[
            in_selection_data["tetra_unique_id"] == user_input_tetra_unique_id
        ]
    if user_input_tetra_instrument_model:
        in_selection_data = in_selection_data[
            in_selection_data["tetra_instrument_model"]
            == user_input_tetra_instrument_model
        ]
    if user_input_tetra_instrument_name:
        in_selection_data = in_selection_data[
            in_selection_data["tetra_instrument_name"]
            == user_input_tetra_instrument_name
        ]

    return in_selection_data


def fill_empty_dates(min_date: date, max_date: date, date_data: dict) -> dict:
    """
    Fills empty dates in the target range

    Args:
        min_date: datetime.date, lower bound of the date range (inclusive)
        max_date: datetime.date, upper bound of the date range (inclusive)
        date_data: Dictionary containing date values

    Returns: dict, date_data
    """
    if len(date_data) > 0:
        while min_date <= max_date:
            if min_date not in date_data:
                date_data[min_date] = 0
            min_date += timedelta(1)
    return date_data
