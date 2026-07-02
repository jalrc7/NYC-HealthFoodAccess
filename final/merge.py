import pandas as pd 
import geopandas as gpd
from shapely import wkt
from restuarants import rest_loc

nta_gdf = gpd.read_file("outputs/ntacsv.csv")

cols_2020NTA = ["BoroCode","CountyFIPS","NTA2020", "NTAName","the_geom" ]

nta2020 = pd.read_csv("datasets/2020NTA.csv")
nta2020 = nta2020.dropna(subset=["the_geom"]).copy()
nta2020["the_geom"] = nta2020["the_geom"].apply(wkt.loads)

nta_gdf = gpd.GeoDataFrame(
    nta2020,
    geometry="the_geom",
    crs="EPSG:4326"
)

nta_gdf.to_file("outputs/nyc_nta.geojson", driver="GeoJSON")

restaurants_with_nta = gpd.sjoin(
    rest_loc,
    nta_gdf,
    how="left",
    predicate="within"
)

geom_col = restaurants_with_nta.geometry.name

restaurants_with_nta.drop(columns=[geom_col]).to_csv(
    "outputs/restaurants_with_nta.csv",
    index=False
)

#print(restaurants_with_nta[["DBA Name", "Restaurant_Category", "NTAName_x"]].head())
#print(restaurants_with_nta["NTAName_x"].value_counts().head())

print(nta_gdf.geometry.geom_type.value_counts())
print(restaurants_with_nta.geometry.geom_type.value_counts())

restaurants_with_nta.to_file("outputs/rest_nta.geojson", driver="GeoJSON")