import calendar
import datetime


class SmartDate:
    def __init__(self, date_str: str):
        self.date = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()

    def is_weekend(self) -> bool:
        return self.date.weekday() >= 5

    def is_leap_year(self) -> bool:
        return calendar.isleap(self.date.year)

    def distance_to_today(self, unit: str = "days") -> int:
        today = datetime.date.today()

        delta = abs(today - self.date)
        days = delta.days

        if unit == "days":
            return days
        elif unit == "weeks":
            return days // 7
        elif unit == "months":
            return abs((today.year - self.date.year) * 12 + today.month - self.date.month)
        elif unit == "years":
            return abs(today.year - self.date.year)
        else:
            raise ValueError(
                "Неизвестная единица измерения. Доступны: 'days', 'weeks', 'months', 'years'."
            )


if __name__ == "__main__":
    sd = SmartDate("2026-03-21")
    print(f"Дата: {sd.date}")
    print(f"Выходной? {sd.is_weekend()}")
    print(f"Високосный год? {sd.is_leap_year()}")
    print(f"Дней от/до сегодня: {sd.distance_to_today('days')}")
    print(f"Недель от/до сегодня: {sd.distance_to_today('weeks')}")

    sd_leap = SmartDate("2024-02-15")
    print(f"\nДата: {sd_leap.date}")
    print(f"Високосный год? {sd_leap.is_leap_year()}")
    print(f"Месяцев от/до сегодня: {sd_leap.distance_to_today('months')}")
