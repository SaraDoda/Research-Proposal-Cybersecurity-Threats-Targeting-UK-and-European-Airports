import pandas as pd
import requests
from io import BytesIO
from zipfile import ZipFile

YEAR
YEAR = "2020"

GKG COLUMN NAMES
GKG_COLUMNS = [
    "RECORDID",
    "DATE",
    "SourceCollectionIdentifier",
    "SourceCommonName",
    "DocumentIdentifier",
    "Counts",
    "V2Counts",
    "Themes",
    "V2Themes",
    "Locations",
    "V2Locations",
    "Persons",
    "V2Persons",
    "Organizations",
    "V2Organizations",
    "Tone",
    "EnhancedThemes",
    "EnhancedLocations",
    "EnhancedPersons",
    "EnhancedOrganizations",
    "SocialImageEmbeds",
    "SocialVideoEmbeds",
    "Quotes",
    "AllNames",
    "Amounts",
    "TranslationInfo",
    "ExtrasXML"
]

LOAD MASTER FILE LIST
print("Loading master file list...")

master = pd.read_csv(
    "http://data.gdeltproject.org/gdeltv2/masterfilelist.txt",
    sep=" ",
    header=None,
    names=["size", "md5", "url"],
    dtype=str,
    low_memory=False,
    on_bad_lines="skip"
)

FILTER 2020 GKG FILES
gkg = master[
    master["url"].str.contains(
        ".gkg.csv.zip",
        regex=False,
        na=False
    )
]


gkg = gkg[
    gkg["url"].str.contains(
        YEAR,
        na=False
    )
]

print("2020 files:", len(gkg))

gkg = gkg[
    gkg["url"].str.contains(
        r"(000000|060000|120000|180000)\.gkg\.csv\.zip",
        regex=True,
        na=False
    )
]

print("Selected files:", len(gkg))

KEYWORDS
airport_words = [
    "airport",
    "airports",
    "aviation",
    "terminal",
    "runway",
    "heathrow",
    "gatwick",
    "schiphol",
    "frankfurt"
]

cyber_words = [
    "cyber",
    "cybersecurity",
    "computer_security",
    "information_security",
    "ransomware",
    "malware",
    "breach",
    "hack",
    "hacking",
    "ddos",
    "phishing"
]

airport_pattern = "|".join(airport_words)
cyber_pattern = "|".join(cyber_words)

PROCESS FILES
results = []

for i, url in enumerate(gkg["url"], start=1):

    try:

        if i % 100 == 0:
            print(f"Processed {i}/{len(gkg)} files")

        response = requests.get(
            url,
            timeout=120
        )

        if response.status_code != 200:
            continue

        zip_file = ZipFile(
            BytesIO(response.content)
        )

        file_name = zip_file.namelist()[0]

        # ---------------------------------------------
        # ENCODING FIX
        # ---------------------------------------------

        try:

            df = pd.read_csv(
                zip_file.open(file_name),
                sep="\t",
                header=None,
                low_memory=False,
                encoding="utf-8"
            )

        except UnicodeDecodeError:

            df = pd.read_csv(
                zip_file.open(file_name),
                sep="\t",
                header=None,
                low_memory=False,
                encoding="latin1"
            )

        if len(df.columns) != 27:
            continue

        df.columns = GKG_COLUMNS

        airport_mask = (
            df["V2Organizations"]
            .fillna("")
            .str.lower()
            .str.contains(
                airport_pattern,
                na=False
            )
        )

        cyber_mask = (
            df["V2Themes"]
            .fillna("")
            .str.lower()
            .str.contains(
                cyber_pattern,
                na=False
            )
        )

        # AIRPORT AND CYBER
        subset = df[
            airport_mask & cyber_mask
        ]

        if len(subset) > 0:

            subset = subset[
                [
                    "DATE",
                    "DocumentIdentifier",
                    "V2Themes",
                    "V2Locations",
                    "V2Organizations",
                    "Tone"
                ]
            ]

            results.append(subset)

        # ---------------------------------------------
        # BACKUP EVERY 100 FILES
        # ---------------------------------------------

        if i % 100 == 0 and len(results) > 0:

            backup = pd.concat(
                results,
                ignore_index=True
            )

            backup.to_csv(
                "airport_cyber_2020_backup.csv",
                index=False
            )

            print(
                f"Backup saved at file {i}"
            )

    except Exception as e:

        print(f"Error in file {i}: {e}")

  SAVE RESULTS
if len(results) > 0:

    final_df = pd.concat(
        results,
        ignore_index=True
    )

    print(
        "\nRows before deduplication:",
        len(final_df)
    )

    final_df.drop_duplicates(
        inplace=True
    )

    print(
        "Rows after deduplication:",
        len(final_df)
    )

    final_df.to_csv(
        "airport_cyber_2020.csv",
        index=False
    )

    print(
        "\nSaved airport_cyber_2020.csv"
    )

    print(
        "Final records:",
        len(final_df)
    )
