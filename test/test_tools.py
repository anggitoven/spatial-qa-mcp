from pathlib import Path
from tools import check_rdtr_quality
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools import check_rdtr_quality

DUMMY_FILE = Path("data/dummy_rdtr.geojson")


def test_dummy_rdtr_qa_qc():
    """Memastikan check_rdtr_quality menangkap seluruh skenario error di dummy_rdtr.geojson."""
    assert DUMMY_FILE.exists(), (
        "File data/dummy_rdtr.geojson belum ada. Jalankan create_dummy_rdtr.py dulu."
    )

    result = check_rdtr_quality(
        file_path=str(DUMMY_FILE),
        target_epsg=32748,
        required_cols=[
            "id_zona",
            "kode_zona",
            "zona",
            "sub_zona",
            "kdb_max",
            "klb_max",
        ],
    )

    # 1. CRS & jumlah poligon
    assert result["original_crs"] == "EPSG:4326"
    assert result["metric_crs_used"] == "EPSG:32748"
    assert result["total_features"] == 5

    # 2. Menangkap 1 poligon invalid (P003 - bowtie / self-intersecting)
    assert result["invalid_geometries_count"] == 1
    assert len(result["invalid_details"]) == 1

    # 3. Menangkap 1 pasang overlap (P001 & P002)
    assert result["overlap_count"] == 1
    assert result["overlap_samples"][0]["overlap_area_m2"] > 0

    # 4. Menangkap kolom wajib kosong pada P004 (zona & sub_zona)
    assert "zona" in result["attribute_issues"]
    assert "sub_zona" in result["attribute_issues"]
    assert result["attribute_issues"]["zona"] == "1 baris kosong"
    assert result["attribute_issues"]["sub_zona"] == "1 baris kosong"
