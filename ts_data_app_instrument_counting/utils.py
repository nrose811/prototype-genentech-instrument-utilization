from datetime import date, timedelta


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
