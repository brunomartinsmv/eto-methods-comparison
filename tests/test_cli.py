import argparse

import numpy as np
import pandas as pd
import pytest

from scripts import calibration, cli
from scripts.cli import RUN_SITE_STEPS, build_parser, cmd_aggregate, cmd_calibrate
from scripts.config import DEFAULT_YEAR
from scripts.pca_analysis import prepare_pca_data, slugify_label


def test_all_command_keeps_2024_default_year_and_default_input() -> None:
    args = build_parser().parse_args(["all"])

    assert args.year == DEFAULT_YEAR
    assert args.input.endswith("data/raw/Evapo.xlsx")
    assert args.output.endswith("data/cleaned")
    assert args.eto_source == "precomputed"
    assert args.site is None
    assert args.all_sites is True


def test_all_command_accepts_single_site_selection() -> None:
    args = build_parser().parse_args(["all", "--site", "manaus"])

    assert args.site == "manaus"
    assert args.all_sites is False


def test_validate_data_command_defaults_to_raw_input_and_reports_output() -> None:
    args = build_parser().parse_args(["validate-data"])

    assert args.year == DEFAULT_YEAR
    assert args.input.endswith("data/raw/Evapo.xlsx")
    assert args.output.endswith("outputs/reports")
    assert args.eto_source == "precomputed"


def test_run_site_computes_eto_before_validating_calculated_series() -> None:
    assert RUN_SITE_STEPS.index("compute-eto") < RUN_SITE_STEPS.index("validate-data")


def test_run_site_validate_data_passes_year_once(monkeypatch, tmp_path) -> None:
    captured = []
    monkeypatch.setattr(cli, "cmd_validate_data", captured.append)
    args = argparse.Namespace(
        input="custom.xlsx",
        output=str(tmp_path),
        year=2024,
        site="manaus",
        all_sites=False,
        steps="validate-data",
        eto_source="precomputed",
    )

    cli.cmd_run_site(args)

    assert len(captured) == 1
    assert captured[0].year == 2024
    assert captured[0].use_calculated_results is False


def test_clean_command_accepts_compute_eto_flag() -> None:
    args = build_parser().parse_args(["clean", "--compute-eto", "--site", "manaus"])

    assert args.eto_source == "compute"
    assert args.site == "manaus"
    assert args.all_sites is False


def test_clean_compute_eto_flag_runs_compute_after_cleaning(tmp_path, monkeypatch) -> None:
    from scripts.cli import _maybe_compute_eto_after_clean

    cleaned_dir = tmp_path / "cleaned"
    results_dir = tmp_path / "results"
    cleaned_dir.mkdir()
    results_dir.mkdir()
    monkeypatch.setattr(cli, "OUTPUTS_RESULTS", results_dir)

    pd.DataFrame(
        {
            "date": pd.date_range("2024-01-01", periods=2, freq="D"),
            "tmin_c": [20.0, 21.0],
            "tmax_c": [30.0, 31.0],
            "tmed_c": [25.0, 26.0],
            "rh_mean_pct": [80.0, 81.0],
            "wind_mean_ms": [2.0, 2.1],
            "rad_global_mj_m2_d": [18.0, 19.0],
            "rad_net_mj_m2_d": [10.0, 11.0],
            "ra_extraterrestre_mj_m2_d": [34.0, 34.5],
        }
    ).to_csv(cleaned_dir / "manaus_daily.csv", index=False)

    args = argparse.Namespace(
        eto_source="compute",
        output=str(cleaned_dir),
        year=2024,
        site="manaus",
        all_sites=False,
        include_precomputed=False,
    )
    _maybe_compute_eto_after_clean(args)

    assert (results_dir / "manaus_daily_eto.csv").exists()


def test_scientific_cli_commands_are_available() -> None:
    parser = build_parser()

    compute = parser.parse_args(["compute-eto", "--site", "manaus", "--include-precomputed"])
    assert compute.input.endswith("data/cleaned")
    assert compute.output.endswith("outputs/results")
    assert compute.site == "manaus"
    assert compute.all_sites is False
    assert compute.include_precomputed is True

    analyze = parser.parse_args(["analyze-uncertainty"])
    analyze_with_year = parser.parse_args(["analyze-uncertainty", "--year", "2024"])
    assert analyze.input.endswith("data/cleaned")
    assert analyze.tables_output.endswith("outputs/tables")
    assert analyze.reports_output.endswith("outputs/reports")
    assert analyze.figures_output.endswith("outputs/figures")
    assert analyze.bootstrap_samples is None
    assert analyze.bootstrap is None
    assert analyze.block_length is None
    assert analyze.confidence is None
    assert analyze.random_state is None
    assert analyze.rainfall_column is None
    assert analyze.eto_bins is None
    assert analyze_with_year.year == 2024

    analyze_override = parser.parse_args(
        ["analyze-uncertainty", "--bootstrap-samples", "42", "--eto-bins", "3"]
    )
    assert analyze_override.bootstrap_samples == 42
    assert analyze_override.eto_bins == 3

    moving_block = parser.parse_args(
        ["analyze-uncertainty", "--bootstrap", "moving-block", "--block-length", "5"]
    )
    assert moving_block.bootstrap == "moving-block"
    assert moving_block.block_length == 5

    summarize = parser.parse_args(["summarize"])
    assert summarize.input.endswith("outputs/tables")
    assert summarize.output.endswith("outputs/reports")
    assert summarize.ranking == "composite"

    summarize_by_rmse = parser.parse_args(["summarize", "--ranking", "rmse"])
    assert summarize_by_rmse.ranking == "rmse"
    summarize_by_kge = parser.parse_args(["summarize", "--ranking", "kge"])
    assert summarize_by_kge.ranking == "kge"

    reproduce = parser.parse_args(["reproduce-paper"])
    assert reproduce.year == DEFAULT_YEAR
    assert reproduce.all_sites is True

    supplement = parser.parse_args(["export-supplement"])
    assert supplement.output.endswith("outputs/supplement")

    inspect = parser.parse_args(["inspect", "--site", "manaus"])
    assert inspect.input.endswith("data/raw/Evapo.xlsx")
    assert inspect.use_cleaned is True

    run_site = parser.parse_args(["run-site", "--site", "manaus", "--compute-eto"])
    assert run_site.site == "manaus"
    assert run_site.eto_source == "compute"

    run_method = parser.parse_args(["run-method", "--site", "manaus", "--method", "hs"])
    assert run_method.method == "hs"

    quickstart = parser.parse_args(["quickstart"])
    assert quickstart.command == "quickstart"

    report_site = parser.parse_args(["report-site", "--site", "piracicaba"])
    assert report_site.site == "piracicaba"

    build_index = parser.parse_args(["build-index"])
    assert build_index.output.endswith("outputs")

    clean_outputs = parser.parse_args(["clean-outputs", "--dry-run"])
    assert clean_outputs.dry_run is True

    pca = parser.parse_args(["pca"])
    assert pca.input.endswith("data/cleaned")
    assert pca.tables.endswith("outputs/tables")
    assert pca.figures.endswith("outputs/figures")

    sensitivity = parser.parse_args(["sensitivity", "--site", "manaus", "--method", "penman_monteith"])
    assert sensitivity.input.endswith("data/cleaned")
    assert sensitivity.tables_output.endswith("outputs/tables")
    assert sensitivity.figures_output.endswith("outputs/figures")
    assert sensitivity.site == "manaus"
    assert sensitivity.all_sites is False
    assert sensitivity.method == "penman_monteith"

    calibrate = parser.parse_args(
        [
            "calibrate",
            "--site",
            "manaus",
            "--method",
            "hargreaves_samani",
            "--train-start",
            "2024-01-01",
            "--train-end",
            "2024-06-30",
            "--test-start",
            "2024-07-01",
            "--test-end",
            "2024-12-31",
        ]
    )
    assert calibrate.input.endswith("data/cleaned")
    assert calibrate.output.endswith("outputs/tables")
    assert calibrate.site == "manaus"
    assert calibrate.all_sites is False
    assert calibrate.method == "hargreaves_samani"
    assert calibrate.results_input is None
    assert calibrate.train_start == "2024-01-01"
    assert calibrate.free_exponent is False


def test_pipeline_uncertainty_kwargs_honor_pipeline_yml_when_flags_unset(
    tmp_path, monkeypatch
) -> None:
    from scripts.cli import _pipeline_uncertainty_kwargs
    from scripts.config import load_pipeline_config

    config_path = tmp_path / "pipeline.yml"
    config_path.write_text(
        """
calibration:
  train_fraction: 0.7
sensitivity:
  perturbation_min_pct: -50
  perturbation_max_pct: 50
  perturbation_step_pct: 10
uncertainty:
  bootstrap_samples: 42
  confidence: 0.9
  eto_bins: 3
  rainfall_column: precip_mm
cleaning:
  max_gap_days: 7
""".strip()
    )
    monkeypatch.setattr(cli, "PIPELINE", load_pipeline_config(config_path))

    unset = argparse.Namespace(year=2024)
    resolved = _pipeline_uncertainty_kwargs(unset)
    assert resolved == {
        "bootstrap_samples": 42,
        "confidence": 0.9,
        "random_state": 2024,
        "rainfall_column": "precip_mm",
        "eto_bins": 3,
        "bootstrap": "iid",
        "block_length": 1,
    }

    overridden = argparse.Namespace(
        year=2024,
        bootstrap_samples=7,
        confidence=0.8,
        random_state=99,
        rainfall_column="rain_mm",
        eto_bins=5,
    )
    assert _pipeline_uncertainty_kwargs(overridden) == {
        "bootstrap_samples": 7,
        "confidence": 0.8,
        "random_state": 99,
        "rainfall_column": "rain_mm",
        "eto_bins": 5,
        "bootstrap": "iid",
        "block_length": 1,
    }

    # Standalone analyze-uncertainty argparse defaults are None → YAML fallback.
    parsed = build_parser().parse_args(["analyze-uncertainty", "--year", "2023"])
    from_parser = _pipeline_uncertainty_kwargs(parsed)
    assert from_parser["bootstrap_samples"] == 42
    assert from_parser["confidence"] == 0.9
    assert from_parser["random_state"] == 2023
    assert from_parser["rainfall_column"] == "precip_mm"
    assert from_parser["eto_bins"] == 3
    assert from_parser["bootstrap"] == "iid"
    assert from_parser["block_length"] == 1


def test_pipeline_uncertainty_kwargs_resolve_moving_block(tmp_path, monkeypatch) -> None:
    from scripts.cli import _pipeline_uncertainty_kwargs
    from scripts.config import load_pipeline_config

    config_path = tmp_path / "pipeline.yml"
    config_path.write_text(
        """
calibration:
  train_fraction: 0.7
sensitivity:
  perturbation_min_pct: -50
  perturbation_max_pct: 50
  perturbation_step_pct: 10
uncertainty:
  bootstrap_samples: 42
  confidence: 0.9
  bootstrap: moving_block
  block_length: 5
  eto_bins: 3
  rainfall_column: precip_mm
cleaning:
  max_gap_days: 7
""".strip()
    )
    monkeypatch.setattr(cli, "PIPELINE", load_pipeline_config(config_path))

    resolved = _pipeline_uncertainty_kwargs(argparse.Namespace(year=2024))
    assert resolved["bootstrap"] == "moving_block"
    assert resolved["block_length"] == 5

    overridden = _pipeline_uncertainty_kwargs(
        argparse.Namespace(year=2024, bootstrap="moving-block", block_length=9)
    )
    assert overridden["bootstrap"] == "moving_block"
    assert overridden["block_length"] == 9

    with pytest.raises(ValueError, match="block_length"):
        _pipeline_uncertainty_kwargs(argparse.Namespace(year=2024, bootstrap="iid", block_length=5))


@pytest.mark.parametrize("eto_source", ["precomputed", "compute"])
def test_cmd_all_skips_compute_in_precomputed_mode(monkeypatch, eto_source: str) -> None:
    from scripts.cli import cmd_all

    calls: list[tuple[str, object]] = []

    def fake_clean(args: argparse.Namespace) -> None:
        calls.append(("clean", args.eto_source))

    def fake_compute(args: argparse.Namespace, **kwargs: object) -> None:
        calls.append(("compute", None))

    def fake_downstream(args: argparse.Namespace, **kwargs: object) -> None:
        calls.append(("downstream", kwargs.get("cleaned_input")))

    monkeypatch.setattr(cli, "cmd_clean", fake_clean)
    monkeypatch.setattr(cli, "_run_compute_eto", fake_compute)
    monkeypatch.setattr(cli, "_run_downstream_analysis", fake_downstream)

    args = argparse.Namespace(
        input="data/raw/Evapo.xlsx",
        output="custom/cleaned",
        year=DEFAULT_YEAR,
        site=None,
        all_sites=True,
        eto_source=eto_source,
    )
    cmd_all(args)

    assert calls == [("clean", eto_source), ("downstream", "custom/cleaned")]


def test_quickstart_reruns_full_onboarding_pipeline(monkeypatch) -> None:
    from scripts.cli import cmd_quickstart

    calls: list[str] = []

    def fake_core(args: argparse.Namespace) -> None:
        calls.append("core")

    def fake_inspect(args: argparse.Namespace) -> None:
        calls.append(f"inspect:{args.site}")

    def fake_report(args: argparse.Namespace) -> None:
        calls.append(f"report:{args.site}")

    def fake_supplement(args: argparse.Namespace) -> None:
        calls.append("supplement")

    def fake_index(args: argparse.Namespace) -> None:
        calls.append("index")

    monkeypatch.setattr(cli, "cmd_reproduce_core", fake_core)
    monkeypatch.setattr(cli, "cmd_inspect", fake_inspect)
    monkeypatch.setattr(cli, "cmd_report_site", fake_report)
    monkeypatch.setattr(cli, "cmd_export_supplement", fake_supplement)
    monkeypatch.setattr(cli, "cmd_build_index", fake_index)
    monkeypatch.setattr(cli, "_require_input_workbook", lambda path: None)
    monkeypatch.setattr(cli, "_selected_sites", lambda *args, **kwargs: {"manaus": {}, "piracicaba": {}})

    args = argparse.Namespace(
        input="data/raw/Evapo.xlsx",
        output="data/cleaned",
        year=DEFAULT_YEAR,
        site=None,
        all_sites=True,
        eto_source="precomputed",
    )
    cmd_quickstart(args)

    assert calls == [
        "core",
        "inspect:manaus",
        "report:manaus",
        "inspect:piracicaba",
        "report:piracicaba",
        "supplement",
        "index",
    ]


def test_reproduce_paper_is_deprecated_alias_for_quickstart(monkeypatch) -> None:
    from scripts.cli import cmd_reproduce_paper

    called: list[str] = []

    def fake_quickstart(args: argparse.Namespace) -> None:
        called.append("quickstart")

    monkeypatch.setattr(cli, "cmd_quickstart", fake_quickstart)
    cmd_reproduce_paper(argparse.Namespace(input="data/raw/Evapo.xlsx"))
    assert called == ["quickstart"]


def test_require_input_workbook_raises_clear_error(tmp_path) -> None:
    from scripts.cli import _require_input_workbook

    missing = tmp_path / "missing.xlsx"
    try:
        _require_input_workbook(missing)
        raise AssertionError("expected FileNotFoundError")
    except FileNotFoundError as exc:
        assert "Raw data file not found" in str(exc)
        assert "quickstart" in str(exc)


def test_aggregate_command_writes_standardized_result_filenames(tmp_path) -> None:
    input_dir = tmp_path / "cleaned"
    output_dir = tmp_path / "results"
    input_dir.mkdir()

    pd.DataFrame(
        {
            "date": ["2024-01-01", "2024-01-02"],
            "et_penman_monteith": [1.0, 2.0],
            "et_priestley_taylor": [1.1, 2.1],
        }
    ).to_csv(input_dir / "manaus_daily.csv", index=False)

    args = argparse.Namespace(input=str(input_dir), output=str(output_dir), site="manaus", all_sites=False)
    cmd_aggregate(args)

    assert (output_dir / "manaus_rolling_7d.csv").exists()
    assert (output_dir / "manaus_monthly_totals.csv").exists()
    assert not (output_dir / "manaus_rolling7d.csv").exists()


def test_prepare_pca_data_keeps_available_candidate_columns_and_drops_incomplete_rows() -> None:
    df = pd.DataFrame(
        {
            "tmed_c": [25.0, 26.0, None],
            "tmax_c": [31.0, 32.0, 33.0],
            "tmin_c": [21.0, 22.0, 23.0],
            "rh_mean_pct": [80.0, 81.0, 82.0],
            "wind_mean_ms": [2.1, 2.2, 2.3],
            "rad_global_mj_m2_d": [18.0, 19.0, 20.0],
            "rad_net_mj_m2_d": [10.0, 11.0, 12.0],
        }
    )

    prepared, columns = prepare_pca_data(df)

    assert columns == [
        "tmed_c",
        "tmax_c",
        "tmin_c",
        "rh_mean_pct",
        "wind_mean_ms",
        "rad_global_mj_m2_d",
        "rad_net_mj_m2_d",
    ]
    assert prepared.shape == (2, 7)


def test_prepare_pca_data_requires_two_complete_rows() -> None:
    df = pd.DataFrame(
        {
            "tmed_c": [25.0, None],
            "tmax_c": [31.0, 32.0],
            "tmin_c": [21.0, 22.0],
            "rh_mean_pct": [80.0, 81.0],
            "wind_mean_ms": [2.1, 2.2],
            "rad_global_mj_m2_d": [18.0, 19.0],
            "rad_net_mj_m2_d": [10.0, 11.0],
        }
    )

    with pytest.raises(ValueError, match="at least two complete rows"):
        prepare_pca_data(df)


def test_slugify_label_normalizes_pca_output_names() -> None:
    assert slugify_label("Mata Atlântica") == "mata_atlantica"


def _setup_calibration_dirs(
    tmp_path,
    *,
    cleaned_ref: list[float] | None = None,
    computed_ref: list[float] | None = None,
) -> tuple[object, object, object, pd.DataFrame, pd.DataFrame | None]:
    cleaned_dir = tmp_path / "cleaned"
    results_dir = tmp_path / "results"
    tables_dir = tmp_path / "tables"
    cleaned_dir.mkdir()
    results_dir.mkdir()

    weather = pd.DataFrame(
        {
            "date": pd.date_range("2024-01-01", periods=4, freq="D"),
            "tmin_c": [20.0, 20.2, 20.4, 20.6],
            "tmax_c": [30.0, 30.2, 30.4, 30.6],
            "tmed_c": [25.0, 25.2, 25.4, 25.6],
            "ra_extraterrestre_mj_m2_d": [34.0, 34.2, 34.4, 34.6],
        }
    )
    cleaned = weather.copy()
    cleaned["et_penman_monteith"] = cleaned_ref or [10.0, 10.0, 10.0, 10.0]
    cleaned.to_csv(cleaned_dir / "manaus_daily.csv", index=False)

    computed: pd.DataFrame | None = None
    if computed_ref is not None:
        computed = weather.copy()
        computed["et_penman_monteith"] = computed_ref
        computed.to_csv(results_dir / "manaus_daily_eto.csv", index=False)
    return cleaned_dir, results_dir, tables_dir, cleaned, computed


def _calibration_args(
    input_dir,
    output_dir,
    *,
    results_input: str | None = None,
) -> argparse.Namespace:
    return argparse.Namespace(
        input=str(input_dir),
        output=str(output_dir),
        year=2024,
        site="manaus",
        all_sites=False,
        method="hargreaves_samani",
        results_input=results_input,
        train_start="2024-01-01",
        train_end="2024-01-02",
        test_start="2024-01-03",
        test_end="2024-01-04",
    )


def test_calibrate_command_writes_coefficients_and_metrics(tmp_path, monkeypatch) -> None:
    input_dir, results_dir, output_dir, _, _ = _setup_calibration_dirs(
        tmp_path, cleaned_ref=[4.1, 4.2, 4.3, 4.4]
    )
    monkeypatch.setattr(cli, "OUTPUTS_RESULTS", results_dir)

    cmd_calibrate(_calibration_args(input_dir, output_dir))

    assert (output_dir / "manaus_hargreaves_samani_calibration_coefficients.csv").exists()
    assert not (output_dir / "hargreaves_samani_calibration_transfer.csv").exists()
    metrics = pd.read_csv(output_dir / "manaus_hargreaves_samani_calibration_metrics.csv")
    assert set(metrics["period"]) == {"train", "test"}
    assert set(metrics["variant"]) == {"original", "calibrated"}


def _calibration_weather(site_coefficient: float) -> pd.DataFrame:
    dates = pd.date_range("2024-01-01", periods=8, freq="D")
    tmin = np.linspace(18.0, 21.0, len(dates))
    tmax = tmin + np.linspace(6.0, 12.0, len(dates))
    weather = pd.DataFrame(
        {
            "date": dates,
            "tmin_c": tmin,
            "tmax_c": tmax,
            "tmed_c": (tmin + tmax) / 2.0,
            "ra_extraterrestre_mj_m2_d": np.linspace(30.0, 36.0, len(dates)),
        }
    )
    weather["et_penman_monteith"] = site_coefficient * weather["ra_extraterrestre_mj_m2_d"]
    return weather


def test_calibrate_command_writes_transfer_table_across_configured_sites(tmp_path) -> None:
    input_dir = tmp_path / "cleaned"
    output_dir = tmp_path / "tables"
    input_dir.mkdir()
    _calibration_weather(0.04).to_csv(input_dir / "manaus_daily.csv", index=False)
    _calibration_weather(0.02).to_csv(input_dir / "piracicaba_daily.csv", index=False)

    args = argparse.Namespace(
        input=str(input_dir),
        output=str(output_dir),
        year=2024,
        site=None,
        all_sites=True,
        method="hargreaves_samani",
        results_input=None,
        train_start="2024-01-01",
        train_end="2024-01-05",
        test_start="2024-01-06",
        test_end="2024-01-08",
        train_fraction=None,
        free_exponent=True,
    )
    cmd_calibrate(args)

    transfer = pd.read_csv(output_dir / "hargreaves_samani_calibration_transfer.csv")
    assert set(zip(transfer["fit_site"], transfer["score_site"], strict=True)) == {
        ("manaus", "piracicaba"),
        ("piracicaba", "manaus"),
    }
    assert transfer["exponent_status"].eq("fitted").all()
    columns = list(transfer.columns)
    assert columns.index("calibrated_rmse") == columns.index("original_rmse") + 1
    manaus_coefficients = pd.read_csv(
        output_dir / "manaus_hargreaves_samani_calibration_coefficients.csv"
    )
    manaus_to_piracicaba = transfer.query(
        "fit_site == 'manaus' and score_site == 'piracicaba'"
    ).iloc[0]
    assert manaus_to_piracicaba["coefficient"] == pytest.approx(
        manaus_coefficients.loc[0, "coefficient"]
    )
    assert manaus_to_piracicaba["exponent"] == pytest.approx(manaus_coefficients.loc[0, "exponent"])
    metrics = pd.read_csv(output_dir / "manaus_hargreaves_samani_calibration_metrics.csv")
    assert set(metrics["period"]) == {"train", "test"}
    assert set(metrics["variant"]) == {"original", "calibrated"}


def test_calibrate_command_rejects_free_exponent_for_other_methods(tmp_path) -> None:
    args = argparse.Namespace(
        input=str(tmp_path),
        output=str(tmp_path / "tables"),
        method="turc",
        free_exponent=True,
    )

    with pytest.raises(ValueError, match="hargreaves_samani"):
        cmd_calibrate(args)


def test_calibrate_command_ignores_global_computed_daily_eto_for_custom_input(
    tmp_path, monkeypatch
) -> None:
    cleaned_dir, results_dir, tables_dir, cleaned, _ = _setup_calibration_dirs(
        tmp_path, computed_ref=[4.1, 4.2, 4.3, 4.4]
    )
    monkeypatch.setattr(cli, "OUTPUTS_RESULTS", results_dir)

    cmd_calibrate(_calibration_args(cleaned_dir, tables_dir))

    result_from_cleaned = calibration.calibrate_method(
        cleaned,
        method="hargreaves_samani",
        train_start="2024-01-01",
        train_end="2024-01-02",
        test_start="2024-01-03",
        test_end="2024-01-04",
    )
    coefficients = pd.read_csv(tables_dir / "manaus_hargreaves_samani_calibration_coefficients.csv")
    assert coefficients.loc[0, "coefficient"] == pytest.approx(
        result_from_cleaned.coefficients.loc[0, "coefficient"]
    )


def test_calibrate_command_uses_explicit_results_input(tmp_path) -> None:
    cleaned_dir, results_dir, tables_dir, _, computed = _setup_calibration_dirs(
        tmp_path, computed_ref=[4.1, 4.2, 4.3, 4.4]
    )

    cmd_calibrate(_calibration_args(cleaned_dir, tables_dir, results_input=str(results_dir)))

    assert computed is not None
    result_from_computed = calibration.calibrate_method(
        computed,
        method="hargreaves_samani",
        train_start="2024-01-01",
        train_end="2024-01-02",
        test_start="2024-01-03",
        test_end="2024-01-04",
    )
    coefficients = pd.read_csv(tables_dir / "manaus_hargreaves_samani_calibration_coefficients.csv")
    assert coefficients.loc[0, "coefficient"] == pytest.approx(
        result_from_computed.coefficients.loc[0, "coefficient"]
    )


def test_calibrate_command_requires_explicit_results_input_file(tmp_path) -> None:
    cleaned_dir, results_dir, tables_dir, _, _ = _setup_calibration_dirs(tmp_path)

    with pytest.raises(ValueError, match="Computed results file .*manaus_daily_eto.csv.* not found"):
        cmd_calibrate(_calibration_args(cleaned_dir, tables_dir, results_input=str(results_dir)))


def test_calibrate_command_allows_nonfinite_values_in_computed_reference(tmp_path) -> None:
    cleaned_dir, results_dir, tables_dir, _, _ = _setup_calibration_dirs(
        tmp_path, computed_ref=[np.nan, 4.2, 4.3, 4.4]
    )

    cmd_calibrate(_calibration_args(cleaned_dir, tables_dir, results_input=str(results_dir)))

    assert (tables_dir / "manaus_hargreaves_samani_calibration_metrics.csv").exists()


def test_run_site_computes_from_selected_cleaned_directory(monkeypatch, tmp_path) -> None:
    args = cli.build_parser().parse_args([
        "run-site", "--site", "manaus", "--output", str(tmp_path),
        "--steps", "compute-eto,validate-data",
    ])
    calls = []
    monkeypatch.setattr(cli, "cmd_compute_eto", lambda args: calls.append(args))
    monkeypatch.setattr(cli, "cmd_validate_data", lambda args: calls.append(args))
    cli.cmd_run_site(args)
    assert calls[0].input == str(tmp_path)
    assert calls[1].use_calculated_results is True


def test_reproduce_core_audits_fresh_custom_input_results(monkeypatch) -> None:
    args = cli.build_parser().parse_args(
        ["quickstart", "--input", "custom.xlsx", "--output", "custom_cleaned"]
    )
    steps: list[str] = []
    calls = []
    downstream_inputs: list[str | None] = []
    monkeypatch.setattr(cli, "cmd_clean", lambda a: steps.append(f"clean:{a.eto_source}"))
    monkeypatch.setattr(cli, "cmd_compute_eto", lambda a: (steps.append("compute"), calls.append(a)))
    monkeypatch.setattr(
        cli,
        "_run_downstream_analysis",
        lambda a, *, cleaned_input=None: (
            steps.append("downstream"),
            downstream_inputs.append(cleaned_input),
        ),
    )
    monkeypatch.setattr(cli, "cmd_validate_data", lambda a: (steps.append("validate"), calls.append(a)))
    monkeypatch.setattr(cli, "cmd_summarize", lambda a: steps.append("summarize"))
    cli.cmd_reproduce_core(args)
    assert steps == ["clean:precomputed", "compute", "downstream", "validate", "summarize"]
    assert calls[0].input == "custom_cleaned"
    assert downstream_inputs == ["custom_cleaned"]
    assert calls[1].use_calculated_results is True


def test_top_level_year_flag_is_not_overwritten_by_subparser() -> None:
    parser = build_parser()
    assert parser.parse_args(["--year", "2023", "clean"]).year == 2023
    assert parser.parse_args(["clean", "--year", "2023"]).year == 2023
    assert parser.parse_args(["clean"]).year == DEFAULT_YEAR
    assert parser.parse_args(["--year", "2023", "run-one", "--site", "manaus"]).year == 2023


def test_run_site_honors_explicit_eto_source_flags(monkeypatch, tmp_path) -> None:
    calls: list[str] = []
    monkeypatch.setattr(cli, "cmd_clean", lambda a: calls.append("clean"))
    monkeypatch.setattr(cli, "cmd_inspect", lambda a: calls.append("inspect"))
    monkeypatch.setattr(cli, "cmd_compute_eto", lambda a: calls.append("compute-eto"))
    monkeypatch.setattr(cli, "cmd_validate_data", lambda a: calls.append(f"validate:{a.use_calculated_results}"))
    monkeypatch.setattr(cli, "_run_downstream_analysis", lambda a, *, cleaned_input=None: calls.append(f"downstream:{cleaned_input}"))
    monkeypatch.setattr(cli, "cmd_summarize", lambda a: calls.append("summarize"))
    monkeypatch.setattr(cli, "cmd_report_site", lambda a: calls.append("report-site"))

    precomputed = build_parser().parse_args(
        ["run-site", "--site", "manaus", "--output", str(tmp_path), "--use-precomputed-eto"]
    )
    cli.cmd_run_site(precomputed)
    assert "compute-eto" not in calls
    assert f"downstream:{tmp_path}" in calls
    assert "validate:False" in calls

    calls.clear()
    compute_with_clean = build_parser().parse_args(
        ["run-site", "--site", "manaus", "--output", str(tmp_path), "--steps", "clean", "--compute-eto"]
    )
    cli.cmd_run_site(compute_with_clean)
    assert calls == ["clean", "compute-eto"]


def test_validate_data_compute_eto_flag_computes_in_memory(tmp_path, monkeypatch) -> None:
    raw = pd.DataFrame(
        {
            "date": pd.date_range("2024-01-01", periods=2),
            "tmed_c": [25.0, 26.0],
            "tmin_c": [20.0, 21.0],
            "tmax_c": [30.0, 31.0],
            "rh_mean_pct": [75.0, 76.0],
            "wind_mean_ms": [2.0, 2.1],
            "rad_global_mj_m2_d": [18.0, 19.0],
            "rad_net_mj_m2_d": [10.0, 11.0],
            "ra_extraterrestre_mj_m2_d": [34.0, 34.5],
        }
    )
    monkeypatch.setattr(cli, "_selected_sites", lambda *a, **kw: {"manaus": {"alt_m": 60.0, "lat": -3.1}})
    monkeypatch.setattr(cli.io, "read_site_table", lambda *a, **kw: cli.io.SiteTable(frame=raw))

    args = build_parser().parse_args(
        ["validate-data", "--input", "custom.xlsx", "--output", str(tmp_path), "--site", "manaus", "--compute-eto"]
    )
    cli.cmd_validate_data(args)
    report = pd.read_csv(tmp_path / "manaus_data_quality.csv")
    pm = report[(report["stage"] == "computed_et0") & (report["variable"] == "et_penman_monteith")].iloc[0]
    assert pm["status"] == "available"
    assert pm["valid_days"] == 2


@pytest.mark.parametrize("dry_run", [True, False])
def test_clean_outputs_handles_root_overview_and_preserves_unrelated_files(
    tmp_path, monkeypatch, dry_run
) -> None:
    for name in [
        "OUTPUTS_RESULTS",
        "OUTPUTS_TABLES",
        "OUTPUTS_REPORTS",
        "OUTPUTS_FIGURES",
        "OUTPUTS_SUPPLEMENT",
    ]:
        directory = tmp_path / name.lower()
        directory.mkdir()
        monkeypatch.setattr(cli, name, directory)
    figures = cli.OUTPUTS_FIGURES
    overview = [figures / "methods_rmse_overview.png", figures / "methods_rmse_overview.svg"]
    readme = figures / "README.md"
    for path in [*overview, readme]:
        path.write_text("fixture")
    cli.cmd_clean_outputs(argparse.Namespace(dry_run=dry_run, keep_supplement=True))
    assert readme.is_file()
    assert all(path.exists() == dry_run for path in overview)
