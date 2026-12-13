import sys
from typing import Any


def process_element(item: Any) -> Any:
  if isinstance(item, list):
    return [process_element(x) for x in item]
  elif isinstance(item, bool):
    return item
  elif isinstance(item, int):
    return item * 2
  elif isinstance(item, float):
    return round(item, 2)
  elif isinstance(item, str):
    return item.upper()
  else:
    return item


def format_array_html(arr: list[Any], indent: int = 0) -> str:
  html = "<ul>"
  for item in arr:
    if isinstance(item, list):
      html += f"<li>[ \n{format_array_html(item, indent + 1)}\n]</li>"
    else:
      html += f"<li>{repr(item)} ({type(item).__name__})</li>"
  html += "</ul>"
  return html


def main() -> None:
  sys.stdout.reconfigure(encoding="utf-8")  # type: ignore

  print("Content-Type: text/html; charset=utf-8")
  print()

  my_array = [10, "привет", 3.1415926, [5, "мир", [2.745, "python", 100], True], -4.567]

  processed_array = process_element(my_array)

  print("<!DOCTYPE html>")
  print("<html><head><meta charset='utf-8'><title>Обработка массива</title></head><body>")

  print("<h2>Исходный многомерный массив:</h2>")
  print(format_array_html(my_array))

  print("<hr>")

  print("<h2>Массив после обработки:</h2>")
  print(format_array_html(processed_array))

  print("</body></html>")


if __name__ == "__main__":
  main()
