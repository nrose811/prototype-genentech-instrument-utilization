from importlib.resources import files

import streamlit as st


def main():
    """The main function of the streamlit app."""

    st.set_page_config(layout="wide")

    # Set styles from CSS file to better match TDP
    # Includes: change the typeface and also remove the rainbow top header bar
    css_file_path = files("ts_data_app_instrument_counting").joinpath("style.css")
    css_content = css_file_path.read_text()
    st.html(f"<style>{css_content}/style>")

    st.title("Hello World!")
    balloons_needed = st.button("I want 🎈🎈")
    if balloons_needed:
        st.balloons()
