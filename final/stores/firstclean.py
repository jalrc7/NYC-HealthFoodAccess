import pandas as pd
import geopandas as gpd
from shapely import wkt
from catorgy import clean_text, categorize_store, classification_confidence


cols_retail = ["County", "Operation Type","DBA Name", "Georeference"]
cols_2020NTA = ["BoroName", "NTA2020", "NTAName", "the_geom"]

food_retail = pd.read_csv('datasets/Retail_Food2026.csv', usecols=cols_retail)

nta = pd.read_csv('datasets/2020NTA.csv', usecols=cols_2020NTA)


food_retail = food_retail.dropna(subset=['Georeference']).copy()

food_retail = food_retail[
    food_retail["Georeference"].astype(str).str.startswith("POINT")
].copy()

nyc_counties = ["BRONX", "KINGS", "NEW YORK", "QUEENS", "RICHMOND"]

food_retail = food_retail[
    food_retail["County"].isin(nyc_counties)
].copy()

food_retail['Georeference'] = food_retail['Georeference'].apply(wkt.loads)


stores_gdf = gpd.GeoDataFrame(
    food_retail,
    geometry="Georeference",
    crs="EPSG:4326"
)


nta = nta.dropna(subset=["the_geom"]).copy()
nta["geometry"] = nta["the_geom"].apply(wkt.loads)

ntas_gdf = gpd.GeoDataFrame(
    nta,
    geometry="geometry",
    crs="EPSG:4326"
)

# Only keep the column you want to add
ntas_lookup = ntas_gdf[["NTA2020","NTAName", "geometry"]].copy()

# Make sure both layers use the same CRS
ntas_lookup = ntas_lookup.to_crs(stores_gdf.crs)

stores_with_neighborhood = gpd.sjoin(
    stores_gdf,
    ntas_lookup,
    how="left",
    predicate="intersects"
)

stores_with_neighborhood = stores_with_neighborhood.drop(
    columns=["index_right"],
    errors="ignore"
)


print(stores_with_neighborhood.head())

print(
    stores_with_neighborhood["NTAName"]
    .dropna()
    .sort_values()
    .unique()
)
#filter


stores_with_neighborhood["clean_name"] = stores_with_neighborhood["DBA Name"].apply(clean_text)
stores_with_neighborhood["store_category"] = stores_with_neighborhood.apply(categorize_store, axis=1)
stores_with_neighborhood["classification_confidence"] = stores_with_neighborhood["store_category"].apply(
    classification_confidence
)

stores_with_neighborhood["classification_method"] = "keyword_rule"
print(stores_with_neighborhood["store_category"].value_counts())

unclear = stores_with_neighborhood[
    stores_with_neighborhood["store_category"] == "Other / Unclear"
].copy()

unclear[["DBA Name",  "NTAName", "Georeference"]].to_csv(
    "outputs/unclear_stores_for_manual_review.csv",
    index=False
)


unclear_stores = stores_with_neighborhood[
    stores_with_neighborhood["store_category"] == "Other / Unclear"
].copy()
missing_nta = stores_with_neighborhood[
    stores_with_neighborhood["NTA2020"].isna()
].copy()

print("Stores with no NTA match:", len(missing_nta))


final_cols = cols_retail + ["NTA2020", "NTAName"]


stores = stores_with_neighborhood[final_cols].copy()

stores = stores.rename(columns={"County": "Borough"})

stores.to_csv(
    "outputs/stores.csv",
    index=False
)
print("Done. stores.csv exported with NTA2020 added.")

