import argparse
import os
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


def extract_image_urls(page_url: str) -> list[str]:
    response = requests.get(page_url, timeout=20)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    images: list[str] = []
    for tag in soup.find_all("img"):
        src = tag.get("src")
        if not src:
            continue
        images.append(urljoin(page_url, src))
    return images


def build_file_name(image_url: str, index: int) -> str:
    parsed = urlparse(image_url)
    name = os.path.basename(parsed.path)
    if name:
        return name
    return f"image_{index}.jpg"


def download_images(page_url: str, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    image_urls = extract_image_urls(page_url)
    print(f"Found {len(image_urls)} images")

    saved = 0
    for idx, image_url in enumerate(image_urls, start=1):
        try:
            file_name = build_file_name(image_url, idx)
            file_path = output_dir / file_name

            response = requests.get(image_url, timeout=30)
            response.raise_for_status()
            file_path.write_bytes(response.content)
            saved += 1
            print(f"[{saved}] Saved: {file_path}")
        except Exception as exc:
            print(f"Failed to download {image_url}: {exc}")

    print(f"Done. Downloaded {saved}/{len(image_urls)} images.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Download all images from a single page URL.")
    parser.add_argument("url", help="URL of the page to parse")
    parser.add_argument("output_dir", help="Local folder to save images")
    args = parser.parse_args()

    download_images(args.url, Path(args.output_dir))


if __name__ == "__main__":
    main()
