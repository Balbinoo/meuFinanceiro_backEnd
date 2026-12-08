from datetime import date, datetime

def subtract_months(date_value, months):
    month = date_value.month - months
    year = date_value.year

    while month <= 0:
        month += 12
        year -= 1

    while month > 12:
        month -= 12
        year += 1

    return date(year, month, 1)
