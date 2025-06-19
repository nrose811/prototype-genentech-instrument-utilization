from datetime import date, timedelta

import pandas as pd
import streamlit as st

from ts_data_app_instrument_counting.constants import RECOMMENDED_LABELS

SERIAL_NUMBER_LABEL = RECOMMENDED_LABELS.get("instrument_serial_number")
INST_MODEL_LABEL = RECOMMENDED_LABELS.get("instrument_model")
INST_NAME_LABEL = RECOMMENDED_LABELS.get("instrument_name")
INST_TYPE_LABEL = RECOMMENDED_LABELS.get("instrument_type")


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
        - The values for instrument_model, and instrument_name are either omitted by the user or
        match those associated with the input date
        Otherwise, false
    """
    (
        in_date_range,
        type_match,
        model_match,
        name_match,
        serial_number_match,
        category_match,
    ) = (False, False, False, False, False, False)

    # grab user input
    user_input_instrument_type = st.session_state.get(INST_TYPE_LABEL)
    user_input_instrument_model = st.session_state.get(INST_MODEL_LABEL)
    user_input_instrument_name = st.session_state.get(INST_NAME_LABEL)
    user_input_instrument_serial_number = st.session_state.get(SERIAL_NUMBER_LABEL)
    user_input_file_category = st.session_state.get("file_category")

    # check if user input exists, if it does check whether the datapoint's value matches
    if min_date <= input_date and input_date <= max_date:
        in_date_range = True
    if (
        not user_input_instrument_type
        or entry_data[INST_TYPE_LABEL] == user_input_instrument_type
    ):
        type_match = True
    if (
        not user_input_instrument_model
        or entry_data[INST_MODEL_LABEL] == user_input_instrument_model
    ):
        model_match = True
    if (
        not user_input_instrument_name
        or entry_data[INST_NAME_LABEL] == user_input_instrument_name
    ):
        name_match = True
    if (
        not user_input_instrument_serial_number
        or entry_data[SERIAL_NUMBER_LABEL] == user_input_instrument_serial_number
    ):
        serial_number_match = True
    if (
        not user_input_file_category
        or entry_data["file_category"] == user_input_file_category
    ):
        category_match = True
    return (
        in_date_range
        and type_match
        and model_match
        and name_match
        and serial_number_match
        and category_match
    )


def narrow_label_selection_based_on_user_input(data: pd.DataFrame) -> pd.DataFrame:
    """
    Determines if a certain date value is within the user's selection


    Args:
        data: pd.Dataframe, input data from Athena

    Returns: pandas.DataFrame, contains values that are in the user's selection of
    "instrument_model" and "instrument_name".
    """
    in_selection_data = data

    # grab user input
    user_input_instrument_type = st.session_state.get(INST_TYPE_LABEL)
    user_input_instrument_model = st.session_state.get(INST_MODEL_LABEL)
    user_input_instrument_name = st.session_state.get(INST_NAME_LABEL)
    user_input_instrument_serial_number = st.session_state.get(SERIAL_NUMBER_LABEL)
    user_input_file_category = st.session_state.get("file_category")

    if user_input_instrument_type:
        in_selection_data = in_selection_data[
            in_selection_data[INST_TYPE_LABEL] == user_input_instrument_type
        ]
    if user_input_instrument_model:
        in_selection_data = in_selection_data[
            in_selection_data[INST_MODEL_LABEL] == user_input_instrument_model
        ]
    if user_input_instrument_name:
        in_selection_data = in_selection_data[
            in_selection_data[INST_NAME_LABEL] == user_input_instrument_name
        ]
    if user_input_instrument_serial_number:
        in_selection_data = in_selection_data[
            in_selection_data[SERIAL_NUMBER_LABEL]
            == user_input_instrument_serial_number
        ]
    if user_input_file_category:
        in_selection_data = in_selection_data[
            in_selection_data["file_category"] == user_input_file_category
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
