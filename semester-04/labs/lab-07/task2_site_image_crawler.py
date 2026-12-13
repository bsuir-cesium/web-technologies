import argparse
import hashlib
import os
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


def safe_folder_name(name: str) -> str:
    return "".join(ch if ch.isalnum() or ch in "-_ " else "_" for ch in name).strip() or "unknown"


def image_hash(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def discover_category_links(base_url: str) -> list[tuple[str, str]]:
    response = requests.get(base_url, timeout=20)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    categories: list[tuple[str, str]] = []
    for tag in soup.select("a[href]"):
        href = tag.get("href")
        if not href:
            continue
        full = urljoin(base_url, href)
        if "/categories/" in full:
            title = tag.get_text(strip=True) or os.path.basename(urlparse(full).path)
            categories.append((title, full))

    unique: dict[str, str] = {}
    for title, link in categories:
        unique[link] = title
    return [(title, link) for link, title in unique.items()]


def discover_wallpaper_links(category_url: str) -> list[str]:
    response = requests.get(category_url, timeout=20)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    links: list[str] = []
    for tag in soup.select("a[href]"):
        href = tag.get("href")
        if not href:
            continue
        full = urljoin(category_url, href)
        if "/wallpaper/" in full:
            links.append(full)
    return list(dict.fromkeys(links))


def discover_image_sources(page_url: str) -> list[str]:
    response = requests.get(page_url, timeout=20)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    sources: list[str] = []
    for img in soup.find_all("img"):
        src = img.get("src")
        if not src:
            continue
        full = urljoin(page_url, src)
        if "wp" in full or "wallpaper" in full:
            sources.append(full)
    return list(dict.fromkeys(sources))


def load_existing_hashes(output_dir: Path) -> set[str]:
    hashes_path = output_dir / ".hashes.txt"
    if not hashes_path.exists():
        return set()
    return {
        line.strip()
        for line in hashes_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    }


def append_hash(output_dir: Path, digest: str) -> None:
    hashes_path = output_dir / ".hashes.txt"
    with hashes_path.open("a", encoding="utf-8") as f:
        f.write(f"{digest}\n")


def save_image_if_new(image_url: str, output_dir: Path, known_hashes: set[str]) -> bool:
    response = requests.get(image_url, timeout=30)
    response.raise_for_status()
    content = response.content
    digest = image_hash(content)
    if digest in known_hashes:
        return False

    name = os.path.basename(urlparse(image_url).path) or f"{digest[:12]}.jpg"
    file_path = output_dir / name
    if file_path.exists():
        file_path = output_dir / f"{digest[:12]}_{name}"

    file_path.write_bytes(content)
    known_hashes.add(digest)
    append_hash(output_dir, digest)
    return True


def crawl_wallpapercave(base_url: str, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    known_hashes = load_existing_hashes(output_dir)
    print(f"Loaded {len(known_hashes)} known file hashes")

    categories = discover_category_links(base_url)
    if not categories:
        categories = [("anime", base_url)]

    total_new = 0
    total_skipped = 0

    for category_name, category_link in categories:
        folder = output_dir / safe_folder_name(category_name)
        folder.mkdir(parents=True, exist_ok=True)
        print(f"\nCategory: {category_name} -> {category_link}")

        try:
            pages = discover_wallpaper_links(category_link)
        except Exception as exc:
            print(f"Failed to parse category {category_link}: {exc}")
            continue

        for page in pages:
            try:
                image_urls = discover_image_sources(page)
                for image_url in image_urls:
                    if save_image_if_new(image_url, folder, known_hashes):
                        total_new += 1
                        print(f"[NEW] {image_url}")
                    else:
                        total_skipped += 1
                        print(f"[SKIP] Already downloaded: {image_url}")
            except Exception as exc:
                print(f"Failed to process page {page}: {exc}")

    print(f"\nDone. New files: {total_new}, skipped duplicates: {total_skipped}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Crawl wallpapercave categories and download wallpapers without duplicates."
    )
    parser.add_argument(
        "url",
        nargs="?",
        default="https://wallpapercave.com/categories/anime",
        help="Start URL (default: wallpapercave anime categories)",
    )
    parser.add_argument("output_dir", help="Root output directory")
    args = parser.parse_args()

    crawl_wallpapercave(args.url, Path(args.output_dir))


if __name__ == "__main__":
    main()
