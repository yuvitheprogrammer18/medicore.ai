# Data

**All data in this project is public or synthetic. No real patient data, ever.**

- `raw/` — public datasets
  - Pima Indians Diabetes (CSV): download from UCI or Kaggle and save as `raw/pima_diabetes.csv`. Check and note the license.
  - Breast Cancer Wisconsin (Diagnostic): loaded in code with `sklearn.datasets.load_breast_cancer()`; no download needed.
- `synthetic/` — generated demo patients, appointments, labs (gitignored; recreate with the seed scripts).
