import os
import urllib.parse
import sys


def main() -> None:
  sys.stdout.reconfigure(encoding="utf-8")  # type: ignore

  print("Content-Type: text/html; charset=utf-8")
  print()

  query_string = os.environ.get("QUERY_STRING", "")
  form = urllib.parse.parse_qs(query_string)

  input_text = form.get("text", [""])[0].strip()

  words = input_text.split()
  words.reverse()
  reversed_text = " ".join(words)

  print("<!DOCTYPE html>")
  print("<html><head><meta charset='utf-8'><title>Обратный порядок слов</title></head><body>")

  print("<h2>Введите строку для перестановки слов:</h2>")
  print("<form method='GET'>")
  print(f"  <input type='text' name='text' value='{input_text}' style='width: 300px;'>")
  print("  <input type='submit' value='Переставить'>")
  print("</form>")

  print("<hr>")

  if input_text:
    print("<h3>Результат:</h3>")
    print(f"<p><strong>Исходная строка:</strong> {input_text}</p>")
    print(f"<p><strong>Слова в обратном порядке:</strong> {reversed_text}</p>")

  print("</body></html>")


if __name__ == "__main__":
  main()
