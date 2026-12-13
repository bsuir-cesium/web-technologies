import sys
import os


def main() -> None:
  if len(sys.argv) < 2:
    print("Использование: python sort_file.py <имя_файла>")
    sys.exit(1)

  filename = sys.argv[1]

  if not os.path.isfile(filename):
    print(f"Ошибка: Файл '{filename}' не найден.")
    sys.exit(1)

  try:
    with open(filename, "r", encoding="utf-8") as f:
      lines = f.readlines()

    cleaned_lines = [line.strip() for line in lines if line.strip()]

    cleaned_lines.sort(key=str.lower)

    with open(filename, "w", encoding="utf-8") as f:
      for line in cleaned_lines:
        f.write(line + "\n")

    print(f"Файл '{filename}' успешно отсортирован по алфавиту.")

  except Exception as e:
    print(f"Произошла ошибка при обработке файла: {e}")
    sys.exit(1)


if __name__ == "__main__":
  main()
