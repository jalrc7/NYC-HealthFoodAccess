import pandas as pd

df = pd.read_csv("outputs/thefinaldata.csv")

# replace these with your actual column names
nta_income = df[["NTA2020", "median_income"]].drop_duplicates()

# convert income to numeric
nta_income["median_income"] = pd.to_numeric(
    nta_income["median_income"],
    errors="coerce"
)

# remove missing income
nta_income = nta_income.dropna(subset=["median_income"])

# find median using only NTAs with income
nyc_median_income = nta_income["median_income"].median()

print(nyc_median_income)
print("Number of NTAs used:", nta_income["NTA2020"].nunique())