import h3
import simplekml

def unwrap_lon(coords_lonlat):
    """coords_lonlat: list of (lon, lat). Unwrap longitudes to avoid dateline jumps."""
    out = [list(coords_lonlat[0])]
    for lon, lat in coords_lonlat[1:]:
        prev_lon = out[-1][0]
        # shift lon by ±360 so step is the shorter way
        while lon - prev_lon > 180:
            lon -= 360
        while lon - prev_lon < -180:
            lon += 360
        out.append([lon, lat])
    return [(lon, lat) for lon, lat in out]

RES = 1
OUT = f"h3_world_res{RES}.kmz"

kml = simplekml.Kml()
base_cells = h3.get_res0_cells()

for base in base_cells:
    cells = [base] if RES == 0 else h3.cell_to_children(base, RES)
    for c in cells:
        boundary = h3.cell_to_boundary(c)          # [(lat, lon), ...]
        coords = [(lon, lat) for lat, lon in boundary]  # KML: (lon, lat)
        coords = unwrap_lon(coords)
        coords.append(coords[0])

        pol = kml.newpolygon(name=c)
        pol.outerboundaryis = coords

        pol.tessellate = 1  # wichtig für saubere Darstellung auf der Kugel
        pol.style.linestyle.width = 1
        pol.style.linestyle.color = simplekml.Color.green
        pol.style.polystyle.fill = 0

kml.savekmz(OUT)
print("Fertig:", OUT)
