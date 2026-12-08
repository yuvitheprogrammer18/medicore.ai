# %% [markdown]
# # 01 - EDA: Breast Cancer Wisconsin (Diagnostic)
# Data ships with scikit-learn (no download). 569 samples, 30 numeric features from fine-needle-aspirate images.
# **Scope note:** this predicts malignancy likelihood of an already-detected breast mass.
# It is NOT population cancer-risk prediction and NOT a diagnosis.
#
# Open in VS Code (Python + Jupyter extensions) and click "Run Cell", or run: `python 01_eda_cancer.py`

# %%
from pathlib import Path

import matplotlib
matplotlib.use("Agg") if __name__ == "__main__" else None  # save figures when run as a script
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.datasets import load_breast_cancer

FIG = Path(__file__).resolve().parents[2] / "docs" / "figures" if "__file__" in globals() else Path("../../docs/figures")
FIG.mkdir(parents=True, exist_ok=True)

# %%
raw = load_breast_cancer(as_frame=True)
df = raw.frame.copy()
# In sklearn: target 0 = malignant, 1 = benign. We flip it so 1 = malignant (the class we care about).
df["malignant"] = 1 - df["target"]
df = df.drop(columns="target")
print("Shape:", df.shape)
print("Missing values:", int(df.isna().sum().sum()))
print("Duplicate rows:", int(df.duplicated().sum()))

# %%
print("\nClass balance (1 = malignant):")
print(df["malignant"].value_counts().rename({0: "benign", 1: "malignant"}))
print((df["malignant"].mean() * 100).round(1), "% malignant")

# %%
print(df.describe().T[["mean", "std", "min", "max"]].round(2).head(12))

# %%
corr = df.corr()["malignant"].drop("malignant").sort_values(key=abs, ascending=False)
print("\nTop 10 features correlated with malignancy:")
print(corr.head(10).round(3))

# %%
fig, ax = plt.subplots(figsize=(7, 4))
corr.head(10)[::-1].plot.barh(ax=ax, color="#0F9D9A")
ax.set_title("Top 10 feature correlations with malignancy")
fig.tight_layout()
fig.savefig(FIG / "cancer_top_correlations.png", dpi=150)

# %%
# Many features are near-duplicates (radius / perimeter / area). Check pairs with correlation > 0.95.
feat = df.drop(columns="malignant").corr().abs()
pairs = [(a, b, round(feat.loc[a, b], 3)) for i, a in enumerate(feat.columns) for b in feat.columns[i + 1:] if feat.loc[a, b] > 0.95]
print(f"\n{len(pairs)} feature pairs with |corr| > 0.95 (useful to know for logistic regression):")
for p in pairs[:8]:
    print(" ", p)
print("\nNext: 03_modeling - stratified split, pipelines, LR / RF / XGBoost / LightGBM, recall-focused evaluation.")
