import os

from PIL import Image

SOURCE_DIR = "images"
OUTPUT_DIR = "out/thumbs"
THUMB_SIZE = (200, 200)


def generate_thumbnails(
    source_dir: str, output_dir: str, size: tuple[int, int] = (200, 200)
) -> None:
    os.makedirs(output_dir, exist_ok=True)
    allowed_ext = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
    count = 0

    for name in os.listdir(source_dir):
        src_path = os.path.join(source_dir, name)
        if not os.path.isfile(src_path):
            continue

        ext = os.path.splitext(name)[1].lower()
        if ext not in allowed_ext:
            continue

        try:
            with Image.open(src_path) as img:
                img.thumbnail(size)
                base = os.path.splitext(name)[0]
                out_path = os.path.join(output_dir, f"{base}_thumb.jpg")
                img.convert("RGB").save(out_path, "JPEG", quality=85)
                count += 1
        except Exception as exc:
            print(f"File error {name}: {exc}")

    print(f"Thumbnails created: {count}")


if __name__ == "__main__":
    generate_thumbnails(SOURCE_DIR, OUTPUT_DIR, THUMB_SIZE)
