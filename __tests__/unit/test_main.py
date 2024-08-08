def test_import_main():
    """Cookiecutter dummy test. Import main and test main.main exists."""
    # Arrange
    # Act
    from ts_data_app_instrument_counting import main

    # Assert
    assert hasattr(main, "main"), "main is not defined in main.py"
