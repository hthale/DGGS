# H3 Multi-Resolution Grid Generator

Dieses Skript erzeugt ein H3-Grid für mehrere Auflösungsebenen innerhalb einer definierten Bounding Box (WGS84). Die erzeugten Zellen können als GeoJSON oder KML/KMZ exportiert und in QGIS oder Google Earth visualisiert werden.

# Voraussetzungen

Python 3.11 oder höher

Benötigte Pakete:
pip install h3 geopandas shapely simplekml

# Verwendung

Das Skript erwartet:

eine Bounding Box in WGS84 (minLon, minLat, maxLon, maxLat)

mindestens eine H3-Resolution

optional ein Ausgabeformat und einen Zielordner

Beispiel: Deutschland (GeoJSON)
python h3_test.py --bbox 5.5 47.0 15.5 55.1 --res 2 3 4 --format geojson
Beispiel: Ganze Welt (KMZ für Google Earth)
python h3_test.py --bbox -179.999 -89.999 179.999 89.999 --res 0 1 2 --format kmz

# Ausgabe

Standardmäßig wird ein Ordner erzeugt:

output_h3

Darin befinden sich Dateien pro Resolution, z. B.:

h3_res2.geojson
h3_res3.geojson
h3_res4.geojson

Alternativ werden .kml oder .kmz Dateien erzeugt, wenn das entsprechende Format gewählt wird.

# Visualisierung
QGIS

Layer → Vektorlayer hinzufügen → GeoJSON auswählen

Google Earth Pro

Datei → Öffnen → KMZ oder KML auswählen