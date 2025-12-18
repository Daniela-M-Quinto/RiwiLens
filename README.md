# RiwiLens

RiwiLens is a small ETL / analysis workspace containing Jupyter notebooks and helper scripts to connect to a Postgres database, generate or populate sample data, run basic cleaning, and produce CSV exports for further analysis.

## Contents
- `conecction_db.ipynb` - Safe population and data-creation notebook (upserts, sample data, username replacement).
- `analysis_DB.ipynb` - Exploratory Data Analysis (EDA): load tables, compute KPIs, and export samples for Power BI or other tools.
- `cleaning_DB.ipynb` - Cleaning and quality checks: normalize columns, convert date fields, drop duplicates, and produce quality reports.
- `scripts/randomize_dates.py` - Standalone script to detect date-like CSV columns and inject randomized dates (keeps repeats allowed, avoids making all values identical).
- `exports/` - Notebook exports (CSV samples) produced by the EDA and export cells.
- `cleaned/` - Cleaned CSV outputs and generated quality reports.

## Setup
1. Create a Python 3.9+ environment and install dependencies used by the notebooks:

```powershell
pip install pandas numpy sqlalchemy psycopg2-binary python-dotenv faker matplotlib seaborn plotly
```

2. Provide database credentials using a `.env` file at the project root or environment variables. Required variables used by the notebooks/scripts:

- `DB_USER` (default: `postgres`)
- `DB_PASS` or `DB_PASSWORD` (required if the kernel does not have a live `engine` variable)
- `DB_HOST` (default: lumisdb.cl0wc426ugro.us-east-2.rds.amazonaws.com)
- `DB_PORT` (default: `5432`)
- `DB_NAME` (default: `postgres`)

Example `.env` snippet:

```
DB_USER=postgres
DB_PASS=your_password_here
DB_HOST=lumisdb.cl0wc426ugro.us-east-2.rds.amazonaws.com
DB_PORT=5432
DB_NAME=postgres
```

## How to use

1. Open the notebooks with JupyterLab / VS Code and run cells in order. Typical workflow:
	- Run `conecction_db.ipynb` to create or populate reference tables and sample data (it uses retry-safe reads and guarded inserts to avoid duplicate errors).
	- Run `cleaning_DB.ipynb` to normalize and clean `Attendances` and `ClanCoders`, then export cleaned CSVs to `./cleaned` and a quality report to `./cleaned/reports`.
	- Run `analysis_DB.ipynb` to compute KPIs, load samples, and export key tables to `./exports` for Power BI.

2. To run the date-randomizer on exported CSVs (this modifies CSVs in-place):

```powershell
python scripts\randomize_dates.py
```

Behavior: the script detects date-like columns and will either fully randomize values when the column has very low variance (or all-equal values) or leave it unchanged. Repetition is allowed by design — the goal is to avoid every row having exactly the same timestamp while preserving realistic repeats.

## Files produced
- `./exports/*.csv` — samples and exported tables created by the EDA and export cells.
- `./cleaned/*_cleaned.csv` — cleaned CSV versions of targeted tables.
- `./cleaned/reports/quality_report_*.csv` — column-level null-count reports used to inspect data quality.

## Notes and safety
- Notebooks include protective checks (recreate engine from `.env`, filter existing (CoderId,SkillId) pairs before inserts, retry-safe reads) to reduce the chance of accidental duplicate inserts or connection failures.
- Always back up `./exports` or `./cleaned` before running scripts that modify files in-place.

## Next steps / suggestions
- Save KPI figures from `analysis_DB.ipynb` to `./exports/eda_kpis/` if you intend to ingest visuals into BI tools.
- If you want different randomization rules for dates (e.g., fully unique timestamps or targeting specific columns), edit `scripts/randomize_dates.py` or use the date-randomization cell inside `analysis_DB.ipynb`.

If you want, I can run the cleaning notebook now or update the README with environment-specific instructions — tell me which next step you prefer.
