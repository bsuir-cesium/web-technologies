from collections import Counter


def count_letters(text: str) -> dict[str, int]:
    return dict(Counter(char for char in text.lower() if char.isalpha()))


if __name__ == "__main__":
    text = "тест"
    print(count_letters(text))
