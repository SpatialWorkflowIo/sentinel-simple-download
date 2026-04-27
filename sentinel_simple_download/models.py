from __future__ import annotations

from dataclasses import dataclass
from datetime import date

BBox = tuple[float, float, float, float]


def parse_bbox(value: str) -> BBox:
    parts = [part.strip() for part in value.split(",")]
    if len(parts) != 4:
        raise ValueError("Bounding box must have four comma-separated values.")

    min_x, min_y, max_x, max_y = (float(part) for part in parts)
    if min_x >= max_x or min_y >= max_y:
        raise ValueError("Bounding box must follow minx,miny,maxx,maxy with min < max.")

    return min_x, min_y, max_x, max_y


def _parse_iso_date(value: str) -> date:
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"Invalid date '{value}'. Use YYYY-MM-DD.") from exc


@dataclass(frozen=True)
class SearchParams:
    bbox: BBox
    date_from: str
    date_to: str
    max_cloud_cover: float
    collection: str = "sentinel-2-l2a"
    limit: int = 1

    def __post_init__(self) -> None:
        start = _parse_iso_date(self.date_from)
        end = _parse_iso_date(self.date_to)
        if start > end:
            raise ValueError("date_from must be on or before date_to.")
        if not (0 <= self.max_cloud_cover <= 100):
            raise ValueError("max_cloud_cover must be between 0 and 100.")
        if self.limit < 1:
            raise ValueError("limit must be at least 1.")

    def to_stac_payload(self) -> dict:
        return {
            "collections": [self.collection],
            "bbox": list(self.bbox),
            "datetime": f"{self.date_from}T00:00:00Z/{self.date_to}T23:59:59Z",
            "query": {"eo:cloud_cover": {"lte": self.max_cloud_cover}},
            "limit": self.limit,
        }

