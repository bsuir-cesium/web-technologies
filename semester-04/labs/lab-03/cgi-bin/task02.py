import os
import urllib.parse
import html
import sys


def process_word(word: str, word_index: int) -> str:
  if (word_index + 1) % 3 == 0:
    word = word.upper()

  result = []
  for i, char in enumerate(word):
    if (i + 1) % 3 == 0:
      result.append(f'<span style="color: purple;">{html.escape(char)}</span>')
    else:
      result.append(html.escape(char))

  return "".join(result)


def main() -> None:
  sys.stdout.reconfigure(encoding="utf-8")  # type: ignore

  print("Content-Type: text/html; charset=utf-8")
  print()

  query_string = os.environ.get("QUERY_STRING", "")
  form = urllib.parse.parse_qs(query_string)

  text_parts = form.get("text", "")
  text = " ".join(text_parts).strip() if text_parts else ""

  words = text.split()
  processed = [process_word(w, i) for i, w in enumerate(words)]
  body_html = " ".join(processed)

  print("<!DOCTYPE html>")
  print("<html><head><meta charset='utf-8'><title>Текст</title></head><body>")
  print("<h1>Обработанный текст</h1>")
  print("<p>")
  if body_html:
    print(body_html)
  else:
    print(
      "<em>Передайте текст в GET-параметре text, например: ?text=один два три четыре пять шесть</em>"
    )
  print("</p>")
  print("</body></html>")


if __name__ == "__main__":
  main()
