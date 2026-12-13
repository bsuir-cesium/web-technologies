import io
import os
import re
import sys
import tempfile
import unittest
import typing
from unittest.mock import patch

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_CGI_BIN = os.path.join(_SCRIPT_DIR, "cgi-bin")
if _CGI_BIN not in sys.path:
  sys.path.insert(0, _CGI_BIN)


class StdoutCapture(io.StringIO):
  def reconfigure(self, **kwargs: typing.Any) -> None:
    pass


def run_cgi_main(
  module: typing.Any,
  env: typing.Optional[dict[str, str]] = None,
  stdin_data: typing.Optional[str] = None,
) -> str:
  env = env or {}
  with patch.dict(os.environ, env, clear=False):
    with patch("sys.stdout", new_callable=StdoutCapture) as mock_stdout:
      if stdin_data is not None:
        with patch("sys.stdin", io.StringIO(stdin_data)):
          module.main()
      else:
        module.main()
      return mock_stdout.getvalue()


class TestTask01(unittest.TestCase):
  def test_empty_query(self) -> None:
    out = run_cgi_main(__import__("task01"), {"QUERY_STRING": ""})
    self.assertIn("Список городов", out)
    self.assertIn("<ul>", out)
    self.assertIn("</ul>", out)

  def test_cities_dedupe_and_sort(self) -> None:
    out = run_cgi_main(
      __import__("task01"), {"QUERY_STRING": "city=Минск&city=Гомель&city=Минск&city=Брест"}
    )
    self.assertIn("<li>Брест</li>", out)
    self.assertIn("<li>Гомель</li>", out)
    self.assertIn("<li>Минск</li>", out)
    pos_brest = out.index("Брест")
    pos_gomel = out.index("Гомель")
    pos_minsk = out.index("Минск")
    self.assertLess(pos_brest, pos_gomel)
    self.assertLess(pos_gomel, pos_minsk)
    self.assertEqual(out.count("<li>Минск</li>"), 1)


class TestTask02(unittest.TestCase):
  def test_empty_text(self) -> None:
    out = run_cgi_main(__import__("task02"), {"QUERY_STRING": ""})
    self.assertIn("Обработанный текст", out)
    self.assertIn("Передайте текст", out)

  def test_third_word_uppercase(self) -> None:
    out = run_cgi_main(__import__("task02"), {"QUERY_STRING": "text=one+two+three+four+five+six"})
    text_no_html = re.sub(r"<[^>]+>", "", out)
    self.assertIn("THREE", text_no_html)
    self.assertIn("SIX", text_no_html)

  def test_purple_letters(self) -> None:
    out = run_cgi_main(__import__("task02"), {"QUERY_STRING": "text=abc+def"})
    self.assertIn('style="color: purple;"', out)
    self.assertIn("purple", out)


class TestTask03(unittest.TestCase):
  def test_merge_sets(self) -> None:
    body = "set1=2+5+3+7&set2=2+4+85"
    out = run_cgi_main(
      __import__("task03"),
      {"CONTENT_LENGTH": str(len(body))},
      stdin_data=body,
    )
    self.assertIn("Итоговый набор", out)
    self.assertIn("2", out)
    self.assertIn("5", out)
    self.assertIn("4", out)
    self.assertIn("85", out)


class TestTask04(unittest.TestCase):
  def test_reverse_words(self) -> None:
    out = run_cgi_main(__import__("task04"), {"QUERY_STRING": "text=one+two+three"})
    self.assertIn("Результат", out)
    self.assertIn("three two one", out)


class TestTask05(unittest.TestCase):
  def test_process_element_int(self) -> None:
    task05 = __import__("task05")
    self.assertEqual(task05.process_element(5), 10)

  def test_process_element_str(self) -> None:
    task05 = __import__("task05")
    self.assertEqual(task05.process_element("hello"), "HELLO")

  def test_process_element_float(self) -> None:
    task05 = __import__("task05")
    self.assertEqual(task05.process_element(3.14159), 3.14)

  def test_process_element_nested(self) -> None:
    task05 = __import__("task05")
    result = task05.process_element([1, "a", [2, "b"]])
    self.assertEqual(result, [2, "A", [4, "B"]])

  def test_main_output(self) -> None:
    out = run_cgi_main(__import__("task05"))
    self.assertIn("Исходный многомерный массив", out)
    self.assertIn("Массив после обработки", out)
    self.assertIn("20", out)  # 10*2
    self.assertIn("ПРИВЕТ", out)


class TestAdditionalTask01(unittest.TestCase):
  def test_remove_duplicates_flat(self) -> None:
    add01 = __import__("additional_task01")
    seen: set[typing.Any] = set()
    self.assertEqual(add01.remove_duplicates([1, 1, 2, 2], seen), [1, 2])

  def test_remove_duplicates_nested(self) -> None:
    add01 = __import__("additional_task01")
    result = add01.remove_duplicates([100, [100, 200], 200], set())
    self.assertEqual(result, [100, [200]])

  def test_main_output(self) -> None:
    out = run_cgi_main(__import__("additional_task01"))
    self.assertIn("Удаление дубликатов", out)
    self.assertIn("без дубликатов", out)


class TestAdditionalTask02(unittest.TestCase):
  def test_usage_without_args(self) -> None:
    with patch("sys.argv", ["additional_task02.py"]):
      with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
        with self.assertRaises(SystemExit) as cm:
          __import__("additional_task02").main()
        self.assertEqual(cm.exception.code, 1)
        self.assertIn("Использование", mock_stdout.getvalue())

  def test_file_not_found(self) -> None:
    with patch("sys.argv", ["additional_task02.py", "nonexistent_file_xyz.txt"]):
      with patch("sys.stdout", new_callable=io.StringIO):
        with self.assertRaises(SystemExit) as cm:
          __import__("additional_task02").main()
        self.assertEqual(cm.exception.code, 1)

  def test_sort_file(self) -> None:
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
      f.write("zebra\napple\nMinsk\n")
      tmpname = f.name
    try:
      with patch("sys.argv", ["additional_task02.py", tmpname]):
        with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
          __import__("additional_task02").main()
      with open(tmpname, "r", encoding="utf-8") as f:
        lines = f.readlines()
      self.assertEqual([line.strip() for line in lines], ["apple", "Minsk", "zebra"])
      self.assertIn("успешно отсортирован", mock_stdout.getvalue())
    finally:
      os.unlink(tmpname)


if __name__ == "__main__":
  unittest.main()
