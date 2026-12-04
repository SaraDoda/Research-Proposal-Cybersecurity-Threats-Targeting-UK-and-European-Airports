import pandas as pd
import matplotlib.pyplot as plt

final_df = pd.read_csv(
    "airport_cyber_dissertation_final.csv"
)

print("Dataset Shape:")
print(final_df.shape)

print("\nYears:")
print(sorted(final_df["Year"].unique()))

INCIDENTS BY YEAR
yearly_incidents = (
    final_df
    .groupby("Year")["Incident_Count"]
    .sum()
    .reset_index()
)

print("\nINCIDENTS BY YEAR")
print(yearly_incidents)

PLOT TREND
plt.figure(figsize=(10,5))

plt.plot(
    yearly_incidents["Year"],
    yearly_incidents["Incident_Count"],
    marker="o",
    linewidth=3
)

plt.title(
    "Cyber Incidents at UK and European Airports (2018-2025)"
)

plt.xlabel("Year")
plt.ylabel("Total Incidents")

plt.grid(True)

plt.show()

YEAR-TO-YEAR CHANGE
yearly_incidents["Annual_Change"] = (
    yearly_incidents["Incident_Count"]
    .diff()
)

print("\nYEAR-TO-YEAR CHANGE")
print(yearly_incidents)

SAVE TABLE
yearly_incidents.to_csv(
    "time_series_incidents.csv",
    index=False
)

print("\nTime-Series Analysis Complete")
