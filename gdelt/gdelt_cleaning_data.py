LIBRARIES
import pandas as pd
import numpy as np

LOAD ALL FILES
files = [
    "airport_cyber_2018.csv",
    "airport_cyber_2019.csv",
    "airport_cyber_2020.csv",
    "airport_cyber_2021.csv",
    "airport_cyber_2022.csv",
    "airport_cyber_2023.csv",
    "airport_cyber_2024.csv",
    "airport_cyber_2025.csv"
]

df = pd.concat(
    [pd.read_csv(f, dtype=str) for f in files],
    ignore_index=True
)

print("Original Shape:", df.shape)
print(df.columns.tolist())

CLEAN DATE COLUMN
def clean_date(x):

    if pd.isna(x):
        return pd.NaT

    x = str(x).strip()

    try:

        if len(x) == 19 and "-" in x:
            return pd.to_datetime(x)

        if x.endswith(".0"):
            x = x[:-2]

        if len(x) == 14 and x.isdigit():
            return pd.to_datetime(
                x,
                format="%Y%m%d%H%M%S"
            )

        return pd.NaT

    except:
        return pd.NaT

df["DATE"] = df["DATE"].apply(clean_date)

df = df.dropna(subset=["DATE"])

df["Year"] = df["DATE"].dt.year
df["Month"] = df["DATE"].dt.month

df = df[
    (df["Year"] >= 2018)
    &
    (df["Year"] <= 2025)
]

REMOVE DUPLICATES
before = len(df)

df = df.drop_duplicates(
    subset=["DocumentIdentifier"]
)

duplicates_removed = before - len(df)

print("Duplicates Removed:", duplicates_removed)

CREATE COVID PHASE
conditions = [
    df["Year"] <= 2019,
    (
        (df["Year"] >= 2020)
        &
        (df["Year"] <= 2021)
    ),
    df["Year"] >= 2022
]

covid_labels = [
    "PRE-COVID",
    "DURING-COVID",
    "POST-COVID"
]

df["Covid_phase"] = np.select(
    conditions,
    covid_labels,
    default="Unknown"
)

THREAT CLASSIFICATION
def classify_threat(text):

    text = str(text).upper()

    if any(x in text for x in [
        "RANSOMWARE",
        "LOCKBIT",
        "WANNACRY"
    ]):
        return "Ransomware"

    elif any(x in text for x in [
        "DDOS",
        "DENIAL_OF_SERVICE"
    ]):
        return "DDoS"

    elif any(x in text for x in [
        "DATA_BREACH",
        "DATA_LEAK",
        "INFORMATION_THEFT"
    ]):
        return "Data Breach"

    elif any(x in text for x in [
        "PHISHING",
        "SOCIAL_ENGINEERING"
    ]):
        return "Phishing"

    elif any(x in text for x in [
        "MALWARE",
        "TROJAN",
        "VIRUS"
    ]):
        return "Malware"

    elif "CYBER_ATTACK" in text:
        return "Cyber Attack"

    else:
        return "Other"


df["ThreatType"] = df["V2Themes"].apply(classify_threat)

SEVERITY SCORE
def severity_score(text):

    text = str(text).upper()

    if (
        "RANSOMWARE" in text or
        "DATA_BREACH" in text
    ):
        return 3

    elif (
        "CYBER_ATTACK" in text or
        "MALWARE" in text or
        "DDOS" in text
    ):
        return 2

    return 1


df["Severity"] = df["V2Themes"].apply(
    severity_score
)

LOCATION EXTRACTION
def extract_location(location):

    if pd.isna(location):
        return np.nan

    try:

        first_location = (
            str(location)
            .split(";")[0]
        )

        parts = first_location.split("#")

        if len(parts) >= 2:
            return parts[1].strip()

        return np.nan

    except:
        return np.nan

df["Location"] = (
    df["V2Locations"]
    .apply(extract_location)
)

AIRPORTS
def get_airport(location):

    location = str(location)
airport_map = {

    # UK
    "Heathrow": "HEATHROW",
    "London Heathrow": "HEATHROW",
    "Gatwick": "GATWICK",
    "Manchester": "MANCHESTER",
    "Birmingham": "BIRMINGHAM",
    "Edinburgh": "EDINBURGH",
    "Glasgow": "GLASGOW",
    "Belfast": "BELFAST",
    "Luton": "LUTON",
    "Stansted": "STANSTED",
    "Liverpool": "LIVERPOOL",
    "Bristol": "BRISTOL",
    "Newcastle": "NEWCASTLE",
    "Leeds": "LEEDS BRADFORD",
    "Southampton": "SOUTHAMPTON",
    "Aberdeen": "ABERDEEN",
    "Farnborough": "FARNBOROUGH",
    "Teesside": "TEESSIDE INTERNATIONAL AIRPORT",
    "Aldershot": "HEATHROW",
    "Ambleside": "MANCHESTER",
    "Dorking": "GATWICK",
    "Greater London": "HEATHROW",
    "London": "HEATHROW",
    "Midlands": "EAST MIDLANDS",
    "North Yorkshire": "LEEDS BRADFORD",
    "Northumberland": "NEWCASTLE INTERNATIONAL",
    "Sevenoaks": "GATWICK",
    "Solihull": "BIRMINGHAM",
    "Wilmslow": "MANCHESTER",
    "Sevenoaks": "GATWICK",
    "Sevenoaks": "GATWICK",


    # Ireland
    "Dublin": "DUBLIN",
    "Cork": "CORK",
    "Shannon": "SHANNON",

    # Netherlands
    "Amsterdam": "SCHIPHOL",
    "Schiphol": "SCHIPHOL",
    "Rotterdam": "ROTTERDAM",

    # Germany
    "Frankfurt": "FRANKFURT",
    "Munich": "MUNICH",
    "Berlin": "BERLIN",
    "Hamburg": "HAMBURG",
    "Dusseldorf": "DUSSELDORF",
    "Cologne": "COLOGNE",

    # France
    "Paris": "PARIS",
    "Charles de Gaulle": "PARIS",
    "Orly": "PARIS",
    "Lyon": "LYON",
    "Nice": "NICE",
    "Marseille": "MARSEILLE",

    # Belgium
    "Brussels": "BRUSSELS",

    # Spain
    "Madrid": "MADRID",
    "Barcelona": "BARCELONA",
    "Malaga": "MALAGA",
    "Valencia": "VALENCIA",

    # Italy
    "Rome": "ROME",
    "Milan": "MILAN",
    "Venice": "VENICE",

    # Switzerland
    "Zurich": "ZURICH",
    "Geneva": "GENEVA",

    # Austria
    "Vienna": "VIENNA",

    # Scandinavia
    "Oslo": "OSLO",
    "Copenhagen": "COPENHAGEN",
    "Stockholm": "STOCKHOLM",
    "Helsinki": "HELSINKI"
}

def get_airport(location):

    if pd.isna(location):
        return np.nan

    location = str(location)

    for key, value in airport_map.items():
        if key.lower() in location.lower():
            return value

    return "Unknown"

df["Airport"] = df["Location"].apply(get_airport)

print("Known airports:",
      (df["Airport"] != "Unknown").sum())

print("Unknown airports:",
      (df["Airport"] == "Unknown").sum())

COUNTRY VARIABLE 
def get_country(location):

    location = str(location)
country_map = {

    "United Kingdom": "United Kingdom",
    "England": "United Kingdom",
    "Scotland": "United Kingdom",
    "Wales": "United Kingdom",
    "Northern Ireland": "United Kingdom",
    "Ireland": "Ireland",
    "Germany": "Germany",
    "France": "France",
    "Belgium": "Belgium",
    "Netherlands": "Netherlands",
    "Italy": "Italy",
    "Spain": "Spain",
    "Portugal": "Portugal",
    "Switzerland": "Switzerland",
    "Hungary": "Hungary",
    "Austria": "Austria",
    "Austrian": "Austria",
    "Norway": "Norway",
    "Czech Republic": "Czech Republic"
}


def get_country(location):

    location = str(location)

    for key, value in country_map.items():

        if key.lower() in location.lower():
            return value

    return np.nan

df["Country"] = df["Location"].apply(get_country)

UK & EUROPE FILTER
europe_keywords = [
    "United Kingdom",
    "England",
    "Scotland",
    "Wales",
    "Northern Ireland",
    "Ireland",
    "Germany",
    "France",
    "Belgium",
    "Netherlands",
    "Spain",
    "Italy",
    "Portugal",
    "Switzerland",
    "Hungary",
    "Norway",
    "Denmark",
    "Finland",
    "Austria",
    "Poland",
    "Czech"
]

pattern = "|".join(europe_keywords)

df = df[
    df["Location"]
    .astype(str)
    .str.contains(
        pattern,
        case=False,
        na=False
    )
]

df = df[
    ~df["Location"]
    .astype(str)
    .str.contains(
        "Australia",
        case=False,
        na=False
    )
]

FINAL VARIABLES
df = df[
    [
        "DATE",
        "Year",
        "Month",
        "Location",
        "Country",
        "Airport",
        "ThreatType",
        "Severity",
        "Covid_phase",
        
    ]
]

VALIDATION
print("\nDataset Shape:")
print(df.shape)

print("\nYears:")
print(
    df["Year"]
    .value_counts()
    .sort_index()
)

print("\nThreat Types:")
print(
    df["ThreatType"]
    .value_counts()
)

print("\nMissing Values:")
print(
    df.isnull().sum()
)

SAVE OUTPUTS
df.to_csv(
    "airport_cyber_uk_europe.csv",
    index=False
)

print(
    "\nSaved: airport_cyber_uk_europe.csv"
)
