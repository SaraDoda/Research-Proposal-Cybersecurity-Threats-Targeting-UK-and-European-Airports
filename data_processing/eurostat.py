EUROSTAT DATASET

LIBRARIES
import pandas as pd
import numpy as np

LOAD DATA
df = pd.read_csv(
    r"C:\Users\sarad\Downloads\eurostat1.csv"
)

print("Original Shape:")
print(df.shape)

print("\nColumns:")
print(df.columns)

CLEAN COLUMNS
df.columns = (
    df.columns
      .str.strip()
      .str.lower()
      .str.replace(" ", "_")
      .str.replace(r"[^\w]", "", regex=True)
)

KEEP ONLY REQUIRED VARIABLES
df = df[
    [
        "rep_airp",
        "time_period",
        "obs_value",
        "tra_meas"
    ]
]

print("\nColumns retained:")
print(df.columns.tolist())

CONVERT DATA TYPES
df = df[
    df["tra_meas"] == "Passengers carried"
]

print("\nRows after passenger filter:")
print(len(df))

RENAME VARIABLES
df = df.rename(
    columns={
        "rep_airp": "airport",
        "obs_value": "passengers"
    }
)

YEAR
df["year"] = pd.to_numeric(
    df["time_period"],
    errors="coerce"
)

PASSENGERS NUMERIC
df["passengers"] = pd.to_numeric(
    df["passengers"],
    errors="coerce"
)

REMOVE MISSING
df = df.dropna(
    subset=[
        "airport",
        "year",
        "passengers"
    ]
)

KEEP YEARS OF INTEREST
df = df[
    df["year"].between(
        2018,
        2025
    )
]

print("\nCurrent Shape:")
print(df.shape)

AIRPORT-YEAR AGGREGATION
eurostat = (
    df
    .groupby(
        [
            "airport",
            "year"
        ],
        as_index=False
    )
    .agg(
        passengers=("passengers", "sum")
    )
)

print("\nAirport-Year Dataset Shape:")
print(eurostat.shape)

BASELINE 2019
baseline = (
    eurostat
    .loc[
        eurostat["year"] == 2019,
        ["airport", "passengers"]
    ]
    .rename(
        columns={
            "passengers": "baseline_2019"
        }
    )
)

eurostat = eurostat.merge(
    baseline,
    on="airport",
    how="left"
)

REMOVE AIRPORTS WITHOUT BASELINE
eurostat = eurostat.dropna(
    subset=["baseline_2019"]
)

eurostat = eurostat[
    eurostat["baseline_2019"] > 0
]

AIRPORT SIZE
eurostat["airport_size"] = pd.cut(
    eurostat["baseline_2019"],
    bins=[
        0,
        5_000_000,
        25_000_000,
        float("inf")
    ],
    labels=[
        "Small",
        "Medium",
        "Large"
    ],
    include_lowest=True
)

print("\nAirport Size Distribution:")
print(
    eurostat["airport_size"]
    .value_counts(dropna=False)
)

print("\nMissing Baseline:")
print(
    eurostat["baseline_2019"]
    .isna()
    .sum()
)

COVID PHASE
conditions = [
    eurostat["year"] <= 2019,
    eurostat["year"].between(2020, 2022),
    eurostat["year"] >= 2023
]

choices = [
    "PRE-COVID",
    "DURING-COVID",
    "POST-COVID"
]

eurostat["covid_phase"] = np.select(
    conditions,
    choices,
    default="Other")

SEVERITY INDEX
eurostat["severity_index"] = (
    (
        eurostat["baseline_2019"]
        -
        eurostat["passengers"]
    )
    /
    eurostat["baseline_2019"]
) * 100

eurostat["severity_index"] = (
    eurostat["severity_index"]
    .replace(
        [np.inf, -np.inf],
        np.nan
    )
    .fillna(0)
    .clip(lower=0)
)

RECOVERY INDEX
eurostat["recovery_index"] = (
    eurostat["passengers"]
    /
    eurostat["baseline_2019"]
) * 100

eurostat["recovery_index"] = (
    eurostat["recovery_index"]
    .replace(
        [np.inf, -np.inf],
        np.nan
    )
    .fillna(0)
)

FINAL VARIABLES
eurostat = eurostat[
    [
        "airport",
        "year",
        "passengers",
        "baseline_2019",
        "airport_size",
        "covid_phase",
        "severity_index",
        "recovery_index"
    ]
]

FINAL VALIDATION
print("\nMissing Values:")
print(eurostat.isnull().sum())

print("\nYears:")
print(sorted(eurostat["year"].unique()))

print("\nShape:")
print(eurostat.shape)

duplicates = eurostat.duplicated(
    subset=["airport", "year"]
).sum()

print("\nAirport-Year Duplicates:")
print(duplicates)

SAVE FILES
eurostat.to_csv(
    "eurostat_dissertation_ready.csv",
    index=False
)

print(
    "\nSaved: eurostat_dissertation_ready.csv"
)

print("\nSCRIPT COMPLETED SUCCESSFULLY")
