import os
import pandas as pd

# Make sure outputs folder exists
os.makedirs("outputs", exist_ok=True)

# -----------------------------
# 1. Load tract-level income data
# -----------------------------

cols = ["geoid", "name", "B19013001"]

income_data = pd.read_csv(
    "datasets/5yrMedianIncome.csv",
    usecols=cols,
    dtype={"geoid": str}
)

# Remove the first metadata row
income_data = income_data.iloc[1:].copy()

# Keep only census tract rows
# Census tract rows start with 14000US
# This removes rows like 16000US3651000 New York, NY
non_tract_income_rows = income_data[income_data["geoid"].astype(str).str.startswith("14000US")].copy()

non_tract_income_rows.to_csv(
    "outputs/non_tract_income_rows_removed.csv",
    index=False
)

income_data = income_data[
    income_data["geoid"].astype(str).str.startswith("14000US")
].copy()

# Clean GEOID: extract the final 11 census tract digits
income_data["GEOID"] = (
    income_data["geoid"]
    .astype(str)
    .str.strip()
    .str.extract(r"(\d{11})$")[0]
)

# Convert income to number
income_data["B19013001"] = pd.to_numeric(
    income_data["B19013001"],
    errors="coerce"
)

# Save rows where income is missing BEFORE dropping them
missing_income_rows = income_data[
    income_data["B19013001"].isna()
].copy()

missing_income_rows.to_csv(
    "outputs/missing_income_rows.csv",
    index=False
)

# Drop missing income rows for the actual median calculation
income_valid = income_data.dropna(subset=["B19013001"]).copy()


# -----------------------------
# 2. Load census tract to NTA key
# -----------------------------

key = pd.read_csv(
    "datasets/2020_CensusTracts.csv",
    usecols=["GEOID", "CountyFIPS", "NTACode", "NTAName"],
    dtype={"GEOID": str}
)

# Clean GEOID
key["GEOID"] = (
    key["GEOID"]
    .astype(str)
    .str.strip()
    .str.replace(r"\.0$", "", regex=True)
)

# Make sure GEOID is 11 digits
key = key[key["GEOID"].str.len() == 11].copy()


# -----------------------------
# 3. Check if GEOIDs match before merging
# -----------------------------

print("Income GEOID examples:")
print(income_valid["GEOID"].head(10).tolist())

print("\nKey GEOID examples:")
print(key["GEOID"].head(10).tolist())

print("\nIncome GEOID lengths:")
print(income_valid["GEOID"].str.len().value_counts())

print("\nKey GEOID lengths:")
print(key["GEOID"].str.len().value_counts())


# -----------------------------
# 4. Check partners using outer merge
# -----------------------------

tract_partner_check = pd.merge(
    income_valid,
    key,
    on="GEOID",
    how="outer",
    indicator=True
)

print("\nMerge check:")
print(tract_partner_check["_merge"].value_counts())

# Save unmatched rows
income_without_nta = tract_partner_check[
    tract_partner_check["_merge"] == "left_only"
].copy()

key_without_valid_income = tract_partner_check[
    tract_partner_check["_merge"] == "right_only"
].copy()

income_without_nta.to_csv(
    "outputs/income_without_nta_match.csv",
    index=False
)

key_without_valid_income.to_csv(
    "outputs/key_without_valid_income_match.csv",
    index=False
)


# -----------------------------
# 5. Do the actual merge
# -----------------------------

income_with_nta = pd.merge(
    income_valid,
    key,
    on="GEOID",
    how="left",
    validate="many_to_one"
)

# Save actual missing NTA matches as rows, not just True/False
missing_nta_matches = income_with_nta[
    income_with_nta["NTACode"].isna()
].copy()

missing_nta_matches.to_csv(
    "outputs/missing_nta_matches.csv",
    index=False
)


# -----------------------------
# 6. Calculate total tracts per NTA
# -----------------------------

nta_total_tracts = (
    key
    .groupby(["NTACode", "NTAName"], as_index=False)
    .agg(
        total_tracts=("GEOID", "nunique")
    )
)


# -----------------------------
# 7. Aggregate valid tract income to NTA level
# -----------------------------

income_nta = (
    income_with_nta
    .dropna(subset=["NTACode", "NTAName"])
    .groupby(["NTACode", "NTAName"], as_index=False)
    .agg(
        median_income=("B19013001", "median"),
        tracts_with_income=("GEOID", "nunique")
    )
)


# -----------------------------
# 8. Add coverage check
# -----------------------------

income_nta = income_nta.merge(
    nta_total_tracts,
    on=["NTACode", "NTAName"],
    how="left"
)

income_nta["missing_income_tracts"] = (
    income_nta["total_tracts"] - income_nta["tracts_with_income"]
)

income_nta["income_coverage_pct"] = (
    income_nta["tracts_with_income"] / income_nta["total_tracts"] * 100
).round(1)


# -----------------------------
# 9. Save final NTA income file
# -----------------------------

income_nta.to_csv(
    "outputs/income_nta.csv",
    index=False
)


# -----------------------------
# 10. Print final checks
# -----------------------------

print("\nFinal income_nta preview:")
print(income_nta.head())

print("\nNTA rows:", len(income_nta))
print("Duplicate NTACode count:", income_nta["NTACode"].duplicated().sum())

print("\nLowest income coverage NTAs:")
print(
    income_nta
    .sort_values("income_coverage_pct")
    .head(15)
    [["NTACode", "NTAName", "median_income", "tracts_with_income", "total_tracts", "missing_income_tracts", "income_coverage_pct"]]
)

print("\nFiles saved:")
print("outputs/income_nta.csv")
print("outputs/missing_income_rows.csv")
print("outputs/non_tract_income_rows_removed.csv")
print("outputs/income_without_nta_match.csv")
print("outputs/key_without_valid_income_match.csv")
print("outputs/missing_nta_matches.csv")