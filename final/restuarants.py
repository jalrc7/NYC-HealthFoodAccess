import pandas as pd
import geopandas as gpd
import re
import html

import shapely
from shapely import wkt

restaurants = pd.read_csv("datasets/restaurants.csv")

# Convert Inspection Date into datetime
restaurants["INSPECTION DATE"] = pd.to_datetime(
    restaurants["INSPECTION DATE"],
    errors="coerce"
)

# Keep only inspections before 2026
restaurants = restaurants[
    restaurants["INSPECTION DATE"].dt.year < 2026
].copy()

# Drop duplicate restaurants using CAMIS
restaurants = restaurants.drop_duplicates(subset=["CAMIS"]).copy()

print(restaurants["INSPECTION DATE"].dt.year.value_counts().sort_index())
print(restaurants.shape)

# Column names
name_col = "DBA"
cuisine_col = "CUISINE DESCRIPTION"

# Clean text because your data has things like &amp; and &#39;
restaurants[name_col] = restaurants[name_col].fillna("").apply(html.unescape)
restaurants[cuisine_col] = restaurants[cuisine_col].fillna("").apply(html.unescape)

restaurants["name_clean"] = restaurants[name_col].str.lower().str.strip()
restaurants["cuisine_clean"] = restaurants[cuisine_col].str.lower().str.strip()

# Fast food chains / obvious quick-service names
fast_food_chains = [
    "mcdonald", "burger king", "wendy", "popeyes", "kfc",
    "taco bell", "subway", "dunkin", "chick-fil-a",
    "five guys", "shake shack", "white castle",
    "domino", "pizza hut", "papa john",
    "chipotle", "wingstop", "checkers",
    "kennedy fried chicken", "crown fried chicken"
]

# Cuisine types that are usually quick-service / fast-food exposure
fast_food_cuisines = [
    "hamburgers",
    "chicken",
    "pizza",
    "sandwiches",
    "hotdogs",
    "hotdogs/pretzels"
]

# Not exactly fast food, but still important for food environment
sweets_snacks_cuisines = [
    "donuts",
    "bakery products/desserts",
    "frozen desserts",
    "bottled beverages",
    "coffee/tea",
    "juice, smoothies, fruit salads",
    "bagels/pretzels"
]

chain_pattern = "|".join(re.escape(chain) for chain in fast_food_chains)

def classify_food_environment(row):
    name = row["name_clean"]
    cuisine = row["cuisine_clean"]

    if re.search(chain_pattern, name) or cuisine in fast_food_cuisines:
        return "Fast Food / Quick Service"

    if cuisine in sweets_snacks_cuisines:
        return "Sweets / Snacks / Beverages"

    return "Other Restaurants"

restaurants["Restaurant_Category"] = restaurants.apply(
    classify_food_environment,
    axis=1
)

restaurants["Fast_Food_Flag"] = (
    restaurants["Restaurant_Category"] == "Fast Food / Quick Service"
)

# Save a regular CSV too
restaurants.to_csv("outputs/restaurants_categorized.csv", index=False)

print(restaurants[[cuisine_col, name_col, "Fast_Food_Flag", "Restaurant_Category"]].head(30))
print(restaurants["Restaurant_Category"].value_counts())


restaurants_geo = restaurants.dropna(subset=["Location"]).copy()

restaurants_geo["Location"] = restaurants_geo["Location"].apply(wkt.loads)
# Drop anything that failed
restaurants_geo = restaurants_geo.dropna(subset=["Location"]).copy()


rest_loc = gpd.GeoDataFrame(
    restaurants_geo,
    geometry = "Location",
    crs="EPSG:4326"
)

rest_loc.to_file("outputs/restaurants.geojson", driver="GeoJSON")

