import sys
from typing import Any, Optional


def remove_duplicates(item: Any, seen: set[Any]) -> Any:
  if isinstance(item, list):
    result = []
    for x in item:
      processed_x = remove_duplicates(x, seen)
      if processed_x is not None:
        result.append(processed_x)

    if not result and not item:
      return []
    if not result and item:
      return None

    return result
  else:
    if item in seen:
      return None
    seen.add(item)
    return item


def format_array_html(arr: Optional[list[Any]]) -> str:
  if arr is None:
    return ""
  html = "<ul>"
  for item in arr:
    if isinstance(item, list):
      html += f"<li>[ \n{format_array_html(item)}\n]</li>"
    else:
      html += f"<li>{repr(item)}</li>"
  html += "</ul>"
  return html


def main() -> None:
  sys.stdout.reconfigure(encoding="utf-8")  # type: ignore

  print("Content-Type: text/html; charset=utf-8")
  print()

  my_array = [100, "яблоко", [100, 200, "яблоко", [100, "груша", 200]], 300, "яблоко", 100]

  seen_elements: set[Any] = set()
  unique_array = remove_duplicates(my_array, seen_elements)

  print("<!DOCTYPE html>")
  print("<html><head><meta charset='utf-8'><title>Удаление дубликатов</title></head><body>")

  print("<h2>Исходный многомерный массив (с дубликатами):</h2>")
  print(format_array_html(my_array))

  print("<hr>")

  print("<h2>Массив без дубликатов (сохранена структура):</h2>")
  print(format_array_html(unique_array))

  print("</body></html>")


if __name__ == "__main__":
  main()
