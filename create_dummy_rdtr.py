import geopandas as gpd
from pathlib import Path
from shapely.geometry import Polygon


def create_dummy_rdtr(output_path: str = "data/dummy_rdtr.geojson") -> None:
    """Membuat file GeoJSON dummy RDTR bebas NDA untuk pengujian QA/QC spasial.

    Skenario yang sengaja disisipkan:
    1. P001 - Valid: Poligon normal, atribut lengkap.
    2. P002 - Overlap: Bertampalan dengan P001.
    3. P003 - Invalid Geometry: Poligon menyilang (self-intersecting / bowtie).
    4. P004 - Missing Attribute: Kolom zona/sub_zona kosong (None).
    5. P005 - Valid: Poligon normal di sisi lain.
    """
    features = [
        {
            "id_zona": "P001",
            "kode_zona": "R-2",
            "zona": "Perumahan",
            "sub_zona": "Kepadatan Sedang",
            "kecamatan": "Cilandak",
            "kdb_max": 60,
            "klb_max": 1.2,
            "geometry": Polygon(
                [
                    (106.7900, -6.2900),
                    (106.7910, -6.2900),
                    (106.7910, -6.2910),
                    (106.7900, -6.2910),
                    (106.7900, -6.2900),
                ]
            ),
        },
        {
            # Sengaja overlap sebagian dengan P001
            "id_zona": "P002",
            "kode_zona": "K-1",
            "zona": "Perdagangan dan Jasa",
            "sub_zona": "Skala Kota",
            "kecamatan": "Cilandak",
            "kdb_max": 70,
            "klb_max": 4.0,
            "geometry": Polygon(
                [
                    (106.7908, -6.2902),
                    (106.7918, -6.2902),
                    (106.7918, -6.2912),
                    (106.7908, -6.2912),
                    (106.7908, -6.2902),
                ]
            ),
        },
        {
            # Sengaja invalid geometry (self-intersecting / bentuk pita)
            "id_zona": "P003",
            "kode_zona": "RTH-2",
            "zona": "Ruang Terbuka Hijau",
            "sub_zona": "Taman Kecamatan",
            "kecamatan": "Cilandak",
            "kdb_max": 10,
            "klb_max": 0.1,
            "geometry": Polygon(
                [
                    (106.7920, -6.2900),
                    (106.7930, -6.2910),
                    (106.7930, -6.2900),
                    (106.7920, -6.2910),
                    (106.7920, -6.2900),
                ]
            ),
        },
        {
            # Sengaja ada atribut wajib yang kosong (None)
            "id_zona": "P004",
            "kode_zona": "SPU-1",
            "zona": None,
            "sub_zona": None,
            "kecamatan": "Cilandak",
            "kdb_max": 50,
            "klb_max": 2.0,
            "geometry": Polygon(
                [
                    (106.7920, -6.2915),
                    (106.7930, -6.2915),
                    (106.7930, -6.2925),
                    (106.7920, -6.2925),
                    (106.7920, -6.2915),
                ]
            ),
        },
        {
            "id_zona": "P005",
            "kode_zona": "R-3",
            "zona": "Perumahan",
            "sub_zona": "Kepadatan Rendah",
            "kecamatan": "Cilandak",
            "kdb_max": 40,
            "klb_max": 0.8,
            "geometry": Polygon(
                [
                    (106.7900, -6.2915),
                    (106.7910, -6.2915),
                    (106.7910, -6.2925),
                    (106.7900, -6.2925),
                    (106.7900, -6.2915),
                ]
            ),
        },
    ]

    gdf = gpd.GeoDataFrame(features, crs="EPSG:4326")

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    gdf.to_file(out, driver="GeoJSON")
    print(
        f"Berhasil membuat dataset dummy RDTR di: {out.resolve()} ({len(gdf)} poligon)"
    )


if __name__ == "__main__":
    create_dummy_rdtr()
