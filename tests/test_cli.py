from __future__ import annotations

from pathlib import Path

from sentinel_simple_download import cli


class FakeClient:
    def __init__(self, token: str | None = None) -> None:
        _ = token

    def search(self, _params):
        return [
            {
                "id": "scene-1",
                "assets": {"visual": {"href": "https://example.com/scene-1.tif"}},
                "properties": {"datetime": "2025-01-01T00:00:00Z"},
            }
        ]

    def select_best_item(self, items):
        return items[0]

    @staticmethod
    def choose_asset_url(item, asset_name):
        _ = asset_name
        return item["assets"]["visual"]["href"]


class EmptyClient(FakeClient):
    def search(self, _params):
        return []

    def select_best_item(self, items):
        _ = items
        return None


def test_cli_success_download_and_clip(monkeypatch, tmp_path: Path, capsys) -> None:
    downloaded = []
    clipped = []

    monkeypatch.setattr(cli, "SentinelStacClient", FakeClient)
    monkeypatch.setattr(
        cli,
        "download_file",
        lambda url, dest, token=None: downloaded.append((url, dest, token)) or dest,
    )
    monkeypatch.setattr(
        cli,
        "clip_raster",
        lambda src, dst, bbox: clipped.append((src, dst, bbox)) or dst,
    )

    rc = cli.run(
        [
            "--bbox",
            "1,2,3,4",
            "--date-from",
            "2025-01-01",
            "--date-to",
            "2025-01-31",
            "--output-dir",
            str(tmp_path),
            "--clip-bbox",
            "1.1,2.1,2.9,3.9",
            "--token",
            "abc",
        ]
    )

    assert rc == 0
    assert downloaded
    assert clipped
    stdout = capsys.readouterr().out
    assert "Saved imagery" in stdout


def test_cli_returns_2_when_no_scenes(monkeypatch, capsys) -> None:
    monkeypatch.setattr(cli, "SentinelStacClient", EmptyClient)
    rc = cli.run(
        [
            "--bbox",
            "1,2,3,4",
            "--date-from",
            "2025-01-01",
            "--date-to",
            "2025-01-31",
        ]
    )

    assert rc == 2
    assert "No Sentinel scenes" in capsys.readouterr().out


def test_cli_returns_1_for_bad_input(capsys) -> None:
    rc = cli.run(
        [
            "--bbox",
            "1,2,3,4",
            "--date-from",
            "bad-date",
            "--date-to",
            "2025-01-31",
        ]
    )

    assert rc == 1
    assert "Error:" in capsys.readouterr().err

