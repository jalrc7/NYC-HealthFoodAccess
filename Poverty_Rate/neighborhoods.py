import pandas as pd 
import openpyxl

doc = pd.read_excel('datasets/Neighbor_povrate.xlsx', engine='openpyxl')

cols = ["GeogName", "GeoID","Borough", "PopPvU1E", "PBwPvE", "PBwPvP", "PBwPvZ"]

pov_rate = doc[cols].copy()

pov_rate = pov_rate.rename(
    columns={
        "GeogName": "NTAName",
        "GeoID": "NTA2020",
        "Borough": "Borough",
        "PopPvU1E": "Poverty_Universe",
        "PBwPvE": "Below_Poverty_Count",
        "PBwPvP": "Poverty_Rate",
        "PBwPvZ": "Poverty_Rate_MOE"
    }
)

numeric_cols = [
    "Poverty_Universe",
    "Below_Poverty_Count",
    "Poverty_Rate",
    "Poverty_Rate_MOE"
]

for col in numeric_cols:
    pov_rate[col] = pd.to_numeric(
        pov_rate[col]
        .astype(str)
        .str.replace(",", "", regex=False)
        .str.replace("(X)", "", regex=False)
        .str.strip(),
        errors="coerce"
    )

print(pov_rate.dtypes)
print(pov_rate.head())

nyc_poverty = pov_rate.copy()

nyc_poverty = nyc_poverty.dropna(
    subset=["Poverty_Rate"]
)

nyc_sorted = nyc_poverty.sort_values(
    "Poverty_Rate",
    ascending=True
)

print(
    nyc_sorted[
        [
            "NTAName",
            "NTA2020",
            "Poverty_Rate",
            "Poverty_Rate_MOE",
            "Poverty_Universe"
        ]
    ].to_string(index=False)
)

nyc_sorted.to_csv(
    "outputs/nyc_poverty.csv",
    index=False
)

#poverty percentiles

nyc_poverty["Poverty_Percentile"] = (
    nyc_poverty["Poverty_Rate"]
    .rank(method="average", pct=True)
    * 100
)
nyc_sorted.to_csv(
    "outputs/nyc_poverty.csv",
    index=False
)

targets = {
    "Low poverty": 20,
    "Middle poverty": 50,
    "High poverty": 80
}

selected_rows = []

for category, target in targets.items():
    candidate_index = (
        nyc_poverty["Poverty_Percentile"] - target
    ).abs().idxmin()

    candidate = nyc_poverty.loc[candidate_index].copy()
    candidate["Poverty_Category"] = category

    selected_rows.append(candidate)

selected_neighborhoods = pd.DataFrame(selected_rows)

selected_neighborhoods.to_csv("outputs/selected_neighborhoods.csv", index=False)

print(
    selected_neighborhoods[
        [
            "Poverty_Category",
            "Borough",
            "NTAName",
            "NTA2020",
            "Poverty_Rate",
            "Poverty_Rate_MOE",
            "Poverty_Percentile",
            "Poverty_Universe"
        ]
    ].to_string(index=False)
)

original_neighborhoods = [
    "Greenpoint",
    "Williamsburg",
    "South Williamsburg",
    "Bushwick (West)",
    "Bushwick (East)",
    "Ridgewood"
]

print(
    nyc_poverty[
        nyc_poverty["NTAName"].isin(original_neighborhoods)
    ][
        [
            "NTAName",
            "Poverty_Rate",
            "Poverty_Rate_MOE",
            "Poverty_Percentile"
        ]
    ].sort_values("Poverty_Rate")
)