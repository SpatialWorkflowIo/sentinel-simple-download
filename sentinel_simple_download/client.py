from __future__ import annotations

from datetime import datetime

import requests

from sentinel_simple_download.exceptions import SentinelApiError
from sentinel_simple_download.models import SearchParams


class SentinelStacClient:
    def __init__(
        self,
        base_url: str = "https://catalogue.dataspace.copernicus.eu/stac",
        session: requests.Session | None = None,
        token: str | None = None,
        timeout: int = 30,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.search_url = f"{self.base_url}/search"
        self.session = session or requests.Session()
        self.token = token
        self.timeout = timeout

    def _headers(self) -> dict[str, str]:
        if not self.token:
            return {}
        return {"Authorization": f"Bearer {self.token}"}

    def search(self, params: SearchParams) -> list[dict]:
        payload = params.to_stac_payload()
        try:
            response = self.session.post(
                self.search_url,
                json=payload,
                headers=self._headers(),
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()
        except requests.RequestException as exc:
            raise SentinelApiError(f"Sentinel STAC search failed: {exc}") from exc

        features = data.get("features")
        if isinstance(features, list):
            return features
        return []

    @staticmethod
    def _scene_datetime(item: dict) -> datetime:
        value = item.get("properties", {}).get("datetime")
        if not value:
            return datetime.min
        return datetime.fromisoformat(value.replace("Z", "+00:00"))

    def select_best_item(self, items: list[dict]) -> dict | None:
        if not items:
            return None
        return sorted(items, key=self._scene_datetime, reverse=True)[0]

    @staticmethod
    def choose_asset_url(item: dict, asset_name: str = "visual") -> str:
        assets = item.get("assets", {})
        if asset_name in assets and "href" in assets[asset_name]:
            return assets[asset_name]["href"]

        for key in sorted(assets):
            href = assets[key].get("href")
            if href:
                return href

        raise SentinelApiError("No downloadable asset found in scene.")
