"""Phase 7b: Scrape Pokepedia for Pokemon descriptions (Let's Go entries).

Runs the Scrapy spider `letsgo_descriptions` from within the pokepedia_scraper
project directory. Descriptions are upserted by the PokemonDescriptionPipeline.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

SCRAPER_DIR = Path(__file__).resolve().parent.parent / "pokepedia_scraper"


def run():
    """Run Scrapy spider for Pokepedia descriptions."""
    if not SCRAPER_DIR.exists():
        raise RuntimeError(f"Scrapy project not found at {SCRAPER_DIR}")

    print(f"  Running description spider from {SCRAPER_DIR}")

    result = subprocess.run(
        [sys.executable, "-m", "scrapy", "crawl", "letsgo_descriptions"],
        cwd=str(SCRAPER_DIR),
        capture_output=True,
        text=True,
        check=False,
        env={
            **os.environ,
            "PYTHONPATH": str(Path(__file__).resolve().parent.parent.parent),
        },
    )

    if result.returncode != 0:
        if result.stderr:
            print(result.stderr[-3000:])
        raise RuntimeError(
            f"Description spider exited with code {result.returncode}"
        )

    print("  Pokepedia description scraping completed")
