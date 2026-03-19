"""Phase 4: Scrape Pokepedia for LGPE move learnsets.

Runs the Scrapy spider `letsgo_moves_sql` from within the pokepedia_scraper
project directory, then returns to the original working directory.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

SCRAPER_DIR = Path(__file__).resolve().parent.parent / "pokepedia_scraper"


def run():
    """Run Scrapy spider for Pokepedia move data."""
    if not SCRAPER_DIR.exists():
        raise RuntimeError(f"Scrapy project not found at {SCRAPER_DIR}")

    print(f"  Running Scrapy spider from {SCRAPER_DIR}")

    result = subprocess.run(
        [sys.executable, "-m", "scrapy", "crawl", "letsgo_moves_sql"],
        cwd=str(SCRAPER_DIR),
        capture_output=True,
        text=True,
        check=False,
        env={**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parent.parent.parent)},
    )

    if result.returncode != 0:
        if result.stderr:
            print(result.stderr[-3000:])
        raise RuntimeError(f"Scrapy spider exited with code {result.returncode}")

    print("  Pokepedia scraping completed")
