from datetime import date, timedelta

import streamlit as st


def in_parameters(min_date: date, max_date: date, date: date, entry_data: dict) -> bool:
    in_date_range, id_match, model_match, name_match = False, False, False, False
    tetra_unique_id = st.session_state.get("tetra_unique_id")
    tetra_instrument_model = st.session_state.get("tetra_instrument_model")
    tetra_instrument_name = st.session_state.get("tetra_instrument_name")
    if min_date <= date and date <= max_date:
        in_date_range = True
    if not tetra_unique_id or entry_data["tetra_unique_id"] == tetra_unique_id:
        id_match = True
    if (
        not tetra_instrument_model
        or entry_data["tetra_instrument_model"] == tetra_instrument_model
    ):
        model_match = True
    if (
        not tetra_instrument_name
        or entry_data["tetra_instrument_name"] == tetra_instrument_name
    ):
        name_match = True
    return in_date_range and id_match and model_match and name_match


def fill_empty_dates(min_date: date, max_date: date, date_data: dict):
    if len(date_data) > 0:
        while min_date <= max_date:
            if min_date not in date_data:
                date_data[min_date] = 0
            min_date += timedelta(1)
    return date_data
