# 🛰️ Sentinel Simple Download

[![Coverage](https://img.shields.io/badge/coverage-100%25-brightgreen)](https://github.com/SpatialWorkflowIo/sentinel-simple-download)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-passing-brightgreen)](https://github.com/SpatialWorkflowIo/sentinel-simple-download)
[![Copernicus](https://img.shields.io/badge/data-Copernicus%20STAC-orange)](https://dataspace.copernicus.eu/)
[![Beginner Friendly](https://img.shields.io/badge/beginner-friendly-ff69b4)](https://spatialworkflow.io/)

> **The simplest way to download Sentinel satellite imagery in Python** — filter by date, bounding box, and cloud cover, then download and optionally clip to your area of interest in one command.

---

## What is Sentinel Simple Download?

`sentinel-simple-download` is a beginner-friendly Python CLI and library for fetching **ESA Sentinel-2 satellite imagery** directly from the [Copernicus Data Space Ecosystem](https://dataspace.copernicus.eu/) STAC API.

If you have ever tried to download satellite imagery and got lost in OData portals, WCS endpoints, or complex SDKs — this tool is for you. One command, plain flags, plain output.

**Use cases:**

- 🌍 Land use and land cover change analysis
- 🌱 Vegetation monitoring and NDVI time series
- 🏙️ Urban growth detection
- 🔥 Wildfire / flood extent mapping
- 🎓 Remote sensing courses and tutorials

---

## Features

| Feature | Details |
|---|---|
| **STAC-based search** | Uses the Copernicus Data Space [STAC API](https://dataspace.copernicus.eu/news/2023-9-28-accessing-sentinel-mission-data-new-copernicus-data-space-ecosystem-stac-api) |
| **Cloud cover filter** | Reject scenes above your `--max-cloud` threshold |
| **Date range filter** | Narrow results to any `--date-from` / `--date-to` window |
| **Collection selection** | Default `sentinel-2-l2a`, customisable with `--collection` |
| **Streamed download** | Large files downloaded in chunks — no RAM blow-up |
| **Optional clipping** | Pass `--clip-bbox` to crop the scene with `gdalwarp` |
| **Bearer token auth** | Pass `--token` for authenticated endpoints |
| **100% test coverage** | Every line covered by deterministic unit tests |
| **Python library mode** | Import directly — no CLI required |

---

## Quickstart

### 1. Install

```bash
# Clone the repository
git clone https://github.com/SpatialWorkflowIo/sentinel-simple-download.git
cd sentinel-simple-download

# Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# Install the package
pip install -e .
```

Install with development dependencies (tests + coverage):

```bash
pip install -e ".[dev]"
```

---

### 2. Download your first Sentinel scene

Search scenes over Berlin, Germany for early May 2025 with at most 20% cloud cover, and download:

```bash
sentinel-simple-download \
  --bbox "13.30,52.45,13.55,52.60" \
  --date-from "2025-05-01" \
  --date-to "2025-05-15" \
  --max-cloud 20 \
  --output-dir data
```

The downloaded `.tif` file will appear in `data/`.

---

### 3. Download and clip to a smaller area

Use `--clip-bbox` to automatically crop the scene after download:

```bash
sentinel-simple-download \
  --bbox "13.30,52.45,13.55,52.60" \
  --clip-bbox "13.35,52.47,13.50,52.56" \
  --date-from "2025-05-01" \
  --date-to "2025-05-15" \
  --max-cloud 15 \
  --output-dir data
```

The clipped file is saved next to the original as `<scene-id>_clipped.tif`.

> **Note:** Clipping requires `gdalwarp` on your `PATH`. Install GDAL with:
> - **Ubuntu/Debian:** `sudo apt install gdal-bin`
> - **macOS:** `brew install gdal`
> - **Windows:** [OSGeo4W](https://trac.osgeo.org/osgeo4w/)

---

## All CLI flags

```
sentinel-simple-download [OPTIONS]

Required:
  --bbox TEXT        Bounding box as minx,miny,maxx,maxy (EPSG:4326)
  --date-from TEXT   Start date (YYYY-MM-DD)
  --date-to TEXT     End  date  (YYYY-MM-DD)

Optional:
  --max-cloud FLOAT  Maximum cloud cover as a percentage (default: 20.0)
  --collection TEXT  STAC collection id          (default: sentinel-2-l2a)
  --asset TEXT       Preferred asset key         (default: visual)
  --limit INT        Max scenes to search         (default: 1)
  --output-dir TEXT  Directory for saved files    (default: data)
  --clip-bbox TEXT   Bounding box to clip output  (same format as --bbox)
  --token TEXT       Bearer token for authenticated Copernicus endpoints
```

### Exit codes

| Code | Meaning |
|------|---------|
| `0` | Success |
| `1` | Input validation or download/clip error |
| `2` | No scenes found matching filters |

---

## Authentication

Most Sentinel-2 L2A assets on Copernicus Data Space are publicly accessible. For restricted collections or higher-rate access, obtain an account at [dataspace.copernicus.eu](https://dataspace.copernicus.eu/) and generate a token, then pass it with:

```bash
sentinel-simple-download ... --token "YOUR_ACCESS_TOKEN"
```

---

## Python library usage

You can use the package directly inside your own scripts without the CLI:

```python
from pathlib import Path
from sentinel_simple_download.client import SentinelStacClient
from sentinel_simple_download.download import download_file
from sentinel_simple_download.models import SearchParams

# Define your search
params = SearchParams(
    bbox=(13.30, 52.45, 13.55, 52.60),
    date_from="2025-05-01",
    date_to="2025-05-15",
    max_cloud_cover=20,
    collection="sentinel-2-l2a",
    limit=5,
)

# Search the Copernicus STAC catalog
client = SentinelStacClient()
items = client.search(params)

# Pick the most-recent scene
scene = client.select_best_item(items)
if scene is None:
    print("No scenes found.")
else:
    # Resolve the download URL for the visual asset
    url = client.choose_asset_url(scene, "visual")

    # Stream-download the file
    out_path = download_file(url, Path("data/my_scene.tif"))
    print(f"Downloaded to: {out_path}")
```

### Clipping programmatically

```python
from sentinel_simple_download.clip import clip_raster
from pathlib import Path

clip_raster(
    input_path=Path("data/my_scene.tif"),
    output_path=Path("data/my_scene_clipped.tif"),
    bbox=(13.35, 52.47, 13.50, 52.56),
)
```

---

## How it works

```
User input (--bbox, --date-from, --max-cloud …)
        │
        ▼
  parse_bbox()  →  SearchParams (validated)
        │
        ▼
  SentinelStacClient.search()
  POST https://catalogue.dataspace.copernicus.eu/stac/search
        │
        ▼
  select_best_item()  (most recent datetime wins)
        │
        ▼
  choose_asset_url()  (prefers requested asset key)
        │
        ▼
  download_file()  (streamed, chunked)
        │
        ▼
  clip_raster()  (optional — calls gdalwarp)
        │
        ▼
  Output .tif file
```

---

## Project layout

```text
sentinel_simple_download/
  __init__.py       Package version
  cli.py            CLI entrypoint (argparse)
  client.py         Copernicus STAC search and scene selection
  clip.py           gdalwarp-based raster clipping
  download.py       Streamed HTTP download
  exceptions.py     Custom exception hierarchy
  models.py         Input validation and STAC payload building
tests/
  test_cli.py
  test_client.py
  test_clip.py
  test_download.py
  test_models.py
pyproject.toml      Package metadata, CLI script, coverage config
README.md
```

---

## Running tests

```bash
# Run tests with coverage report (100% required)
pytest

# Run with HTML coverage report
pytest --cov-report=html
open htmlcov/index.html
```

---

## Troubleshooting

### No scenes found

- Widen your date range — cloud-free days vary by region and season.
- Increase `--max-cloud`. Values of 30–50 work well for most regions.
- Double-check your `--bbox` order: `minx,miny,maxx,maxy` (`longitude_west,latitude_south,longitude_east,latitude_north`).

### Clipping fails with `gdalwarp not found`

Install GDAL on your system (see [Quickstart → Step 3](#3-download-and-clip-to-a-smaller-area)). The Python package does **not** bundle GDAL binaries.

### Download is very slow

Sentinel GeoTIFFs can be several hundred MB. Run with a stable connection; the downloader uses streamed chunked transfer so the process is safely resumable if you retry.

---

## Learn more about Sentinel and remote sensing

Looking to go further with Sentinel satellite imagery analysis? Check out the tutorials and guides at **[spatialworkflow.io](https://spatialworkflow.io/)** — covering remote sensing workflows, cloud cover filtering strategies, bounding box selection, and beginner-to-intermediate GIS automation.

### Related topics

- Download Sentinel-2 imagery with Python
- Copernicus STAC API Python example
- ESA satellite imagery downloader CLI
- Sentinel-2 cloud cover filter Python
- Bounding box raster clip gdalwarp Python
- Remote sensing beginner tutorial Python
- Free satellite imagery download script

---

## Contributing

Pull requests are welcome. Please ensure:

1. All tests pass: `pytest`
2. Coverage remains at 100%: enforced automatically by `pytest-cov`
3. New features come with tests in `tests/`

---

## License

MIT — see [LICENSE](LICENSE) for details.

---

*Built with ❤️ for the remote sensing community. More geospatial tools at [spatialworkflow.io](https://spatialworkflow.io/).*

