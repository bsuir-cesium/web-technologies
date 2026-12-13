import os


def get_dir_size(directory: str) -> int:
    total_size = 0
    for root, _, files in os.walk(directory):
        for file in files:
            file_path = os.path.join(root, file)
            if not os.path.islink(file_path):
                total_size += os.path.getsize(file_path)
    return total_size


if __name__ == "__main__":
    target_dir = "."
    print(f"{get_dir_size(target_dir)} байт")
