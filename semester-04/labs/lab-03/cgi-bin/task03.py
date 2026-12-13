import sys
import os
import urllib.parse


def main() -> None:
  sys.stdout.reconfigure(encoding="utf-8")  # type: ignore

  print("Content-Type: text/html; charset=utf-8")
  print()

  content_length = os.environ.get("CONTENT_LENGTH", "0")

  if content_length.isdigit() and int(content_length) > 0:
    post_data = sys.stdin.read(int(content_length))
  else:
    post_data = ""

  form = urllib.parse.parse_qs(post_data)

  set1_str = form.get("set1", [""])[0]
  set2_str = form.get("set2", [""])[0]

  list1 = set1_str.split()
  list2 = set2_str.split()

  result = list(list1)

  for num in list2:
    if num not in list1:
      result.append(num)

  print("<!DOCTYPE html>")
  print("<html><head><meta charset='utf-8'><title>Объединение наборов</title></head><body>")

  print("<h2>Введите два набора чисел через пробел:</h2>")
  print("<form method='POST'>")
  print("  <label>Первый набор (например: 2 2 5 3 7 2):</label><br>")
  print(f"  <input type='text' name='set1' value='{set1_str}' style='width: 300px;'><br><br>")
  print("  <label>Второй набор (например: 2 4 4 85):</label><br>")
  print(f"  <input type='text' name='set2' value='{set2_str}' style='width: 300px;'><br><br>")
  print("  <input type='submit' value='Объединить'>")
  print("</form>")

  print("<hr>")

  if post_data:
    print("<h3>Результат:</h3>")
    print(f"<p><strong>Первый набор:</strong> {set1_str}</p>")
    print(f"<p><strong>Второй набор:</strong> {set2_str}</p>")
    print(f"<p><strong>Итоговый набор:</strong> {' '.join(result)}</p>")

  print("</body></html>")


if __name__ == "__main__":
  main()
