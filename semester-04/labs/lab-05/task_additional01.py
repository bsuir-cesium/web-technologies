import hashlib
import os
from collections import defaultdict


def get_file_hash(file_path: str, chunk_size: int = 8192) -> str:
    hasher = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(chunk_size):
            hasher.update(chunk)
    return hasher.hexdigest()


def find_duplicate_files(directory: str) -> list[list[str]]:
    size_dict: defaultdict[int, list[str]] = defaultdict(list)
    for root, _, files in os.walk(directory):
        for file in files:
            file_path = os.path.join(root, file)
            if not os.path.islink(file_path):
                size_dict[os.path.getsize(file_path)].append(file_path)

    hash_dict: defaultdict[str, list[str]] = defaultdict(list)
    for paths in size_dict.values():
        if len(paths) > 1:
            for path in paths:
                hash_dict[get_file_hash(path)].append(path)

    return [paths for paths in hash_dict.values() if len(paths) > 1]


if __name__ == "__main__":
    target_dir = "."
    for group in find_duplicate_files(target_dir):
        print(group)
