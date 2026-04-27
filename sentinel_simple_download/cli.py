from __future__ import annotations

import argparse
import sys
from pathlib import Path

from sentinel_simple_download.client import SentinelStacClient
from sentinel_simple_download.clip import clip_raster
from sentinel_simple_download.download import download_file
from sentinel_simple_download.exceptions import SentinelDownloadError
from sentinel_simple_download.models import SearchParams, parse_bbox


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sentinel-simple-download",
        description="Download and optionally clip Sentinel imagery from Copernicus STAC.",
    )
    parser.add_argument("--bbox", required=True, help="minx,miny,maxx,maxy in EPSG:4326")
    parser.add_argument("--date-from", required=True, help="Start date (YYYY-MM-DD)")
    parser.add_argument("--date-to", required=True, help="End date (YYYY-MM-DD)")
    parser.add_argument("--max-cloud", type=float, default=20.0, help="Maximum cloud cover (%%)")
    parser.add_argument("--collection", default="sentinel-2-l2a", help="STAC collection id")
    parser.add_argument("--asset", default="visual", help="Preferred asset key")
    parser.add_argument("--limit", type=int, default=1, help="Max scenes to search")
    parser.add_argument("--output-dir", default="data", help="Where files are saved")
    parser.add_argument("--clip-bbox", help="Optional clip bbox minx,miny,maxx,maxy")
    parser.add_argument("--token", help="Optional bearer token for authenticated endpoints")
    return parser


def run(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        search_bbox = parse_bbox(args.bbox)
        params = SearchParams(
            bbox=search_bbox,
            date_from=args.date_from,
            date_to=args.date_to,
            max_cloud_cover=args.max_cloud,
            collection=args.collection,
            limit=args.limit,
        )

        client = SentinelStacClient(token=args.token)
        items = client.search(params)
        selected = client.select_best_item(items)
        if not selected:
            print("No Sentinel scenes found for your filters.")
            return 2

        url = client.choose_asset_url(selected, args.asset)
        scene_id = selected.get("id", "sentinel-scene")
        output_dir = Path(args.output_dir)
        download_path = output_dir / f"{scene_id}.tif"
        download_file(url, download_path, token=args.token)

        final_path = download_path
        if args.clip_bbox:
            clip_bbox = parse_bbox(args.clip_bbox)
            final_path = output_dir / f"{scene_id}_clipped.tif"
            clip_raster(download_path, final_path, clip_bbox)

        print(f"Saved imagery to: {final_path}")
        return 0
    except (ValueError, SentinelDownloadError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(run())
