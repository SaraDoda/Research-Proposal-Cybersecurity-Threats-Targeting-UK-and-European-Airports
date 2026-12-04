import pandas as pd
import matplotlib.pyplot as plt

from sklearn.preprocessing import StandardScaler
from scipy.cluster.hierarchy import linkage, dendrogram, fcluster

LOAD DATA
final_df = pd.read_csv(
    "airport_cyber_dissertation_final.csv"
)

print("Dataset Shape:")
print(final_df.shape)

SELECT VARIABLES
cluster_df = final_df[
    [
        "passengers",
        "Incident_Count",
        "severity_index",
        "recovery_index"
    ]
]

SCALE VARIABLES
scaler = StandardScaler()

X = scaler.fit_transform(
    cluster_df
)

HIERARCHICAL CLUSTERING
linked = linkage(
    X,
    method="ward"
)

DENDROGRAM
plt.figure(figsize=(15,8))

dendrogram(
    linked,
    truncate_mode="level",
    p=5
)

plt.title(
    "Hierarchical Clustering Dendrogram"
)

plt.xlabel(
    "Observations"
)

plt.ylabel(
    "Euclidean Distance"
)

plt.grid(True)

plt.show()

print("\nDendrogram Complete")

#ASSIGN 5 CLUSTERS

final_df["Cluster"] = fcluster(
    linked,
    t=5,
    criterion="maxclust"
)

#CLUSTER SIZES

print(
    final_df["Cluster"]
    .value_counts()
    .sort_index()
)

CLUSTER SUMMARY
cluster_summary = (
    final_df
    .groupby("Cluster")
    [
        [
            "passengers",
            "Incident_Count",
            "severity_index",
            "recovery_index"
        ]
    ]
    .mean()
    .round(2)
)

print("\nCluster Summary")

print(cluster_summary)

plt.figure(figsize=(10,6))

sns.scatterplot(
    data=final_df,
    x="passengers",
    y="Incident_Count",
    hue="Cluster",
    palette="Set1"
)

plt.title("Airport Clusters")
plt.show()

SAVE RESULTS
cluster_summary.to_csv(
    "hierarchical_cluster_summary.csv"
)

final_df.to_csv(
    "airport_cyber_dissertation_clustered.csv",
    index=False
)

print("\nHierarchical Clustering Complete")
