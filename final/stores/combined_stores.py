
import pandas as pd

import re
from catorgy import add_store_classification_columns


stores = pd.read_csv("outputs/stores.csv")
farmers = pd.read_csv("outputs/farmers_final.csv")

combined_stores = pd.concat([stores, farmers], ignore_index=True)

stores_farmers = add_store_classification_columns(combined_stores)

stores = add_store_classification_columns(stores)

final_cols = [
    "Borough",
    "Operation Type",
    "DBA Name",
    "Georeference",
    "NTA2020",
    "NTAName",
    "Clean Store Name",
    "Store Category",
    "Is Healthy Retailer",
    "Food Access Class",
    "Classification Confidence",
    "Healthy Retailer Flag",
    "Less Healthy Retailer Flag",
    "Needs Manual Review"
]

manual_review = stores_farmers[stores_farmers["Needs Manual Review"] == True].copy()

manual_review.to_csv(
    "outputs/stores_needing_manual_review.csv",
    index=False
)

print(manual_review[["DBA Name"]].count())


stores_farmers = stores_farmers[final_cols].copy()

stores = stores[final_cols]

analysis_df = stores_farmers[
    stores_farmers["Is Healthy Retailer"].notna()
     & (stores_farmers["Is Healthy Retailer"].astype(str).str.strip() != " ")
].copy()


analysis_df.to_csv("outputs/analysis_df.csv", index=False)
stores.to_csv("outputs/stores.csv")

print(stores_farmers["Is Healthy Retailer"].count())



combined_stores.to_csv("outputs/combined_stores.csv", index=False)