
import pandas as pd
import geopandas as gpd
from shapely import wkt
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
from income import income_nta


pov_rate = pd.read_csv("outputs/nyc_poverty.csv")
restaurants = pd.read_csv("outputs/restaurants_with_nta.csv")

#combined_food = pd.concat(
#   [filtered_stores, farmers_final],
#  ignore_index=True
#)
#ombined_food.to_csv("outputs/combined_food.csv", index=False)


finaldata2 = pd.merge(
    restaurants,
    income_nta,
    left_on="NTA2020",
    right_on="NTACode",
    how="left"
)

thefinaldata = pd.merge(
    finaldata2,
    pov_rate,
    on="NTA2020",
    how= "outer"
)

#finaldata3 = pd.merge(
#   finaldata2,
#    pov_rate,
#  on="NTA2020",
#   how= "outer"
#)

#finaldata2 = finaldata2.set_geometry("geometry")


finaldata2.to_csv("outputs/finaldata2.csv", index=False)

thefinaldata.to_csv("outputs/thefinaldata.csv", index=False)

#finaldata3.to_csv("outputs/finaldata3.csv", index=False)

#store_points = finaldata3.copy()



# Use Georeference as the real store point geometry
#store_points = gpd.GeoDataFrame(
 #   store_points,
  #  geometry="Georeference",
  #  crs="EPSG:4326"
#)

## Drop extra geometry/polygon columns
#store_points = store_points.drop(columns=["geometry", "the_geom"], errors="ignore")

#store_points.to_file("outputs/store_points.geojson", driver="GeoJSON")


import geopandas as gpd
from shapely import wkt

#nta_polygons = finaldata3.copy()
#nta_polygons = nta_polygons.dropna(subset=["the_geom"]).copy()

#nta_polygons.to_csv("outputs/ntacsv.csv", index=False)
# Convert WKT text into real polygon geometry
#nta_polygons["the_geom"] = nta_polygons["the_geom"].apply(wkt.loads)

# One row per neighborhood
#nta_polygons = nta_polygons.drop_duplicates(subset=["NTACode"]).copy()


# Use the_geom as active geometry
#nta_polygons = gpd.GeoDataFrame(
  #  nta_polygons,
 #   geometry="the_geom",
  #  crs="EPSG:4326"
#)


# Drop the point/empty geometry columns
#nta_polygons = nta_polygons.drop(columns=["Georeference", "geometry"], errors="ignore")

#nta_polygons.to_file("outputs/nta_polygons.geojson", driver="GeoJSON")

# 2. NTA polygon map
#nta_polygon = finaldata2.copy()

#nta_polygon["geometry"] = nta_polygon["the_geom"].apply(swkt.loads)
#nta_polygon = gpd.GeoDataFrame(nta_polygon, geometry="geometry", crs="EPSG:4326")

#nta_polygon.to_file("outputs/nta_polygon.geojson", driver="GeoJSON")

