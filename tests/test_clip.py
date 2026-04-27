from __future__ import annotations

import subprocess
from pathlib import Path
from unittest.mock import patch

import pytest

from sentinel_simple_download.clip import clip_raster
from sentinel_simple_download.exceptions import ClipFailedError, ClipToolMissingError


def test_clip_raster_runs_gdalwarp(tmp_path: Path) -> None:
    src = tmp_path / "in.tif"
    dst = tmp_path / "out.tif"
    src.write_bytes(b"x")

    with patch("sentinel_simple_download.clip.subprocess.run") as mocked_run:
        result = clip_raster(src, dst, (1, 2, 3, 4))

    assert result == dst
    cmd = mocked_run.call_args.args[0]
    assert cmd[0] == "gdalwarp"
    assert "-overwrite" in cmd


def test_clip_raster_handles_missing_gdal(tmp_path: Path) -> None:
    src = tmp_path / "in.tif"
    dst = tmp_path / "out.tif"
    src.write_bytes(b"x")

    with patch("sentinel_simple_download.clip.subprocess.run", side_effect=FileNotFoundError):
        with pytest.raises(ClipToolMissingError):
            clip_raster(src, dst, (1, 2, 3, 4))


def test_clip_raster_wraps_process_errors(tmp_path: Path) -> None:
    src = tmp_path / "in.tif"
    dst = tmp_path / "out.tif"
    src.write_bytes(b"x")

    err = subprocess.CalledProcessError(1, ["gdalwarp"], stderr="clip failed")
    with patch("sentinel_simple_download.clip.subprocess.run", side_effect=err):
        with pytest.raises(ClipFailedError) as caught:
            clip_raster(src, dst, (1, 2, 3, 4), overwrite=False)

    assert "clip failed" in str(caught.value)

