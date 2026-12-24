# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [2.3.0] - 2026-12-24

### Added

- New sites are read from CSV (`reader.format: csv`). `data/raw/Evapo.xlsx` remains the reproduction workbook for Manaus, Piracicaba, and Petrolina.
- Added monthly and annual relative sensitivity coefficients for Penman-Monteith (`outputs/tables/{site}_sensitivity_penman_monteith_relative.csv`). The coefficient is a ±1% central difference for temperature, vapor-pressure deficit, 2 m wind, and net radiation. The ±50% one-at-a-time sweep is unchanged, and each site keeps its own table.
- Added an optional Hargreaves-Samani temperature-range exponent to `calibrate` (`--free-exponent`), with the same train/test metrics as the scalar fit. The published exponent 0.5 stays fixed when the flag is omitted.
- Added a cross-site transfer table, `outputs/tables/{method}_calibration_transfer.csv`, when two or more configured sites are calibrated. Parameters are fit on one site's training window and scored at the other, with the original and calibrated equations side by side.
- Added a FAO-56/ASCE radiation-consistency screen. The quality report counts days outside the clear-sky envelope, and `{site}_daily_metrics_radiation_screen.csv` repeats the daily metrics on days inside it. Full-year metric tables stay in place, and `rad_net_mj_m2_d` is not recomputed.
- Added the FAO-56 temperature Penman-Monteith method (`et_fao56_pmt`) and the Valiantzas temperature-radiation equation (`et_valiantzas`), both `status: computed` and excluded from the default ranking.
- Added an `inmet_limited` reader for the Petrolina sheet as a temperature-humidity-wind case. The quality report labels the INMET station-status flag (Pane on the versioned sheet). Petrolina stays out of the Penman-Monteith comparison; a fair semiarid comparison still needs a radiation-bearing series.
- Added `limited-data`, which scores FAO-56 Penman-Monteith after wind, humidity, radiation, or all three are replaced by the FAO-56 substitutes, together with Hargreaves-Samani and Turc, against the full-data pipeline reference. Writes `outputs/tables/{site}_limited_data_metrics.csv`.
- Added Kling–Gupta efficiency (`kge`) and percent bias (`pbias`) to daily and monthly metric tables, with `summarize --ranking kge`. The Camargo–Sentelhas `c` classification is unchanged. Rankings state that they measure agreement with calculated Penman–Monteith.
- Added an optional moving-block bootstrap for RMSE, MAE, and MBE intervals (`analyze-uncertainty --bootstrap moving-block`). The default remains day-exchangeable resampling. Interval tables record `resampling` and `block_length`.

### Changed

- Migrated `pyproject.toml` license metadata to PEP 639 (`setuptools>=77.0.3`, `license = "MIT"`, `license-files = ["LICENSE"]`) and removed the deprecated license Trove classifier.
- Documented that a lower test RMSE against calculated Penman-Monteith is not a lysimeter validation.

### Removed

- Removed the Jupyter notebooks. Result inspection is `python -m scripts.results_overview`. Cleaning, ET₀ calculation, metrics, Taylor diagrams, and calibration stay in the CLI.

## [2.2.0] - 2026-10-08

### Added

- Added `python -m scripts.results_overview` to show generated metrics, data-quality flags, monthly totals, and daily Taylor plots without rerunning results.

### Changed

- Added calculated ET₀ audit results to data-quality reports and regenerated comparison outputs with the corrected daily methods.
- Monthly aggregation now preserves missing totals and reports valid-day counts and calendar coverage.

### Fixed

- Corrected the daily Ivanov coefficient to `0.00006` and documented its daily scale.
- Corrected the daily McCloud equation to use a base of `1.07` and a temperature exponent of `1.8`.
- Fixed Taylor plots for incomplete reference series.
- Pointed the README DOI badge at the current Zenodo version DOI (`10.5281/zenodo.21341983`) via shields.io.

## [2.1.0] - 2026-07-13

### Added

- Added styled HTML pages for method feasibility and summary rankings, matching the results index design.
- Added per-site figure gallery pages under `outputs/figures/<site>/index.html`.
- Added early validation in `quickstart` that fails clearly when `data/raw/Evapo.xlsx` is missing.

### Changed

- Redesigned `outputs/index.html` and site report HTML with a shared Anthropic-inspired layout.
- Fixed results-index links so daily metrics and figures resolve correctly under `outputs/`.
- Made `quickstart` the single recommended entry point for full reproduction (CI and docs).
- Deprecated `reproduce-paper` as an alias of `quickstart` to reduce onboarding friction.
- Rankings and metrics sections now list monthly scale before daily.
- Improved Markdown site reports, feasibility reports, and rankings for clearer navigation and formatting.
- Removed the Zenodo concept DOI from citation metadata; cite `10.5281/zenodo.21327869` only.
- Generalized `scripts/publish_zenodo_release.py` to load metadata from `.zenodo.json`, derive publication date and changelog anchors from `CHANGELOG.md`, support `--dry-run` and HTTP timeouts, and fail clearly on download errors.
- Zenodo publish workflow now checks out the release tag and fails early when `ZENODO_ACCESS_TOKEN` is missing.

### Fixed

- Corrected the Zenodo version DOI to `10.5281/zenodo.21327869` (was pointing at an older fisicambiental record).
- Updated the Zenodo publish workflow and script defaults to use deposition ID `21327869`.

## [2.0.0] - 2026-07-12

### Added

- Added Pearson correlation (`r`), confidence coefficient (`c = r * d`), and literature performance classes to generated metrics tables.
- Added ranking columns for Pearson `r` and confidence `c` in summary rankings.
- Added configuration metadata for 15 ET0 estimation methods plus Penman-Monteith FAO-56 as the reference.
- Added optional configured-site metadata for biome, climate class, region, country, and state.
- Added `CONTRIBUTING.md` with reproducibility, scientific-change, and pull request expectations.
- Added `CODE_OF_CONDUCT.md` for respectful academic and open-source participation.
- Added README badges for DOI, CI, license, citation metadata, Python version, results, and contact.
- Added reviewer-oriented navigation to `docs/README.md`.
- Added optional PCA analysis for meteorological drivers, including site-level loading tables, explained-variance tables, and PCA biplot figures.
- Added optional one-at-a-time sensitivity analysis for ET0 calculations, with perturbation-based response tables and figures for supported methods.
- Added paired bootstrap confidence intervals for RMSE, MAE, and MBE.
- Added monthly, rainfall-season, and ET0-bin error summaries and figures.
- Added local calibration workflow for selected ET0 methods, including a calibrate CLI command, temporal train/test split support, calibrated output columns, coefficient exports, and calibration metrics exports.
- Added example Manaus calibration outputs for the Hargreaves-Samani method.
- Added `inspect` CLI command with method feasibility and input summary reports.
- Added `run-site`, `run-method`, `quickstart`, `report-site`, `build-index`, and `clean-outputs` CLI commands.
- Added flexible site readers via optional `reader` configuration in `configs/sites.yml`.
- Added consolidated Markdown/HTML site reports and a global results index.
- Added `docs/future_scope.md` documenting deferred analyses and known limitations.
- Added `docs/equations/` with full LaTeX derivations per method and derived meteorological variables.
- Added `scripts/derived_meteo.py` for saturation vapor pressure, psychrometric constant, extraterrestrial radiation, and wind height conversion.
- Added `configs/pipeline.yml` for configurable pipeline defaults (uncertainty, calibration, sensitivity, cleaning).
- Added cleaning gap limits and long-gap warnings (`clean --max-gap`).
- Added safety-net tests, golden table hashes, and reinforced CI reproduction workflow.
- Added scientific regression tests for ET0 methods (`tests/test_scientific_regression.py`).
- Added composite ranking for ET0 summaries (`summarize --ranking composite`).
- Added `AGENTS.md` with Cursor Cloud development instructions.
- Improved `export-supplement` to include reports, figures, checksums, and index files.

### Changed

- Updated metrics documentation and generated summaries to report RMSE, MAE, MBE, Pearson `r`, R², Willmott `d`, confidence `c`, and performance classification.
- Clarified that the repository is organized as an open, citable research compendium.
- Clarified that Manaus and Piracicaba are demonstration sites and that additional sites are configurable.
- Updated README installation guidance to match the Python 3.10+ requirement in `pyproject.toml`.
- Expanded `docs/reproducibility.md` with scope, result-checking guidance, CI behavior, and citation instructions.
- Documented methodological assumptions for Penman-Monteith, radiation, wind, humidity, interpolation, calibration, and climate-related limitations.
- Improved calibration consistency by aligning calibration references with the pipeline-computed Penman-Monteith reference when matching computed ET0 results are available.
- Improved calibration input handling for custom cleaned-data directories and explicit computed-results inputs.
- Marked spreadsheet-dependent method outputs as `precomputed_only` in `configs/methods.yml`.
- Unified ET₀ source across the pipeline; metrics prefer computed ET0 from `outputs/results/{site}_daily_eto.csv`.
- Refactored packaging, CLI conventions, and lazy config loading.

### Fixed

- Fixed `analyze-uncertainty` so unset CLI flags fall back to `configs/pipeline.yml` (matching `clean --max-gap`, `calibrate --train-fraction`, and `sensitivity --perturbations`).
- Corrected stale provenance docs that claimed `--compute-eto` did not calculate ET0.
- Fixed calibration reporting so original and calibrated variants are evaluated against the same method form before comparing performance.
- Fixed explicit `--results-input` handling to fail when the selected site's computed ET0 file is missing instead of silently falling back to cleaned inputs.
- Fixed calibration validation to require finite train/test reference-method pairs before writing metrics.
- Fixed computed-reference merging so non-finite Penman-Monteith values are handled by finite-pair validation rather than being treated as missing date coverage.

## [1.0.2] - 2026-02-11

### Changed

- Pointed the DOI badge to the archived Zenodo version DOI.

## [1.0.1] - 2026-02-11

### Added

- Added the Zenodo concept DOI to the citation block.

## [1.0.0] - 2026-02-11

### Added

- Added a modular Python pipeline with CLI commands under `scripts/`.
- Added daily and monthly Taylor diagram generation.
- Added bilingual methodology documentation and a teaching checklist.

### Changed

- Reorganized the repository structure for academic clarity and reproducibility.
- Standardized output naming conventions.
- Moved historical notebook-era outputs under legacy directories.

[Unreleased]: https://github.com/brunomartinsmv/eto-methods-comparison/compare/v2.3.0...HEAD
[2.3.0]: https://github.com/brunomartinsmv/eto-methods-comparison/compare/v2.2.0...v2.3.0
[2.2.0]: https://github.com/brunomartinsmv/eto-methods-comparison/compare/v2.1.0...v2.2.0
[2.1.0]: https://github.com/brunomartinsmv/eto-methods-comparison/compare/v2.0.0...v2.1.0
[2.0.0]: https://github.com/brunomartinsmv/eto-methods-comparison/compare/v1.0.2...v2.0.0
[1.0.2]: https://github.com/brunomartinsmv/eto-methods-comparison/compare/v1.0.1...v1.0.2
[1.0.1]: https://github.com/brunomartinsmv/eto-methods-comparison/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/brunomartinsmv/eto-methods-comparison/releases/tag/v1.0.0
