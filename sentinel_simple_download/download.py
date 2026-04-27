from __future__ import annotations

from pathlib import Path

import requests

from sentinel_simple_download.exceptions import DownloadError


def download_file(
    url: str,
    destination: Path,
    session: requests.Session | None = None,
    token: str | None = None,
    chunk_size: int = 1024 * 1024,
) -> Path:
    active_session = session or requests.Session()
    headers = {"Authorization": f"Bearer {token}"} if token else {}

    destination.parent.mkdir(parents=True, exist_ok=True)
    try:
        with active_session.get(url, headers=headers, stream=True, timeout=60) as response:
            response.raise_for_status()
            with destination.open("wb") as file_handle:
                for chunk in response.iter_content(chunk_size=chunk_size):
                    if chunk:
                        file_handle.write(chunk)
    except requests.RequestException as exc:
        raise DownloadError(f"Download failed for {url}: {exc}") from exc

    return destination

