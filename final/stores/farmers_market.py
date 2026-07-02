import pandas as pd
import geopandas as gpd
from firstclean import ntas_gdf


farmers = pd.read_csv("datasets/NYCFarmersMarket.csv")

farmers["Year"] = (farmers["Year"].astype(str)
                   .str.replace(",", "", regex=False)
)

farmers_2025 = farmers[farmers["Year"] == "2025"].copy()


farmers_gdf = gpd.GeoDataFrame(
    farmers_2025,
    geometry=gpd.points_from_xy(farmers_2025["Longitude"], farmers_2025["Latitude"]),
    crs="EPSG:4326"
)

ntas_gdf = ntas_gdf[["NTA2020","NTAName", "geometry"]].copy()

farmers_with_neighborhood = gpd.sjoin(
    farmers_gdf,
    ntas_gdf,
    how="left",
    predicate="within"
)



farmers_with_neighborhood["store_category"] = "Farmers Market"
farmers_with_neighborhood["classification_confidence"] = "High"
farmers_with_neighborhood["classification_method"] = "source_label"

farmers_with_neighborhood["City"] = farmers_with_neighborhood["Borough"]
farmers_with_neighborhood["Zip Code"] = None
farmers_with_neighborhood["Operation Type"] = "Farmers Market"
farmers_with_neighborhood["Establishment Type"] = "Farmers Market"
farmers_with_neighborhood["Square Footage"] = None

final_cols = ["Market Name", "Borough", "geometry", "NTA2020", "NTAName", "Operation Type"]



farmers_final = farmers_with_neighborhood[final_cols].copy()

farmers_final = farmers_final.rename(columns={"geometry": "Georeference"})
farmers_final = farmers_final.rename(columns={"Market Name": "DBA Name"})
farmers_final.to_csv("outputs/farmers_final.csv", index=False)

ntas_gdf.to_file("outputs/nta_boundaries.geojson", driver="GeoJSON")