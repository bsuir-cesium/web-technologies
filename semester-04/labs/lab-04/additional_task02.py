import os


class FileSystemObject:
    def __init__(self, name: str, size: int, obj_type: str):
        self.name = name
        self.size = size
        self.obj_type = obj_type

    def get_size(self, unit: str = "B") -> float:
        unit = unit.upper()
        if unit == "MG":
            unit = "MB"

        units = {"B": 1, "KB": 1024, "MB": 1024**2, "GB": 1024**3, "TB": 1024**4}

        if unit not in units:
            raise ValueError("Invalid unit")

        return self.size / units[unit]


if __name__ == "__main__":
    for entry in os.scandir("."):
        if entry.is_file():
            obj_type = "file"
        elif entry.is_dir():
            obj_type = "directory"
        else:
            obj_type = "other"

        fso = FileSystemObject(entry.name, entry.stat().st_size, obj_type)

        if fso.obj_type == "file":
            print(f"{fso.name} - {fso.get_size('MB'):.4f} MB")
