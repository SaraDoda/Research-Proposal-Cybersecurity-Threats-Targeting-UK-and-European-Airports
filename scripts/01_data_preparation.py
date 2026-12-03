import pandas as pd
import numpy as np

LOAD DATA
cyber = pd.read_csv(
    "airport_cyber_uk_europe.csv"
)

eurostat = pd.read_csv(
    "eurostat_dissertation_ready.csv"
)

caa = pd.read_csv(
    "caa_airport_yearly_clean.csv"
)

print("Cyber:", cyber.shape)
print("Eurostat:", eurostat.shape)
print("CAA:", caa.shape)

print("CYBER")
print(cyber.columns.tolist())

print("\nEUROSTAT")
print(eurostat.columns.tolist())

print("\nCAA")
print(caa.columns.tolist())

RENAME EUROSTAT
eurostat = eurostat.rename(
    columns={
        "airport":"Airport",
        "year":"Year"
    }
)

RENAME CAA 
caa = caa.rename(
    columns={
        "airport":"Airport",
        "year":"Year"
    }
)

COMBINE PASSENGER DATA
airport_data = pd.concat(
    [
        eurostat,
        caa
    ],
    ignore_index=True
)

airport_data = (
    airport_data
    .drop_duplicates(
        subset=[
            "Airport",
            "Year"
        ]
    )
)

print(
    "\nAirport Data Shape:",
    airport_data.shape
)

INCIDENTS PER AIRPORT-YEAR
cyber_summary = (
    cyber
    .groupby(
        [
            "Airport",
            "Year"
        ],
        as_index=False
    )
    .agg(
        Incident_Count=("Airport","size"),
        Avg_Severity=("Severity","mean")
    )
)

print(
    "\nCyber Summary Shape:",
    cyber_summary.shape
)

MERGE CYBER INCEDENTS
final_df = airport_data.merge(
    cyber_summary,
    on=[
        "Airport",
        "Year"
    ],
    how="left"
)

REPLACE MISSING VALUES
final_df["Incident_Count"] = (
    final_df["Incident_Count"]
    .fillna(0)
)

final_df["Avg_Severity"] = (
    final_df["Avg_Severity"]
    .fillna(0)
)

AIRPORT SIZE NUMERIC
size_map = {
    "Small":1,
    "Medium":2,
    "Large":3
}
final_df["Airport_Size_Code"] = (
    final_df["airport_size"]
    .map(size_map)
)

COVID DUMMIES
final_df["Pre_Covid"] = np.where(
    final_df["covid_phase"] == "PRE-COVID",
    1,
    0
)
final_df["During_Covid"] = np.where(
    final_df["covid_phase"] == "DURING-COVID",
    1,
    0
)
final_df["Post_Covid"] = np.where(
    final_df["covid_phase"] == "POST-COVID",
    1,
    0
)

final_df = final_df[
    final_df["Year"].between(2018, 2025)
].copy()

print(
    sorted(
        final_df["Year"].unique()
    )
)

print(final_df.shape)
final_df = final_df[final_df["Year"] <= 2025]

print(final_df["Year"].unique())
print(final_df.shape)

FINAL VALIDATION
print("\n==========================")
print("FINAL VALIDATION")
print("==========================")

print("\nRows:")
print(len(final_df))

print("\nDuplicate Airport-Years:")
print(
    final_df.duplicated(
        subset=[
            "Airport",
            "Year"
        ]
    ).sum()
)

print("\nMissing Values:")
print(
    final_df.isnull().sum()
)

print("\nAirport Size Distribution:")
print(
    final_df["airport_size"]
    .value_counts(dropna=False)
)

print("\nCOVID Phases:")
print(
    final_df["covid_phase"]
    .value_counts()
)

SAVE FILE
final_df.to_csv(
    "airport_cyber_dissertation_final.csv",
    index=False
)
print(
    "\nSaved: airport_cyber_dissertation_final.csv"
)
