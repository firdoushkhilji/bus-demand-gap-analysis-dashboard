# Bus Route Demand and Vehicle Allocation Dashboard for England

MSc Data Science, 7005SCN Individual Research Project, Coventry University. Ethics approval: CU P197087.

Final version: tag `v1.0-final`.

Repository (university GitHub): https://github.coventry.ac.uk/khiljif/bus-demand-gap-analysis-dashboard

Public copy (github.com): https://github.com/firdoushkhilji/bus-demand-gap-analysis-dashboard

Live dashboard: https://bus-demand-gap-analysis-dashboard.streamlit.app

The live dashboard is deployed from the copy on github.com, because Streamlit Cloud cannot read the university server. The code is the same, apart from one workflow file (`.github/workflows/keepalive.yml`) that keeps the app awake.

## What is this dashboard?

For each of England's 33,755 LSOAs, the project calculates a demand-gap score, groups areas by their time-of-day service pattern (K-means), and moves buses between areas with a linear programme (PuLP/HiGHS).

The results are shown in a Streamlit dashboard. It uses open data only and no prediction models.

## Folders

- `dashboard/`: the Streamlit app (`app.py`) and the processed data it uses
- `tests/`: the automated tests
- `report/`: figures used in the report
- `data/raw/`: raw input files (not committed)
- `notebooks/`: notebooks 01 to 08, the analysis pipeline
- `run_all.sh`: runs every notebook, then the tests
- `requirements-full.txt`: Python packages

## Requirements

Python 3.10 or later. Packages are in `requirements-full.txt`.
No accounts or keys are needed.

## Installation

    git clone https://github.coventry.ac.uk/khiljif/bus-demand-gap-analysis-dashboard.git
    cd bus-demand-gap-analysis-dashboard
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements-full.txt

## Run the dashboard

The processed data is already in `dashboard/data/`, so no raw data is needed.

    streamlit run dashboard/app.py

Sample input: the processed files in `dashboard/data/` (for example `lsoa.parquet`) are included, so the dashboard runs without the raw data.

## Run the tests

    python3 -m pytest tests -v

There are 45 tests. Tests that need `data/clean/` are skipped if that folder is missing.

## Rebuild from raw data

Download the files in the data table below into `data/raw/`, then run `bash run_all.sh`. To run the notebooks by hand, use this order: 01, 04, 02, 05, 03, 06, 07, 08.

## Data

| Dataset | Source | Used for |
|---|---|---|---|
| NaPTAN | DfT | Stop locations | 
| BODS GTFS timetable | DfT | Service frequency | 
| LSOA 2021 boundaries (BSC) | ONS | Geography | 
| Population estimates (LSOA) | ONS | Population, density | 
| Indices of Deprivation 2025 | MHCLG | Deprivation | 
| PTAI 2022 (v2022.1) | UBDC (doi 10.5281/zenodo.8037156) | Validation |
| Annual bus statistics, year ending March 2025 | DfT | Demand and fleet calibration | 

Each dataset is open and used under its own open licence, as listed in Table 3.1 of the report. The raw files are large and are not committed, so download them from the sources above. The processed files in `dashboard/data/` hold open, area-level data only, with no personal data.

## Limitations of this dashboard

- Demand is assumed proportional to population, so the unmet-demand result depends on this.
- The score agrees moderately with PTAI for provision and only weakly for the combined score.
- Timetable data covers one weekday, one Saturday and one Sunday in October 2026.
- Distances use geometric LSOA centres, not where people live.
- The DfT local-authority check covers 55 unitary authorities only.
- Some London LSOAs have no matched stops or service, which may partly be a data gap.

## Licence and third-party code
The code is released under the MIT licence (see `LICENSE`). It uses open-source Python packages listed in `requirements-full.txt`, each under its own licence. Data licences are in the Data section.
