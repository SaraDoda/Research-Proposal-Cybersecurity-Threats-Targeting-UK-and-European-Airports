import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

LOAD DATA
final_df = pd.read_csv(
    "airport_cyber_dissertation_final.csv"
)

print("Dataset Shape:")
print(final_df.shape)

1. INCIDENTS BY YEAR
yearly_incidents = (
    final_df
    .groupby("Year")["Incident_Count"]
    .sum()
    .reset_index()
)

print("\nINCIDENTS BY YEAR")
print(yearly_incidents)

plt.figure(figsize=(10,5))

plt.plot(
    yearly_incidents["Year"],
    yearly_incidents["Incident_Count"],
    marker="o",
    linewidth=2
)

plt.title("Cyber Incidents by Year")
plt.xlabel("Year")
plt.ylabel("Incident Count")
plt.grid(True)

plt.show()

2. INCIDENTS BY COVID PHASE
covid_summary = (
    final_df
    .groupby("covid_phase")["Incident_Count"]
    .sum()
    .reset_index()
)

print("\nINCIDENTS BY COVID PHASE")
print(covid_summary)

plt.figure(figsize=(8,5))

sns.barplot(
    data=covid_summary,
    x="covid_phase",
    y="Incident_Count"
)

plt.title("Cyber Incidents by COVID Phase")
plt.xlabel("COVID Phase")
plt.ylabel("Incident Count")

plt.show()

3. INCIDENTS BY AIRPORT SIZE
size_summary = (
    final_df
    .groupby("airport_size")["Incident_Count"]
    .sum()
    .reset_index()
)

print("\nINCIDENTS BY AIRPORT SIZE")
print(size_summary)

plt.figure(figsize=(8,5))

sns.barplot(
    data=size_summary,
    x="airport_size",
    y="Incident_Count"
)

plt.title("Cyber Incidents by Airport Size")
plt.xlabel("Airport Size")
plt.ylabel("Incident Count")

plt.show()

4. TOP 10 AIRPORTS
top_airports = (
    final_df
    .groupby("Airport")["Incident_Count"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

print("\nTOP 10 AIRPORTS")
print(top_airports)

plt.figure(figsize=(12,6))

top_airports.sort_values().plot(
    kind="barh"
)

plt.title("Top 10 Airports by Cyber Incidents")
plt.xlabel("Incident Count")
plt.ylabel("Airport")

plt.show()

5. PASSENGER TRAFFIC BY YEAR
passengers_year = (
    final_df
    .groupby("Year")["passengers"]
    .sum()
    .reset_index()
)

print("\nPASSENGER TRAFFIC BY YEAR")
print(passengers_year)

plt.figure(figsize=(10,5))

plt.plot(
    passengers_year["Year"],
    passengers_year["passengers"],
    marker="o"
)

plt.title("Passenger Traffic by Year")
plt.xlabel("Year")
plt.ylabel("Passengers")

plt.grid(True)

plt.show()

6. RECOVERY INDEX BY COVID PHASE
recovery_summary = (
    final_df
    .groupby("covid_phase")["recovery_index"]
    .mean()
    .reset_index()
)

print("\nRECOVERY INDEX")
print(recovery_summary)

plt.figure(figsize=(8,5))

sns.barplot(
    data=recovery_summary,
    x="covid_phase",
    y="recovery_index"
)

plt.title("Average Recovery Index by COVID Phase")
plt.xlabel("COVID Phase")
plt.ylabel("Recovery Index")

plt.show()

7. SEVERITY INDEX BY COVID PHASE
severity_summary = (
    final_df
    .groupby("covid_phase")["severity_index"]
    .mean()
    .reset_index()
)

print("\nSEVERITY INDEX")
print(severity_summary)

plt.figure(figsize=(8,5))

sns.barplot(
    data=severity_summary,
    x="covid_phase",
    y="severity_index"
)

plt.title("Average Severity Index by COVID Phase")
plt.xlabel("COVID Phase")
plt.ylabel("Severity Index")

plt.show()

SAVE TABLES
yearly_incidents.to_csv(
    "table_incidents_by_year.csv",
    index=False
)

covid_summary.to_csv(
    "table_incidents_by_covid_phase.csv",
    index=False
)

size_summary.to_csv(
    "table_incidents_by_airport_size.csv",
    index=False
)

print("\nDESCRIPTIVE ANALYSIS COMPLETE")
