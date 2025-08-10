import argparse
import json
from datetime import datetime, date
from pathlib import Path
from typing import Tuple

import requests
from bs4 import BeautifulSoup

from civic_scraper.base.asset import AssetCollection
from civic_scraper.base.cache import Cache
from civic_scraper.platforms import CivicClerkSite, CivicPlusSite


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Download government meeting documents for a given date range using civic-scraper"
    )
    parser.add_argument(
        "--start-date",
        required=True,
        help="Start date (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--end-date",
        required=True,
        help="End date (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--config",
        default="config.json",
        help="Path to config JSON containing 'url' and 'out' (default: config.json)",
    )
    parser.add_argument(
        "--no-metadata",
        action="store_true",
        help="Skip writing metadata CSV",
    )
    return parser.parse_args()


def parse_yyyy_mm_dd(value: str) -> date:
    return datetime.strptime(value, "%Y-%m-%d").date()


def load_config(path: Path) -> Tuple[str, Path]:
    with open(path, "r") as f:
        cfg = json.load(f)
    url = cfg.get("url")
    out = cfg.get("out", "data")
    if not url:
        raise SystemExit("Config is missing 'url'")
    return url, Path(out)


def resolve_agendacenter_url(url: str) -> str:
    # If it's already an AgendaCenter page, return as is
    if "/AgendaCenter" in url:
        return url
    # Otherwise try to discover an AgendaCenter link on the page
    try:
        s = requests.Session()
        s.headers["User-Agent"] = "Mozilla/5.0"
        r = s.get(url, timeout=30)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")
        for a in soup.find_all("a"):
            href = a.get("href")
            if not href:
                continue
            if "/AgendaCenter" in href:
                from urllib.parse import urljoin

                return urljoin(url, href)
    except Exception:
        pass
    return url


def main() -> None:
    args = parse_args()
    start_date = parse_yyyy_mm_dd(args.start_date)
    end_date = parse_yyyy_mm_dd(args.end_date)

    if end_date < start_date:
        raise SystemExit("--end-date must be on or after --start-date")

    config_path = Path(args.config).resolve()
    src_url, out_dir = load_config(config_path)

    out_dir = out_dir.resolve()
    assets_dir = out_dir / "assets"
    metadata_dir = out_dir / "metadata"
    out_dir.mkdir(parents=True, exist_ok=True)
    assets_dir.mkdir(parents=True, exist_ok=True)
    metadata_dir.mkdir(parents=True, exist_ok=True)

    # Use the output directory as the cache root so any internal caching goes under out_dir
    cache = Cache(str(out_dir))

    # Determine platform by URL and use appropriate scraper
    if "civicclerk.com" in src_url:
        # CivicClerk does not support date params; scrape metadata then filter and download
        site = CivicClerkSite(src_url, cache=cache)
        all_assets = site.scrape(download=False)
        filtered = AssetCollection()
        for asset in all_assets:
            if asset.meeting_date and start_date <= asset.meeting_date <= end_date:
                filtered.append(asset)
        for asset in filtered:
            if asset.url:
                asset.download(target_dir=str(assets_dir), session=site.session)
        if not args.no_metadata:
            filtered.to_csv(str(metadata_dir))
        print(f"Found {len(filtered)} matching assets. Saved files under: {assets_dir}")
        return

    # Otherwise, assume CivicPlus and try to resolve AgendaCenter URL
    base_url = resolve_agendacenter_url(src_url)
    site = CivicPlusSite(base_url, cache=cache)
    assets = site.scrape(
        start_date=start_date.strftime("%Y-%m-%d"),
        end_date=end_date.strftime("%Y-%m-%d"),
        cache=True,
        download=True,
    )
    if not args.no_metadata:
        assets.to_csv(str(metadata_dir))
    print(f"Found {len(assets)} matching assets. Saved files under: {assets_dir}")


if __name__ == "__main__":
    main()


