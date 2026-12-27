# Spatial QA MCP Server (`spatial-qa-mcp`)

A Model Context Protocol (MCP) server built with Python and **MCP 2.x (`MCPServer`)** that enables AI assistants to audit spatial zoning datasets (RDTR/RTRW) automatically using **GeoPandas** and **Shapely**.

Designed with data privacy in mind—demonstrated using synthetic, NDA-free dummy GeoJSON data for local testing and CI-friendly validation.

## Features
- **CRS Verification & Reprojection**: Automatically reprojects input layers to a metric CRS (default: `EPSG:32748` / UTM Zone 48S) for accurate area and overlap calculations.
- **Geometry Validation**: Detects invalid geometries (e.g., self-intersecting / bowtie polygons) and reports exact row indices and zone IDs.
- **Topology Overlap Check**: Identifies overlapping polygons and computes the exact overlap area in square meters ($m^2$).
- **Schema & Attribute Completeness**: Checks required zoning attributes (e.g., `id_zona`, `kode_zona`, `zona`, `sub_zona`, `kdb_max`, `klb_max`) for missing/null values.
- **Automated Unit Testing**: Includes a `pytest` suite validating all 4 spatial QA/QC error scenarios.

## Project Structure
```text
spatial-mcp-server/
├── data/
│   └── dummy_rdtr.geojson      # Synthetic 5-polygon test dataset
├── test/
│   └── test_tools.py           # Automated pytest suite
├── create_dummy_rdtr.py        # Script to generate NDA-free test data
├── tools.py                    # Core GeoPandas spatial QA/QC logic
├── server.py                   # MCP 2.x server exposing `audit_rdtr_layer`
├── .gitignore
└── README.md
```

## Quick Start

### 1. Install Dependencies
```bash
pip install geopandas shapely pytest "mcp[cli]"
```

### 2. Generate Synthetic Test Data
```bash
python create_dummy_rdtr.py
```

### 3. Run Unit Tests
```bash
python -m pytest
```

### 4. Sample Output (`audit_rdtr_layer`)
Running the audit on `data/dummy_rdtr.geojson` returns:
```json
{
  "original_crs": "EPSG:4326",
  "metric_crs_used": "EPSG:32748",
  "total_features": 5,
  "invalid_geometries_count": 1,
  "overlap_count": 1,
  "overlap_samples": [
    {
      "feature_a": "P001",
      "feature_b": "P002",
      "overlap_area_m2": 1958.24
    }
  ],
  "attribute_issues": {
    "zona": "1 baris kosong",
    "sub_zona": "1 baris kosong"
  }
}
```

## Running the MCP Server
```bash
python server.py
```
Or inspect interactively via MCP Inspector:
```bash
mcp dev server.py
```
