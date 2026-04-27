import pytest

from sentinel_simple_download.models import SearchParams, parse_bbox


def test_parse_bbox_returns_tuple() -> None:
    assert parse_bbox("10,20,30,40") == (10.0, 20.0, 30.0, 40.0)


def test_parse_bbox_rejects_bad_shape() -> None:
    with pytest.raises(ValueError):
        parse_bbox("10,20,30")


def test_parse_bbox_rejects_invalid_range() -> None:
    with pytest.raises(ValueError):
        parse_bbox("10,20,5,40")


def test_search_params_validation_and_payload() -> None:
    params = SearchParams(
        bbox=(10.0, 20.0, 30.0, 40.0),
        date_from="2025-01-01",
        date_to="2025-01-31",
        max_cloud_cover=25,
        collection="sentinel-2-l2a",
        limit=2,
    )

    payload = params.to_stac_payload()
    assert payload["bbox"] == [10.0, 20.0, 30.0, 40.0]
    assert payload["datetime"] == "2025-01-01T00:00:00Z/2025-01-31T23:59:59Z"
    assert payload["query"]["eo:cloud_cover"]["lte"] == 25


def test_search_params_reject_invalid_values() -> None:
    with pytest.raises(ValueError):
        SearchParams((0, 0, 1, 1), "2025-01-10", "2025-01-01", 10)

    with pytest.raises(ValueError):
        SearchParams((0, 0, 1, 1), "2025-01-01", "2025-01-10", -1)

    with pytest.raises(ValueError):
        SearchParams((0, 0, 1, 1), "2025-01-01", "2025-01-10", 10, limit=0)

    with pytest.raises(ValueError):
        SearchParams((0, 0, 1, 1), "bad-date", "2025-01-10", 10)
