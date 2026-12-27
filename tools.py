from pathlib import Path
from typing import Any
import geopandas as gpd


def check_rdtr_quality(
    file_path: str,
    target_epsg: int = 32748,
    required_cols: list[str] | None = None,
) -> dict[str, Any]:
    """Audit kualitas data spasial RDTR: CRS, validitas geometri, overlap,

    total luas (hektare), dan kelengkapan atribut wajib.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {file_path}")

    gdf = gpd.read_file(path)
    original_crs = str(gdf.crs) if gdf.crs else "UNKNOWN"

    # Reproject ke CRS metrik agar perhitungan luas & overlap akurat (meter/m2)
    gdf_metric = gdf.to_crs(epsg=target_epsg)
    metric_crs_used = f"EPSG:{target_epsg}"

    # 1. Cek validitas geometri
    invalid_mask = ~gdf_metric.geometry.is_valid
    invalid_details = []
    for idx, row in gdf_metric[invalid_mask].iterrows():
        invalid_details.append(
            {
                "row_index": int(idx),
                "id_zona": row.get("id_zona", f"row_{idx}"),
                "reason": "Invalid geometry (misalnya self-intersecting / bowtie)",
            }
        )

    # 2. Cek overlap antar poligon yang valid
    valid_gdf = gdf_metric[~invalid_mask].reset_index(drop=True)
    overlap_samples = []
    overlap_count = 0

    for i in range(len(valid_gdf)):
        for j in range(i + 1, len(valid_gdf)):
            geom_i = valid_gdf.geometry.iloc[i]
            geom_j = valid_gdf.geometry.iloc[j]
            if geom_i.intersects(geom_j):
                inter = geom_i.intersection(geom_j)
                if inter.area > 0:
                    overlap_count += 1
                    overlap_samples.append(
                        {
                            "feature_a": valid_gdf.iloc[i].get("id_zona", f"row_{i}"),
                            "feature_b": valid_gdf.iloc[j].get("id_zona", f"row_{j}"),
                            "overlap_area_m2": round(float(inter.area), 2),
                        }
                    )

    # 3. Cek kelengkapan atribut wajib
    attribute_issues: dict[str, str] = {}
    if required_cols:
        for col in required_cols:
            if col not in gdf.columns:
                attribute_issues[col] = "kolom tidak ditemukan"
            else:
                null_count = int(gdf[col].isna().sum())
                if null_count > 0:
                    attribute_issues[col] = f"{null_count} baris kosong"

    return {
        "file_path": str(path),
        "original_crs": original_crs,
        "metric_crs_used": metric_crs_used,
        "total_features": int(len(gdf)),
        "total_area_ha": round(float(valid_gdf.geometry.area.sum() / 10_000), 4),
        "invalid_geometries_count": len(invalid_details),
        "invalid_details": invalid_details,
        "overlap_count": overlap_count,
        "overlap_samples": overlap_samples,
        "attribute_issues": attribute_issues,
    }
