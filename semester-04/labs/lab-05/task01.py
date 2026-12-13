import calendar
from datetime import date


def calculate_exact_age(birth_date: date, current_date: date | None = None) -> str:
    if current_date is None:
        current_date = date.today()

    years = current_date.year - birth_date.year
    months = current_date.month - birth_date.month
    days = current_date.day - birth_date.day

    if days < 0:
        months -= 1
        if current_date.month == 1:
            prev_month = 12
            prev_month_year = current_date.year - 1
        else:
            prev_month = current_date.month - 1
            prev_month_year = current_date.year

        _, days_in_prev_month = calendar.monthrange(prev_month_year, prev_month)
        days += days_in_prev_month

    if months < 0:
        years -= 1
        months += 12

    return f"{years} лет, {months} месяцев, {days} дней"


if __name__ == "__main__":
    dob = date(2006, 8, 16)
    print(calculate_exact_age(dob))
