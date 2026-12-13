import os
import urllib.parse
import sys


def main() -> None:
  sys.stdout.reconfigure(encoding="utf-8")  # type: ignore

  query_string = os.environ.get("QUERY_STRING", "")
  form = urllib.parse.parse_qs(query_string)

  cities = []
  for values in form.values():
    for v in values:
      city = v.strip()
      if city:
        cities.append(city)

  unique_cities = sorted(set(cities), key=str.lower)

  print("Content-Type: text/html; charset=utf-8")
  print()

  print("<!DOCTYPE html>")
  print("<html><head><meta charset='utf-8'><title>Города</title></head><body>")
  print("<h1>Список городов (без дубликатов, по алфавиту)</h1>")
  print("<ul>")
  for city in unique_cities:
    print(f"  <li>{city}</li>")
  print("</ul>")
  print("</body></html>")


if __name__ == "__main__":
  main()
