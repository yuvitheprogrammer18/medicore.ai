# %% [markdown]
# # 02 - EDA: Pima Indians Diabetes
# Download the CSV (UCI or Kaggle "Pima Indians Diabetes Database") and save it as `data/raw/pima_diabetes.csv`.
# Expected columns: Pregnancies, Glucose, BloodPressure, SkinThickness, Insulin, BMI, DiabetesPedigreeFunction, Age, Outcome.
# 768 rows, adult women of Pima heritage - a narrow population, so results do not generalise to everyone.
# Check and note the dataset licence in data/README.md.

# %%
from pathlib import Path

import matplotlib
matplotlib.use("Agg") if __name__ == "__main__" else None
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2] if "__file__" in globals() else Path("../..")
CSV = ROOT / "data" / "raw" / "pima_diabetes.csv"
FIG = ROOT / "docs" / "figures"
FIG.mkdir(parents=True, exist_ok=True)

if not CSV.exists():
    raise SystemExit(f"Dataset not found: {CSV}\nDownload the Pima Indians Diabetes CSV and save it there.")

# %%
df = pd.read_csv(CSV)
print("Shape:", df.shape)
print(df.head())
print("\nClass balance (Outcome = 1 means diabetes):")
print(df["Outcome"].value_counts())
print((df["Outcome"].mean() * 100).round(1), "% positive")

# %% [markdown]
# ## Hidden missing values
# In this dataset a value of 0 for Glucose, BloodPressure, SkinThickness, Insulin or BMI is physiologically impossible.
# It means "not measured". Treat these zeros as missing (NaN) and impute INSIDE the training pipeline to avoid leakage.

# %%
cols = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]
zeros = (df[cols] == 0).sum().to_frame("zeros_as_missing")
zeros["percent"] = (zeros["zeros_as_missing"] / len(df) * 100).round(1)
print(zeros)

clean = df.copy()
clean[cols] = clean[cols].replace(0, np.nan)
print("\nMedians after treating zeros as missing:")
print(clean[cols].median().round(1))

# %%
corr = clean.corr()["Outcome"].drop("Outcome").sort_values(key=abs, ascending=False)
print("\nCorrelation with Outcome:")
print(corr.round(3))

# %%
fig, axes = plt.subplots(2, 4, figsize=(14, 6))
for ax, col in zip(axes.ravel(), [c for c in clean.columns if c != "Outcome"]):
    clean.loc[clean["Outcome"] == 0, col].plot.hist(ax=ax, alpha=0.6, bins=20, label="no diabetes", color="#2563EB")
    clean.loc[clean["Outcome"] == 1, col].plot.hist(ax=ax, alpha=0.6, bins=20, label="diabetes", color="#DC2626")
    ax.set_title(col)
axes[0, 0].legend()
fig.tight_layout()
fig.savefig(FIG / "diabetes_distributions.png", dpi=150)
print("\nSaved docs/figures/diabetes_distributions.png")
print("Next: 03_modeling - stratified split, imputer + scaler pipelines, calibration, SHAP.")
