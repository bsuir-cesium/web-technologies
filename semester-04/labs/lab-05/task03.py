from collections.abc import Iterable
from typing import Any


def flatten_and_unique(data: Iterable[Any]) -> list[Any]:
    flat_list = []
    for item in data:
        if isinstance(item, Iterable) and not isinstance(item, (str, bytes)):
            flat_list.extend(flatten_and_unique(item))
        else:
            flat_list.append(item)
    return list(dict.fromkeys(flat_list))


if __name__ == "__main__":
    nested_data = [1, [2, 3, [4, 1]], (5, 3, "text"), ["text", 6]]
    print(flatten_and_unique(nested_data))
