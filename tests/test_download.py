from __future__ import annotations

from pathlib import Path

import pytest
import requests

from sentinel_simple_download.download import download_file
from sentinel_simple_download.exceptions import DownloadError


class FakeResponse:
    def __init__(self, chunks: list[bytes]) -> None:
        self._chunks = chunks

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, *_args) -> None:
        return None

    def raise_for_status(self) -> None:
        return None

    def iter_content(self, chunk_size: int):
        _ = chunk_size
        yield from self._chunks


class FakeSession:
    def __init__(self, response: FakeResponse | None = None, raise_error: bool = False) -> None:
        self.response = response or FakeResponse([])
        self.raise_error = raise_error
        self.calls: list[tuple] = []

    def get(self, url: str, headers: dict, stream: bool, timeout: int) -> FakeResponse:
        self.calls.append((url, headers, stream, timeout))
        if self.raise_error:
            raise requests.RequestException("network")
        return self.response


def test_download_file_writes_chunks(tmp_path: Path) -> None:
    session = FakeSession(FakeResponse([b"abc", b"", b"def"]))
    out = tmp_path / "scene.tif"

    path = download_file("https://example.com/x.tif", out, session=session, token="t")

    assert path == out
    assert out.read_bytes() == b"abcdef"
    _, headers, stream, timeout = session.calls[0]
    assert headers == {"Authorization": "Bearer t"}
    assert stream is True
    assert timeout == 60


def test_download_file_wraps_request_errors(tmp_path: Path) -> None:
    with pytest.raises(DownloadError):
        download_file(
            "https://example.com/x.tif",
            tmp_path / "scene.tif",
            session=FakeSession(raise_error=True),
        )

