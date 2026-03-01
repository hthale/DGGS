# h3_multires_grid.py
# pip install h3 geopandas shapely simplekml

from __future__ import annotations
import argparse
from pathlib import Path

import h3
import geopandas as gpd
from shapely.geometry import Polygon

try:
    import simplekml 
except ImportError:
    simplekml = None


def latlon_poly_from_bbox(min_lon: float, min_lat: float, max_lon: float, max_lat: float) -> h3.LatLngPoly:
    # H3 will (lat, lon)
    return h3.LatLngPoly([
        (min_lat, min_lon),
        (min_lat, max_lon),
        (max_lat, max_lon),
        (max_lat, min_lon),
        (min_lat, min_lon),
    ])


def h3_cells_to_gdf(cells: list[str], res: int) -> gpd.GeoDataFrame:
    rows = []
    for c in cells:
        boundary = h3.cell_to_boundary(c)  # [(lat, lon), ...]
        poly = Polygon([(lon, lat) for lat, lon in boundary])  # shapely: (x=lon, y=lat)
        rows.append({"h3": c, "res": res, "geometry": poly})

    gdf = gpd.GeoDataFrame(rows, crs="EPSG:4326")
    # optional: parent id (hilfreich fürs Drilldown)
    if res > 0:
        gdf["parent"] = gdf["h3"].apply(lambda x: h3.cell_to_parent(x, res - 1))
    else:
        gdf["parent"] = None
    return gdf


def write_kml(gdf: gpd.GeoDataFrame, out_path: Path, name_field: str = "h3") -> None:
    if simplekml is None:
        raise RuntimeError("simplekml nicht installiert. Installiere: pip install simplekml")

    kml = simplekml.Kml()
    for _, row in gdf.iterrows():
        geom = row.geometry
        if geom.is_empty:
            continue
        coords = list(geom.exterior.coords)  # (lon, lat)
        pol = kml.newpolygon(name=str(row[name_field]))
        pol.outerboundaryis = [(lon, lat) for lon, lat in coords]
        pol.style.linestyle.width = 1
        pol.style.polystyle.fill = 0  # nur Umrandung (Google Earth bleibt schneller)
        pol.tessellate = 1

    # save as .kml or .kmz
    if out_path.suffix.lower() == ".kmz":
        kml.savekmz(str(out_path))
    else:
        kml.save(str(out_path))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bbox", nargs=4, type=float, metavar=("MINLON", "MINLAT", "MAXLON", "MAXLAT"),
                    help="Bounding box in WGS84")
    ap.add_argument("--res", nargs="+", type=int, required=True, help="H3 resolutions, e.g. --res 0 1 2")
    ap.add_argument("--outdir", type=str, default="output_h3", help="Output folder")
    ap.add_argument("--format", choices=["geojson", "kml", "kmz", "both"], default="geojson")
    args = ap.parse_args()

    if not args.bbox:
        raise SystemExit("Bitte --bbox MINLON MINLAT MAXLON MAXLAT angeben (oder Script erweitern für Polygon-Datei).")

    min_lon, min_lat, max_lon, max_lat = args.bbox
    poly = latlon_poly_from_bbox(min_lon, min_lat, max_lon, max_lat)

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    for res in args.res:
        cells = list(h3.polygon_to_cells(poly, res))
        gdf = h3_cells_to_gdf(cells, res)

        if args.format in ("geojson", "both"):
            geo_path = outdir / f"h3_res{res}.geojson"
            gdf.to_file(geo_path, driver="GeoJSON")

        if args.format in ("kml", "kmz", "both"):
            suffix = ".kml" if args.format == "kml" else ".kmz" if args.format == "kmz" else ".kmz"
            kml_path = outdir / f"h3_res{res}{suffix}"
            write_kml(gdf, kml_path)

        print(f"res {res}: {len(gdf)} Zellen -> {outdir}")

if __name__ == "__main__":
    main()