import pandas as pd
import statsmodels.api as sm
import seaborn as sns
import matplotlib.pyplot as plt

from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.stats.diagnostic import het_breuschpagan

#LOAD DATA
final_df = pd.read_csv(
    "airport_cyber_dissertation_final.csv"
)

print("Dataset Shape:")
print(final_df.shape)

#DEFINE VARIABLES
X = final_df[
    [
        "Airport_Size_Code",
        "passengers",
        "severity_index",
        "recovery_index"
    ]
]

#REGRESSION MODEL
X_reg = sm.add_constant(X)

model = sm.OLS(
    y,
    X_reg
).fit()

print(model.summary())

#VIF TEST
vif = pd.DataFrame()

vif["Variable"] = X.columns

vif["VIF"] = [
    variance_inflation_factor(
        X.values,
        i
    )
    for i in range(X.shape[1])
]

print("\nVIF RESULTS")
print(vif)

#CORRELATION MATRIX
plt.figure(figsize=(8,6))

sns.heatmap(
    X.corr(),
    annot=True,
    cmap="coolwarm",
    fmt=".2f"
)

plt.title(
    "Correlation Matrix"
)

plt.show()

PREDICTIONS & RESIDUALS
predictions = model.predict(X_reg)
residuals = y - predictions

#RESIDUAL PLOT
plt.figure(figsize=(8,6))

plt.scatter(
    predictions,
    residuals,
    alpha=0.5
)

plt.axhline(
    y=0,
    color="red",
    linestyle="--"
)

plt.xlabel("Predicted Values")
plt.ylabel("Residuals")

plt.title(
    "Residual Plot"
)

plt.show()


y = final_df["Incident_Count"]

#QQ PLOT
sm.qqplot(
    residuals,
    line="45"
)

plt.title(
    "Q-Q Plot"
)

plt.show()

#BREUSCH-PAGAN TEST
bp = het_breuschpagan(
    residuals,
    X_reg
)

print("\nBreusch-Pagan Test")
print("LM Statistic:", bp[0])
print("P-value:", bp[1])

#SAVE RESULTS
with open(
    "regression_results.txt",
    "w"
) as f:

    f.write(
        model.summary().as_text()
    )

print("\nRegression Analysis Complete")
