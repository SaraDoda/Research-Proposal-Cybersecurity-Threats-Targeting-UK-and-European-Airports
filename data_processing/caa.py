CAA DATASET

LIBRARIES

import pandas as pd
import numpy as np

LOAD CAA FILES
files = [
    r"C:\Users\sarad\Downloads\caa_2018.csv",
    r"C:\Users\sarad\Downloads\caa_2019.csv",
    r"C:\Users\sarad\Downloads\caa_2020.csv",
    r"C:\Users\sarad\Downloads\caa_2021.csv",
    r"C:\Users\sarad\Downloads\caa_2022.csv",
    r"C:\Users\sarad\Downloads\caa_2023.csv",
    r"C:\Users\sarad\Downloads\caa_2024.csv",
    r"C:\Users\sarad\Downloads\caa_2025.csv"
]

dfs = []

for file in files:

    print(f"Loading {file}")

    df = pd.read_csv(
        file,
        low_memory=False,
        encoding="latin1"
    )

    dfs.append(df)

caa = pd.concat(
    dfs,
    ignore_index=True
)

CLEAN COLUMN NAMES
caa.columns = (
    caa.columns
    .str.replace("ï»¿", "", regex=False)
    .str.strip()
    .str.lower()
)

print(caa.columns.tolist())

BASIC CLEANING
caa["rundate"] = pd.to_datetime(
    caa["rundate"],
    errors="coerce"
)

caa["year"] = caa["rundate"].dt.year

caa["airport"] = (
    caa["rpt_apt_name"]
    .astype(str)
    .str.strip()
)

caa["passengers"] = pd.to_numeric(
    caa["total_pax_tp"],
    errors="coerce"
)

KEEP VARIABLES
caa = caa[
    [
        "airport",
        "year",
        "passengers"
    ]
]

DROP MISSING
caa = caa.dropna()

AIRPORT-YEAR DATASET
caa_yearly = (
    caa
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
print(caa_yearly.shape)

BASELINE 2019
baseline = (
    caa_yearly
    .query("year == 2019")
    [["airport", "passengers"]]
    .rename(
        columns={
            "passengers": "baseline_2019"
        }
    )
)

caa_yearly = caa_yearly.merge(
    baseline,
    on="airport",
    how="left"
)

caa_yearly = caa_yearly.dropna(
    subset=["baseline_2019"]
)

CHECK BASELINE
missing = caa_yearly[
    caa_yearly["baseline_2019"].isna()
]

print("\nAirports Missing Baseline:")
print(
    missing[
        ["airport", "year"]
    ].sort_values(
        ["airport", "year"]
    )
)

AIRPORT SIZE
caa_yearly["airport_size"] = pd.cut(
    caa_yearly["baseline_2019"],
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
    caa_yearly["airport_size"]
    .value_counts(dropna=False)
)

COVID PHASE
conditions = [
    caa_yearly["year"] <= 2019,
    caa_yearly["year"].between(2020, 2022),
    caa_yearly["year"] >= 2023
]

choices = [
    "PRE-COVID",
    "DURING-COVID",
    "POST-COVID"
]

caa_yearly["covid_phase"] = np.select(
    conditions,
    choices,
    default="Other"
)

SEVERITY INDEX
caa_yearly["severity_index"] = (
    (
        caa_yearly["baseline_2019"]
        - caa_yearly["passengers"]
    )
    /
    caa_yearly["baseline_2019"]
) * 100

caa_yearly["severity_index"] = (
    caa_yearly["severity_index"]
    .replace([np.inf, -np.inf], np.nan)
    .fillna(0)
    .clip(lower=0)
)

RECOVERY INDEX
caa_yearly["recovery_index"] = (
    caa_yearly["passengers"]
    /
    caa_yearly["baseline_2019"]
) * 100

caa_yearly["recovery_index"] = (
    caa_yearly["recovery_index"]
    .replace(
        [np.inf, -np.inf],
        np.nan
    )
    .fillna(0)
)

DUPLICATE CHECK
duplicates = (
    caa_yearly
    .duplicated(
        subset=[
            "airport",
            "year"
        ]
    )
    .sum()
)

print("\nDuplicate airport-years:")
print(duplicates)

FINAL VALIDATION
print("\nYears:")
print(
    sorted(
        caa_yearly["year"].unique()
    )
)

print("\nAirport Size Distribution:")

print(
    caa_yearly["airport_size"]
    .value_counts(
        dropna=False
    )
)

print("\nRows:")
print(len(caa_yearly))

print("\nMissing Values:")
print(caa_yearly.isnull().sum())

print("\nDataset Preview:")
print(caa_yearly.head())

print("\nDataset Shape:")
print(caa_yearly.shape)

SAVE FILE
caa_yearly.to_csv(
    "caa_airport_yearly_clean.csv",
    index=False
)

print(
    "\nSaved: caa_airport_yearly_clean.csv"
)

print("\nCombined rows:")
print(len(caa))
