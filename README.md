# Reference Evapotranspiration (ETo) Methods Comparison

[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.18615049-blue)](https://doi.org/10.5281/zenodo.18615049)
[![CI](https://github.com/brunomartinsmv/eto-methods-comparison/actions/workflows/reproduce.yml/badge.svg)](https://github.com/brunomartinsmv/eto-methods-comparison/actions/workflows/reproduce.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Cite this repository](https://img.shields.io/badge/citation-CITATION.cff-blue.svg)](CITATION.cff)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![Results](https://img.shields.io/badge/results-summary_rankings.csv-informational.svg)](outputs/tables/summary_rankings.csv)
[![Contact](https://img.shields.io/badge/contact-GitHub%20Issues-lightgrey.svg)](https://github.com/brunomartinsmv/eto-methods-comparison/issues)

This repository compares 20 alternative ET₀ methods with FAO-56 Penman-Monteith. It includes the Python pipeline, method rankings, data-quality reports, uncertainty and sensitivity analyses, optional PCA, and instructions for reproducing the outputs.

## Demonstration results

This repository now configures **20 alternative ET0 methods plus Penman-Monteith FAO-56 as reference**. FAO-56 PMT and the Valiantzas temperature-radiation equation are calculated and kept out of the default ranking. The current demonstration workflow runs end to end for two contrasting Brazilian climates:
- **Piracicaba, SP** (Cwa, humid subtropical with dry winter)
- **Manaus, AM** (Af, tropical rainforest)

Manaus and Piracicaba are demonstration sites, not a fixed multicity study design. Additional full-data sites can be added through `configs/sites.yml` without changing the code structure.

Petrolina (INMET A307) is in the same workbook with station status Pane and with temperature, humidity, wind, pressure, and rain. It is configured as a temperature-humidity-wind case, not as a third Penman-Monteith site. The reader does not estimate radiation. A fair semiarid Penman-Monteith comparison still needs a radiation-bearing series. `python -m scripts.cli validate-data --site petrolina --year 2024` labels that station-status flag in the quality report. See `docs/data_provenance.md`.

The current 2024 daily tables give Priestley-Taylor an RMSE of 1.03 mm d⁻¹ in Manaus and 0.50 mm d⁻¹ in Piracicaba. Makkink has an RMSE of 0.42 mm d⁻¹ in Piracicaba. Camargo overestimates the reference in Manaus (MBE +0.97 mm d⁻¹) and underestimates it in Piracicaba (MBE −1.86 mm d⁻¹).

These comparisons describe agreement with the calculated reference for one year. They do not establish a general ranking across climates. The corrected Hargreaves-Samani series comes from the spreadsheet; its calibration history is not reproduced by this pipeline.

See [`outputs/tables/summary_rankings.csv`](outputs/tables/summary_rankings.csv) for rankings by site and scale. The default composite ranking uses several metrics and can differ from the RMSE order in the figure below.

![Daily RMSE for the eight methods with the lowest error at each site](outputs/figures/methods_rmse_overview.svg)

*Daily RMSE (mm d⁻¹) against FAO-56 Penman–Monteith. Each panel shows the eight methods with the lowest RMSE for that site; smaller values indicate closer agreement.*

`plots --site manaus` regenerates the overview for Manaus alone. Use `MPLCONFIGDIR=/tmp/matplotlib-cache python -m scripts.cli plots --all-sites` to restore both panels.

Per-method metrics remain in `outputs/tables/{site}_{daily|monthly}_metrics.csv`. The reproducibility workflow now also writes data-quality reports, uncertainty/sensitivity tables, bias-by-ETo-bin figures, summary rankings, and optional PCA outputs. After running `compute-eto`, metrics use the pipeline-calculated ET0 series in `outputs/results/{site}_daily_eto.csv`; if those files are absent, the legacy precomputed columns in `data/cleaned/` remain the fallback.

---

## Outputs

### Results for demonstration sites
Run the pipeline to generate:

**Metric tables** (`outputs/tables/`)
- `summary_rankings.csv`, All methods ranked by site (Manaus, Piracicaba), scale (daily, monthly), and selected ranking rule
- `{site}_daily_metrics.csv`, RMSE, MAE, MBE, Pearson r, R², Willmott d, confidence c, Kling–Gupta efficiency (`kge`), percent bias (`pbias`), and performance classification for daily estimates
- `{site}_daily_metrics_radiation_screen.csv`, The same daily metrics on days inside the FAO-56/ASCE radiation envelope. The full-year table is unchanged
- `{site}_monthly_metrics.csv`, Same metrics aggregated monthly
- `{site}_bootstrap_metric_intervals.csv`, Bootstrap confidence intervals for RMSE, MAE, and MBE. The default draws days independently and records `block_length` 1. `--bootstrap moving-block` keeps contiguous daily blocks and records the length used.
- `{site}_seasonal_error_metrics.csv`, Seasonal error diagnostics
- `{site}_bias_by_eto_bin.csv`, Bias summarized by Penman-Monteith ETo range
- `{site}_limited_data_metrics.csv`, Penman-Monteith with FAO-56 substitutes for missing wind, humidity, or radiation, plus Hargreaves-Samani and Turc, scored against the full-data reference on the same days (`limited-data`)
- `{site}_sensitivity_penman_monteith_relative.csv`, Monthly and annual Penman-Monteith relative sensitivity coefficients. `sensitivity --method penman_monteith` writes this table from a ±1% central difference. The ±50% one-at-a-time sweep is `{site}_sensitivity_{method}.csv`
- Start with `summary_rankings.csv` to compare methods at each site.

**Figures** (`outputs/figures/{site}/`)
- Taylor diagrams (daily and monthly), Visual summary of method agreement
- Scatter plots, Method vs Penman-Monteith comparisons
- Time series, Temporal patterns over the year
- Monthly totals, Seasonal ETo accumulation by method
- Bias-by-ETo-bin plots, Bias behavior across low-to-high reference ETo ranges
- Optional PCA biplots, Meteorological driver structure when `pca` is run

**Intermediate data** (`data/cleaned/`, `outputs/results/`)
- Cleaned daily time series: `data/cleaned/{site}_daily.csv`
- 7-day rolling means: `outputs/results/{site}_rolling_7d.csv`
- Monthly aggregations: `outputs/results/{site}_monthly_totals.csv`
- Computed daily ETo series: `outputs/results/{site}_daily_eto.csv`

**Reports** (`outputs/reports/`)
- `{site}_data_quality.csv` and `data_quality_summary.csv`, Missing-value, date-range, interpolation, and radiation-envelope audits
- `{site}_radiation_screen.csv`, Daily Rs/Ra and Rs/Rso flags for the clear-sky envelope
- `{site}_uncertainty_sensitivity.md`, Site-level uncertainty and sensitivity narrative
- `summary.csv` and `summary.md`, Best method by site, temporal scale, rank, and ranking rule
- `summary_rankings.md`, Readable version of the ranked method table

### Adding sites
Additional sites need compatible meteorological data and site metadata:
- Add site metadata to `configs/sites.yml`
- Add compatible data to `data/raw/` or adapt the reader for your source format
- Keep method metadata in `configs/methods.yml`
- Run the same pipeline and get the same output structure for any number of configured sites

---

## Quick start

### Prerequisites
- **Python 3.10 or higher** (CI uses Python 3.12)
  - Check your version: `python3 --version`
- **pip** for package management
- **Git** for cloning the repository

### Installation

**1. Clone the repository**
```bash
git clone https://github.com/brunomartinsmv/eto-methods-comparison.git
cd eto-methods-comparison
```

**2. Verify data is present**
```bash
ls data/raw/
```

You should see `Evapo.xlsx` among the files. It contains the raw meteorological data for Piracicaba and Manaus (2024).

**3. Create a virtual environment** (recommended to avoid dependency conflicts)
```bash
python3 -m venv .venv
```

**4. Activate the virtual environment**
```bash
# On macOS/Linux:
source .venv/bin/activate

# On Windows (Command Prompt):
.venv\Scripts\activate.bat

# On Windows (PowerShell):
.venv\Scripts\Activate.ps1
```
Your prompt should now show `(.venv)` prefix.

**5. Install dependencies**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```
This installs: pandas, numpy, matplotlib, openpyxl, and scientific libraries.

For development and test workflows, install the package with development dependencies:

```bash
pip install -e ".[dev]"
```

### Recommended workflow

For a first run (and for full regeneration), use:

```bash
MPLCONFIGDIR=/tmp/matplotlib-cache python -m scripts.cli quickstart --year 2024
```

This command:

1. Checks that `data/raw/Evapo.xlsx` is present (fails early with a clear message if not)
2. Cleans data, computes ET₀, metrics, figures, validation, and rankings
3. Writes feasibility + site HTML reports
4. Exports the supplement package
5. Builds `outputs/index.html` for browsing results

Then open `outputs/index.html` in a browser.

For a single configured site:

```bash
python -m scripts.cli quickstart --year 2024 --site manaus
```

**Step-by-step alternative** (when you want more control):

```bash
python -m scripts.cli inspect --site manaus          # Check which methods are feasible
python -m scripts.cli run-site --site manaus --compute-eto  # Full pipeline for one site
python -m scripts.cli report-site --site manaus      # Consolidated Markdown/HTML report
python -m scripts.cli build-index                    # Global index (outputs/index.html)
```

To compute only one method plus the Penman-Monteith reference:

```bash
python -m scripts.cli run-method --site manaus --method hs
```

**6. Check your results**
```bash
ls outputs/tables/
# Should show: piracicaba_daily_metrics.csv, piracicaba_monthly_metrics.csv
#              manaus_daily_metrics.csv, manaus_monthly_metrics.csv,
#              summary_rankings.csv, and uncertainty/sensitivity tables

ls outputs/figures/piracicaba/
# Should show: multiple .png files (Taylor diagrams, scatter plots, time series,
# monthly totals, and bias-by-ETo-bin figures)

ls outputs/reports/
# Should show: data-quality reports, summary reports, and uncertainty narratives

open outputs/index.html
```

### Output naming

The current CLI uses snake-case suffixes for generated files:

- Daily cleaned data: `data/cleaned/{site}_daily.csv`
- 7-day rolling results: `outputs/results/{site}_rolling_7d.csv`
- Monthly totals: `outputs/results/{site}_monthly_totals.csv`
- Computed daily ET0 methods: `outputs/results/{site}_daily_eto.csv`
- Daily metrics: `outputs/tables/{site}_daily_metrics.csv`
- Monthly metrics: `outputs/tables/{site}_monthly_metrics.csv`
- Daily scatter figures: `outputs/figures/{site}/{site}_daily_scatter_{method}_vs_pm.png`
- Daily time-series figures: `outputs/figures/{site}/{site}_daily_series_{method}_vs_pm.png`
- Monthly totals figure: `outputs/figures/{site}/{site}_monthly_totals.png`
- Taylor figures: `outputs/figures/{site}/{site}_daily_taylor.png` and `{site}_monthly_taylor.png`
- Bias-by-ETo-bin figure: `outputs/figures/{site}/{site}_bias_by_eto_bin.png`
- Bootstrap intervals: `outputs/tables/{site}_bootstrap_metric_intervals.csv`
- Seasonal errors: `outputs/tables/{site}_seasonal_error_metrics.csv`
- Bias-by-ETo-bin table: `outputs/tables/{site}_bias_by_eto_bin.csv`
- Data-quality reports: `outputs/reports/{site}_data_quality.csv`
- Method rankings: `outputs/tables/summary_rankings.csv` and `outputs/reports/summary_rankings.md`
- Summary reports: `outputs/reports/summary.csv` and `outputs/reports/summary.md`
- Uncertainty/sensitivity report: `outputs/reports/{site}_uncertainty_sensitivity.md`
- Optional PCA outputs: `outputs/tables/{site}_pca_loadings.csv`, `outputs/tables/{site}_pca_explained_variance.csv`, and `outputs/figures/{site}/{site}_pca_biplot.png`

Older `rolling7d` files are legacy names. Use `rolling_7d` for current pipeline
outputs.

### Individual steps

If you only need specific outputs:

```bash
python -m scripts.cli clean      # Clean raw data → data/cleaned/
python -m scripts.cli compute-eto --year 2024  # Compute ET0 from cleaned weather variables → outputs/results/
python -m scripts.cli calibrate --site manaus --method hargreaves_samani  # Optional local calibration
python -m scripts.cli aggregate  # Create aggregations → outputs/results/
python -m scripts.cli metrics    # Compute RMSE, r, R², Willmott d, c, KGE, pbias → outputs/tables/ (prefers computed ET0 if available)
python -m scripts.cli limited-data  # FAO-56 wind, humidity, and radiation substitutes vs full-data Penman-Monteith
python -m scripts.cli plots      # Generate all figures → outputs/figures/
python -m scripts.cli pca        # Optional PCA on meteorological drivers
python -m scripts.cli analyze-uncertainty  # Day-exchangeable bootstrap, seasonal, and bias-bin diagnostics
python -m scripts.cli analyze-uncertainty --bootstrap moving-block --block-length 7  # Optional moving-block intervals
python -m scripts.cli sensitivity --site manaus --method penman_monteith  # Optional ±50% sweep; Penman-Monteith also writes relative coefficients
python -m scripts.cli validate-data  # Audit dates, missing values, interpolation traces
python -m scripts.cli summarize      # Rank methods with the default composite rule
python -m scripts.cli summarize --ranking rmse       # Rank by lowest RMSE
python -m scripts.cli summarize --ranking kge        # Rank by highest Kling–Gupta efficiency
python -m scripts.cli summarize --ranking composite  # Rank by the documented multi-metric rule
python -m scripts.cli quickstart --year 2024       # Full pipeline + reports + index + supplement
python -m scripts.cli inspect --site manaus        # Pre-flight method feasibility report
python -m scripts.cli run-site --site manaus       # Full single-site pipeline wrapper
python -m scripts.cli run-method --site manaus --method hs  # Compute one method + PM reference
python -m scripts.cli report-site --site manaus    # Consolidated Markdown/HTML site report
python -m scripts.cli build-index                  # Navigation index (outputs/index.html)
python -m scripts.cli clean-outputs --dry-run      # List regenerable output files
python -m scripts.cli export-supplement             # Collect supplemental outputs
```

`summarize` accepts `--ranking rmse`, `--ranking mae`, `--ranking c`,
`--ranking willmott_d`, `--ranking kge`, or `--ranking composite`. The default is
`composite`, which ranks methods within each site and temporal scale by:
highest confidence coefficient `c`, then lowest `rmse`, lowest `mae`,
highest `willmott_d`, and lowest absolute `mbe`. `--ranking kge` orders by
highest Kling–Gupta efficiency. The selected rule is written
to `selection_rule`, and the chosen order is written to `rank` in both
`outputs/reports/summary.csv` and `outputs/tables/summary_rankings.csv`.
Every rank measures agreement with calculated Penman–Monteith.

`metrics` remains backward compatible: if `outputs/results/{site}_daily_eto.csv`
does not exist, it falls back to `data/cleaned/{site}_daily.csv` and uses the
precomputed `et_*` columns from the cleaned data.

`calibrate` writes separate local-calibration artifacts instead of replacing
original methods. Current calibrable methods are `hargreaves_samani`, `turc`,
and `radiation_temperature`. It uses cleaned meteorological drivers, and when
the default cleaned input is used it also uses `outputs/results/{site}_daily_eto.csv`
for the pipeline-computed `et_penman_monteith` reference when that file exists,
matching `metrics`. For custom cleaned inputs, pass the matching computed-result
directory with `--results-input`; when supplied, the matching
`{site}_daily_eto.csv` file is required. For explicit validation periods:

```bash
python -m scripts.cli calibrate --site manaus --method hargreaves_samani \
  --results-input outputs/results \
  --train-start 2024-01-01 --train-end 2024-06-30 \
  --test-start 2024-07-01 --test-end 2024-12-31

python -m scripts.cli calibrate --all-sites --method hargreaves_samani --free-exponent
```

The outputs are `outputs/tables/{site}_{method}_calibration_coefficients.csv`
and `outputs/tables/{site}_{method}_calibration_metrics.csv`, including
train/test periods, the `minimize_train_rmse` objective, fitted coefficients,
and before/after metrics. For Hargreaves-Samani, `--free-exponent` also
estimates the temperature-range exponent on the training period. The published
exponent 0.5 is used when the flag is omitted. The search does not insert a
regional exponent or regional coefficients from another climate. The original
series keeps coefficient 0.0023 and exponent 0.5, and train/test metrics are
still reported separately.

When the run selects two or more full-data sites, `calibrate` also writes
`outputs/tables/{method}_calibration_transfer.csv`: parameters fit on one
site's training window, scored at each other selected site, with the original and
calibrated equations side by side on every finite day. `--all-sites` selects
Manaus and Piracicaba. Petrolina remains a temperature-humidity-wind case
(`full_penman_monteith: false`).

A lower test RMSE against calculated Penman-Monteith is not a lysimeter
validation. The target remains the calculated `et_penman_monteith` series.

---

### Troubleshooting

**Problem: `ModuleNotFoundError: No module named 'scripts'`**

**Solution:** Make sure you're running from the repository root directory and using `-m` flag:
```bash
cd /path/to/eto-methods-comparison
python -m scripts.cli all --year 2024
```

---

**Problem: `FileNotFoundError: data/raw/Evapo.xlsx not found`**

**Solution:**
- Verify the file exists: `ls data/raw/Evapo.xlsx`
- If missing, the data file may not have been committed to git. Contact the repository maintainer or see "Using Your Own Data" section below.

---

**Problem: `ImportError: openpyxl` or similar import errors**

**Solution:** Reinstall dependencies:
```bash
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

---

**Problem: Virtual environment won't activate on Windows PowerShell**

**Solution:** Enable script execution:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.venv\Scripts\Activate.ps1
```

---

**Problem: Plots look wrong or metrics are NaN**

**Solution:**
- Check for missing data: `python -c "import pandas as pd; df = pd.read_csv('data/cleaned/piracicaba_daily.csv'); print(df.isnull().sum())"`
- Ensure you're using `--year 2024` (the year with complete data)
- If using your own data, verify all required meteorological variables are present

---

**Problem: `Permission denied` when creating directories**

**Solution:** Check write permissions:
```bash
chmod -R u+w outputs/ data/cleaned/
```

---

**Still having issues?**
- Check Python version: `python3 --version` (must be ≥3.10)
- Try running in a fresh virtual environment
- Open an issue on GitHub with the full error message

---

## Using your own data

Add a site through `configs/sites.yml` and supply compatible daily data.

### Required meteorological variables

The implemented methods use the daily inputs below. Only Thornthwaite, Thornthwaite-Camargo, and corrected Hargreaves-Samani require precomputed spreadsheet columns, and only their own: `et_thornthwaite`, `et_thornthwaite_camargo`, and `et_hargreaves_samani_corr`. The other alternatives are calculated from the meteorological inputs.

**Minimum requirements (for basic methods):**
- Date
- Temperature (mean, min, max)
- Latitude of the site

**For complete analysis (including Penman-Monteith):**
- Net radiation (Rn) for the reference, plus global radiation for methods that require it
- Wind speed and its measurement height in site metadata (`wind_height_m`); the pipeline converts it to 2 m
- Relative humidity
- The reference calculation assumes daily soil heat flux G = 0

### Data sources

**Option 1: INMET (Brazilian stations)**
- Portal: [https://portal.inmet.gov.br/](https://bdmep.inmet.gov.br/)
- Follow the instructions provided
- Download automatic station data (CSV format)
- Best for Brazilian locations with high-quality automated measurements
- For Brazil it's the fastest option, but our station data sometimes has gaps due to the conditions of the station, so you'll need to fill that with (interpolation and knn are the easiest ways and works fine).
- Btw, INMET stands for Metereological National Institute (Instituto Nacional de Meterologia in Brazilian Portuguese)

**Option 2: ERA5 Reanalysis (global coverage)**
- Portal: https://cds.climate.copernicus.eu/
- Product: ERA5 hourly/daily data on single levels
- Variables needed: 2m temperature, surface solar radiation, 10m wind, dewpoint
- **Automated download tool:** Use this repository to download and process ERA5 data automatically:
  ```bash
  git clone https://github.com/brunomartinsmv/era5-daily-statistics-data-download.git
  ```
  Follow the instructions there to get daily statistics for any location globally.
- Best for locations without ground stations or historical gap-filling (but maybe takes a lot to download, due to your order being queued). 

**Option 3: Your local station (equivalent to INMET)**
- Most countries has some station to collect data, you can use that as well.

### Adding a New Site to the Pipeline

New sites use one CSV file. `data/raw/Evapo.xlsx` stays the reproduction workbook for Manaus, Piracicaba, and Petrolina.

**1. Prepare a CSV**
- One file per site, with a header row, under `data/raw/` (for example `data/raw/cuiaba.csv`)
- Use canonical column names, or the Evapo.xlsx headers (`DIA`, `TMED (oC)`, `TMAX (oC)`, `TMIN (oC)`, `UR MED (%)`, `Vento (m/s)`, `Rad.Glob. (MJ/m2.d)`, `Rad Liq (MJ/m2.d)`, `Q_0`)
- A Penman-Monteith site needs date, temperature, net radiation, wind, and humidity
- Other headers need a `column_map` in the site reader

**2. Edit configuration** (`configs/sites.yml`)

Add your site to the `sites` mapping:
```yaml
sites:
  cuiaba:
    lat: -15.6
    lon: -56.1
    alt_m: 165.0
    biome: Cerrado
    climate_class: Aw
    region: Centro-Oeste
    country: Brazil
    state: MT
    reader:
      format: csv
      path: data/raw/cuiaba.csv
```

`biome`, `climate_class`, `region`, `country`, and `state` are optional interpretive metadata. They are useful for summaries and optional grouping, but the project does not require them and does not become a fixed regional or multicity study when they are present.

Method column mappings and short labels live in `configs/methods.yml`.

**3. Run the pipeline**
```bash
python -m scripts.cli all --year 2024 --site cuiaba
```

`reader.path` is the weather file for that site. The default `--input data/raw/Evapo.xlsx` still feeds Manaus, Piracicaba, and Petrolina. To pass the CSV as `--input` instead of `reader.path`, set `reader.format: csv` and omit `path`:

```bash
python -m scripts.cli all --year 2024 --site cuiaba --input data/raw/cuiaba.csv
```

The existing workbook sites:

```bash
python -m scripts.cli all --year 2024 --site manaus
python -m scripts.cli all --year 2024 --site piracicaba
```

The pipeline will automatically:
- Process your new site
- Generate metrics comparing all methods
- Create figures in `outputs/figures/cuiaba/`
- Compute performance tables in `outputs/tables/cuiaba_*.csv`
- Write uncertainty/sensitivity diagnostics for the site

### Data Format Example

`data/raw/cuiaba.csv`:

```csv
date,tmed_c,tmin_c,tmax_c,rh_mean_pct,wind_mean_ms,rad_global_mj_m2_d,rad_net_mj_m2_d
2024-01-01,25.3,19.2,32.1,68.2,1.8,22.5,12.0
2024-01-02,26.1,20.0,33.5,65.5,2.1,23.1,12.4
```

**Note:** Those canonical names are read directly. A header that is not canonical and not one of the Evapo.xlsx names needs `column_map`. `reader.format: inmet_limited` still reads the Petrolina sheet in `Evapo.xlsx` (temperature, humidity, and wind, and it may lack radiation). Set `full_penman_monteith: false` for that case so the site stays out of the Penman-Monteith comparison.

### Flexible input readers

`reader.format: csv` is the intake for a new site. `reader.format: generic` still accepts a CSV or an Excel file when you need `column_map`:

```yaml
sites:
  my_station:
    lat: -15.6
    lon: -56.1
    alt_m: 165.0
    reader:
      format: csv
      path: data/raw/my_station.csv
      column_map:
        "Temp Média": tmed_c
        "Data": date
```

The default `evapo_legacy` format keeps compatibility with `Evapo.xlsx` (sheet name + 4 header rows). A `.csv` path on that format is rejected; set `reader.format: csv`.
---

## Repository Structure

```
.
├── data/
│   ├── raw/            # Original meteorological data (Evapo.xlsx)
│   └── cleaned/        # Processed daily time series
├── outputs/
│   ├── results/        # Intermediate aggregations (rolling_7d, monthly totals)
│   ├── figures/        # All generated plots (Taylor diagrams, scatter plots, time series)
│   ├── reports/        # Data quality reports
│   └── tables/         # **Metrics tables (RMSE, r, R², Willmott d, c) ← Start here**
├── scripts/            # Analysis pipeline (CLI, cleaning, metrics, plotting)
├── docs/               # Detailed methodology, equations, and interpretation guides
└── requirements.txt    # Python dependencies
```

Files under `outputs/**/legacy/` are historical notebook-era outputs, not the
official preprint result set. See [`docs/legacy.md`](docs/legacy.md).

For a documentation map, start with [`docs/README.md`](docs/README.md). For version history, see [`CHANGELOG.md`](CHANGELOG.md). For exact reproduction commands, see [`docs/reproducibility.md`](docs/reproducibility.md). For contribution expectations, see [`CONTRIBUTING.md`](CONTRIBUTING.md). Participants are also covered by the project [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).

---

## How to Cite

If you use this repository or its outputs in academic work, please cite:

> Vieira, B. M. M. (2026). *Reference Evapotranspiration (ETo) Methods Comparison* (Version 2.3.0) [Software]. Universidade Federal do Mato Grosso. https://doi.org/10.5281/zenodo.18615049

**DOI:** https://doi.org/10.5281/zenodo.18615049 (concept DOI, always resolves to the latest Zenodo release)

The repository also includes [`CITATION.cff`](CITATION.cff), which GitHub can use to generate citation formats automatically. Add the arXiv DOI to `CITATION.cff` and this section after the preprint is available.

**BibTeX:**
```bibtex
@misc{vieira2026eto,
  author = {Vieira, Bruno Martins M.},
  title = {Reference Evapotranspiration (ETo) Methods Comparison},
  year = {2026},
  version = {2.3.0},
  howpublished = {Software and analysis outputs},
  institution = {Universidade Federal do Mato Grosso},
  doi = {10.5281/zenodo.18615049},
  url = {https://github.com/brunomartinsmv/eto-methods-comparison}
}
```

---

## Methods Overview

The repository configuration targets **20 alternative ET0 estimation methods** plus **Penman-Monteith FAO-56** as the reference. The `compute-eto` command calculates the **17 methods with `status: computed`** from standardized meteorological variables and writes daily calculated series to `outputs/results/{site}_daily_eto.csv`. FAO-56 PMT (`et_fao56_pmt`) and Valiantzas (`et_valiantzas`) are computed with `default_ranking: false`, so they stay out of the default metrics and rankings.

**Reference standard:**
- **Penman-Monteith (FAO-56)**, Energy balance + aerodynamic approach, requires full met data

**Computed 15-method comparison scope:** Camargo, Hargreaves-Samani, Makkink, McCloud, Priestley-Taylor, Turc, Global Radiation, Ivanov, Jensen-Heise, Garcia-Lopez, Net Radiation, Radiation-Temperature, Lungeon, Stephens-Stewart, and Hicks-Hess.

The configuration also keeps the precomputed spreadsheet columns Thornthwaite, Thornthwaite-Camargo, and locally corrected Hargreaves-Samani (`status: precomputed_only`).

**For detailed equations, assumptions, limitations, and climate suitability of each method, see [`docs/methodology.md`](docs/methodology.md).**

---

## For Students & Learners

**New to ETo estimation?** Start here:

1. **Read the methodology first:** [`docs/methodology.md`](docs/methodology.md) explains each method's physics (will be more explained in the future), equations, and when to use them.

2. **Inspect the generated results:** `python -m scripts.results_overview` prints the metric tables, data-quality flags, and figure paths written by the CLI. Taylor diagrams are `outputs/figures/{site}/{site}_daily_taylor.png`.

3. **Run the pipeline:** Follow the Quick Start above to generate results for Piracicaba and Manaus.

4. **Interpret the results:**
   - Start with `outputs/tables/*_daily_metrics.csv`, these show which methods perform best
   - Check Taylor diagrams in `outputs/figures/{site}/{site}_daily_taylor.png` for visual summary
   - Compare daily vs monthly performance to understand temporal aggregation effects

5. **Experiment:** Try adding a new city using your own data or ERA5 downloads.

---

## References

- Allen, R. G., Pereira, L. S., Raes, D., & Smith, M. (1998). *Crop Evapotranspiration, Guidelines for computing crop water requirements* (FAO Irrigation and Drainage Paper No. 56). FAO.
- Thornthwaite, C. W. (1948). An approach toward a rational classification of climate. *Geographical Review*.
- Hargreaves, G. H., & Samani, Z. A. (1985). Reference crop evapotranspiration from temperature. *Applied Engineering in Agriculture*.
- Priestley, C. H. B., & Taylor, R. J. (1972). On the assessment of surface heat flux and evaporation using large-scale parameters. *Monthly Weather Review*.

For complete references and method-specific citations, see [`docs/methodology.md`](docs/methodology.md).

---

## License

This project is distributed under the MIT License. See [`LICENSE`](LICENSE).

## Contact

For questions, suggestions, or collaboration:
- **Author:** Bruno Martins M. Vieira
- **Institution:** Universidade Federal do Mato Grosso
- **GitHub Issues:** [Report issues or ask questions](https://github.com/brunomartinsmv/eto-methods-comparison/issues)

## Contributing

Contributions that improve reproducibility, documentation, tests, method auditability, or support for additional well-documented sites are welcome. Please read [`CONTRIBUTING.md`](CONTRIBUTING.md) before opening a pull request.
