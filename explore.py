import geopandas as gpd

# Charger les trois couches
regions = gpd.read_file("data/Regions_WGS84.shp")
provinces = gpd.read_file("data/Provinces_WGS84.shp")
communes = gpd.read_file("data/communes_WGS84.shp")

# Voir les colonnes disponibles
print("=== RÉGIONS ===")
print(regions.columns.tolist())
print(regions.head(3))

print("\n=== PROVINCES ===")
print(provinces.columns.tolist())
print(provinces.head(3))

print("\n=== COMMUNES ===")
print(communes.columns.tolist())
print(communes.head(3))