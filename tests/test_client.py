from __future__ import annotations

from datetime import datetime

import pytest
import requests

from sentinel_simple_download.client import SentinelStacClient
from sentinel_simple_download.exceptions import SentinelApiError
from sentinel_simple_download.models import SearchParams


class FakeResponse:
    def __init__(self, payload: dict) -> None:
        self.payload = payload

    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict:
        return self.payload


class FakeSession:
    def __init__(self, payload: dict | None = None, raise_error: bool = False) -> None:
        self.payload = payload or {"features": []}
        self.raise_error = raise_error
        self.calls: list[tuple] = []

    def post(self, url: str, json: dict, headers: dict, timeout: int) -> FakeResponse:
        self.calls.append((url, json, headers, timeout))
        if self.raise_error:
            raise requests.RequestException("boom")
        return FakeResponse(self.payload)


def test_search_posts_payload_and_returns_features() -> None:
    params = SearchParams((0, 0, 1, 1), "2025-01-01", "2025-01-02", 10)
    features = [{"id": "a"}]
    session = FakeSession({"features": features})
    client = SentinelStacClient(session=session, token="abc")

    result = client.search(params)

    assert result == features
    called_url, payload, headers, timeout = session.calls[0]
    assert called_url.endswith("/search")
    assert payload["limit"] == 1
    assert headers == {"Authorization": "Bearer abc"}
    assert timeout == 30


def test_search_returns_empty_list_for_malformed_payload() -> None:
    params = SearchParams((0, 0, 1, 1), "2025-01-01", "2025-01-02", 10)
    session = FakeSession({"features": {"id": "not-a-list"}})
    client = SentinelStacClient(session=session)

    assert client.search(params) == []


def test_search_wraps_request_exceptions() -> None:
    params = SearchParams((0, 0, 1, 1), "2025-01-01", "2025-01-02", 10)
    client = SentinelStacClient(session=FakeSession(raise_error=True))
    with pytest.raises(SentinelApiError):
        client.search(params)


def test_scene_datetime_fallback() -> None:
    value = SentinelStacClient._scene_datetime({"properties": {}})
    assert value == datetime.min


def test_select_best_item_uses_latest_datetime() -> None:
    client = SentinelStacClient(session=FakeSession())
    items = [
        {"id": "old", "properties": {"datetime": "2024-01-01T00:00:00Z"}},
        {"id": "new", "properties": {"datetime": "2025-01-01T00:00:00Z"}},
    ]

    selected = client.select_best_item(items)
    assert selected["id"] == "new"
    assert client.select_best_item([]) is None


def test_choose_asset_url_prefers_requested_asset_then_fallback() -> None:
    item = {
        "assets": {
            "visual": {"href": "https://example.com/visual.tif"},
            "other": {"href": "https://example.com/other.tif"},
        }
    }
    assert SentinelStacClient.choose_asset_url(item, "visual").endswith("visual.tif")
    assert SentinelStacClient.choose_asset_url(item, "missing").endswith("other.tif")


def test_choose_asset_url_raises_if_no_assets() -> None:
    with pytest.raises(SentinelApiError):
        SentinelStacClient.choose_asset_url({"assets": {}})
