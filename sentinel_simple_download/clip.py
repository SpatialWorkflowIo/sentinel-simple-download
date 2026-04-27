from __future__ import annotations

import subprocess
from pathlib import Path

from sentinel_simple_download.exceptions import ClipFailedError, ClipToolMissingError
from sentinel_simple_download.models import BBox


def clip_raster(input_path: Path, output_path: Path, bbox: BBox, overwrite: bool = True) -> Path:
    min_x, min_y, max_x, max_y = bbox
    output_path.parent.mkdir(parents=True, exist_ok=True)

    command = [
        "gdalwarp",
        "-te",
        str(min_x),
        str(min_y),
        str(max_x),
        str(max_y),
        "-te_srs",
        "EPSG:4326",
        "-of",
        "GTiff",
    ]
    if overwrite:
        command.append("-overwrite")
    command.extend([str(input_path), str(output_path)])

    try:
        subprocess.run(command, capture_output=True, text=True, check=True)
    except FileNotFoundError as exc:
        raise ClipToolMissingError(
            "gdalwarp not found. Install GDAL to enable clipping."
        ) from exc
    except subprocess.CalledProcessError as exc:
        detail = exc.stderr.strip() or "gdalwarp failed"
        raise ClipFailedError(detail) from exc

    return output_path

