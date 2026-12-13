import os
import shutil
import time
from datetime import datetime

import schedule

ARCHIVE_JOBS = [
    {
        "source_dir": "data/docs",
        "archive_dir": "out/backups",
        "prefix": "docs",
    },
    {
        "source_dir": "data/photos",
        "archive_dir": "out/backups",
        "prefix": "photos",
    },
]

RUN_TIME = "02:00"


def archive_one(source_dir: str, archive_dir: str, prefix: str):
    if not os.path.isdir(source_dir):
        print(f"Directory not found: {source_dir}")
        return

    os.makedirs(archive_dir, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_name = os.path.join(archive_dir, f"{prefix}_{ts}")
    archive_path = shutil.make_archive(base_name, "zip", source_dir)
    print(f"Archive created: {archive_path}")


def run_all_archives():
    for job in ARCHIVE_JOBS:
        archive_one(job["source_dir"], job["archive_dir"], job["prefix"])


def main():
    schedule.every().day.at(RUN_TIME).do(run_all_archives)
    print(f"Scheduler started, daily at {RUN_TIME}")

    while True:
        schedule.run_pending()
        time.sleep(1)


if __name__ == "__main__":
    main()
