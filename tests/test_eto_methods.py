from __future__ import annotations

import inspect

import numpy as np
import pandas as pd
import pytest

from scripts import eto_methods
from scripts.conversions import mj_m2_day_to_mm_day
from scripts.fao56 import penman_monteith_fao56

PUBLIC_METHODS = [
    "camargo",
    "hargreaves_samani",
    "makkink",
    "mccloud",
    "priestley_taylor",
    "turc",
    "global_radiation",
    "ivanov",
    "jensen_heise",
    "garcia_lopez",
    "net_radiation",
    "radiation_temperature",
    "lungeon",
    "stephens_stewart",
    "hicks_hess",
    "valiantzas",
]

SYNTHETIC_WEATHER = {
    "t_mean_c": np.array([20.0, 25.0, 30.0]),
    "t_min_c": np.array([15.0, 20.0, 25.0]),
    "t_max_c": np.array([25.0, 30.0, 35.0]),
    "ra_mj_m2_day": np.array([30.0, 35.0, 40.0]),
    "rs_mj_m2_day": np.array([16.0, 18.0, 20.0]),
    "rn_mj_m2_day": np.array([8.0, 10.0, 12.0]),
    "delta_kpa_c": np.array([0.1447, 0.1887, 0.2434]),
    "gamma_kpa_c": np.array([0.0665, 0.0665, 0.0665]),
    "rh_mean_pct": np.array([80.0, 70.0, 60.0]),
    "wind_2m_m_s": np.array([1.5, 2.0, 2.5]),
}

METHOD_CASES = {
    "camargo": (
        eto_methods.camargo,
        {
            "t_mean_c": SYNTHETIC_WEATHER["t_mean_c"],
            "ra_mj_m2_day": SYNTHETIC_WEATHER["ra_mj_m2_day"],
        },
        np.array([2.4489795918, 3.5714285714, 4.8979591837]),
    ),
    "hargreaves_samani": (
        eto_methods.hargreaves_samani,
        {
            "t_min_c": SYNTHETIC_WEATHER["t_min_c"],
            "t_max_c": SYNTHETIC_WEATHER["t_max_c"],
            "t_mean_c": SYNTHETIC_WEATHER["t_mean_c"],
            "ra_mj_m2_day": SYNTHETIC_WEATHER["ra_mj_m2_day"],
        },
        np.array([3.3664704462, 4.4470658981, 5.6760947912]),
    ),
    "makkink": (
        eto_methods.makkink,
        {
            "delta_kpa_c": SYNTHETIC_WEATHER["delta_kpa_c"],
            "gamma_kpa_c": SYNTHETIC_WEATHER["gamma_kpa_c"],
            "rs_mj_m2_day": SYNTHETIC_WEATHER["rs_mj_m2_day"],
        },
        np.array([2.6093444651, 3.1938090973, 3.7910443790]),
    ),
    "mccloud": (
        eto_methods.mccloud,
        {"t_mean_c": SYNTHETIC_WEATHER["t_mean_c"]},
        np.array([2.9016813159, 5.3346227467, 9.8074863335]),
    ),
    "priestley_taylor": (
        eto_methods.priestley_taylor,
        {
            "delta_kpa_c": SYNTHETIC_WEATHER["delta_kpa_c"],
            "gamma_kpa_c": SYNTHETIC_WEATHER["gamma_kpa_c"],
            "rn_mj_m2_day": SYNTHETIC_WEATHER["rn_mj_m2_day"],
        },
        np.array([2.8188311688, 3.8027317510, 4.8471304107]),
    ),
    "turc": (
        eto_methods.turc,
        {
            "t_mean_c": SYNTHETIC_WEATHER["t_mean_c"],
            "rs_mj_m2_day": SYNTHETIC_WEATHER["rs_mj_m2_day"],
            "rh_mean_pct": SYNTHETIC_WEATHER["rh_mean_pct"],
        },
        np.array([3.2121856000, 3.9017127500, 4.5761040000]),
    ),
    "global_radiation": (
        eto_methods.global_radiation,
        {"rs_mj_m2_day": SYNTHETIC_WEATHER["rs_mj_m2_day"]},
        np.array([3.4612244898, 3.8938775510, 4.3265306122]),
    ),
    "ivanov": (
        eto_methods.ivanov,
        {
            "t_mean_c": SYNTHETIC_WEATHER["t_mean_c"],
            "rh_mean_pct": SYNTHETIC_WEATHER["rh_mean_pct"],
        },
        np.array([2.4300000000, 4.5000000000, 7.2600000000]),
    ),
    "jensen_heise": (
        eto_methods.jensen_heise,
        {
            "t_mean_c": SYNTHETIC_WEATHER["t_mean_c"],
            "rs_mj_m2_day": SYNTHETIC_WEATHER["rs_mj_m2_day"],
        },
        np.array([2.7755102041, 4.0408163265, 5.5102040816]),
    ),
    "garcia_lopez": (
        eto_methods.garcia_lopez,
        {
            "t_mean_c": SYNTHETIC_WEATHER["t_mean_c"],
            "rh_mean_pct": SYNTHETIC_WEATHER["rh_mean_pct"],
            "wind_2m_m_s": SYNTHETIC_WEATHER["wind_2m_m_s"],
            "rs_mj_m2_day": SYNTHETIC_WEATHER["rs_mj_m2_day"],
        },
        np.array([1.3387755102, 3.0416326531, 5.8285714286]),
    ),
    "net_radiation": (
        eto_methods.net_radiation,
        {"rn_mj_m2_day": SYNTHETIC_WEATHER["rn_mj_m2_day"]},
        np.array([3.2640000000, 4.0800000000, 4.8960000000]),
    ),
    "radiation_temperature": (
        eto_methods.radiation_temperature,
        {
            "t_mean_c": SYNTHETIC_WEATHER["t_mean_c"],
            "rs_mj_m2_day": SYNTHETIC_WEATHER["rs_mj_m2_day"],
        },
        np.array([2.2857142857, 2.9387755102, 3.6734693878]),
    ),
    "lungeon": (
        eto_methods.lungeon,
        {
            "t_mean_c": SYNTHETIC_WEATHER["t_mean_c"],
            "rh_mean_pct": SYNTHETIC_WEATHER["rh_mean_pct"],
        },
        np.array([0.3200000000, 0.6075000000, 1.0000000000]),
    ),
    "stephens_stewart": (
        eto_methods.stephens_stewart,
        {
            "t_mean_c": SYNTHETIC_WEATHER["t_mean_c"],
            "rs_mj_m2_day": SYNTHETIC_WEATHER["rs_mj_m2_day"],
        },
        np.array([2.4097959184, 3.2532244898, 4.2171428571]),
    ),
    "hicks_hess": (
        eto_methods.hicks_hess,
        {
            "t_mean_c": SYNTHETIC_WEATHER["t_mean_c"],
            "rs_mj_m2_day": SYNTHETIC_WEATHER["rs_mj_m2_day"],
            "wind_2m_m_s": SYNTHETIC_WEATHER["wind_2m_m_s"],
        },
        np.array([3.3942857143, 5.1884081633, 7.5114285714]),
    ),
    "valiantzas": (
        eto_methods.valiantzas,
        {
            "t_mean_c": SYNTHETIC_WEATHER["t_mean_c"],
            "t_min_c": SYNTHETIC_WEATHER["t_min_c"],
            "rs_mj_m2_day": SYNTHETIC_WEATHER["rs_mj_m2_day"],
            "latitude_deg": -22.7,
        },
        np.array([3.3369135159, 4.1804917945, 5.0849294621]),
    ),
}


def test_radiation_conversion_accepts_arrays_and_preserves_series_index() -> None:
    converted = mj_m2_day_to_mm_day(np.array([2.45, 4.90]))
    assert np.allclose(converted, np.array([1.0, 2.0]))

    series = pd.Series([2.45, 4.90], index=["a", "b"], name="rn")
    converted_series = mj_m2_day_to_mm_day(series)

    assert isinstance(converted_series, pd.Series)
    assert converted_series.index.tolist() == ["a", "b"]
    assert converted_series.name == "rn"
    assert converted_series.tolist() == [1.0, 2.0]


@pytest.mark.parametrize("method_name", PUBLIC_METHODS)
def test_public_methods_have_synthetic_regression_values(method_name: str) -> None:
    function, kwargs, expected = METHOD_CASES[method_name]

    result = np.asarray(function(**kwargs), dtype=float)

    assert result.shape == expected.shape
    assert np.all(np.isfinite(result))
    assert np.all(result > 0)
    assert np.all(np.diff(result) > 0)
    assert np.allclose(result, expected, rtol=1e-10, atol=1e-10)


def test_jensen_heise_keeps_configured_temperature_intercept() -> None:
    t_mean = np.array([20.0, 25.0, 30.0])
    rs_mj = np.array([16.0, 18.0, 20.0])
    rs_mm = rs_mj / 2.45
    configured = rs_mm * 0.025 * (t_mean - 3.0)
    cited_with_negative_intercept = rs_mm * 0.025 * (t_mean + 3.0)
    cited_metric_intercept = rs_mm * (0.025 * t_mean + 0.08)

    result = np.asarray(
        eto_methods.jensen_heise(t_mean_c=t_mean, rs_mj_m2_day=rs_mj),
        dtype=float,
    )

    assert np.allclose(result, configured, rtol=0.0, atol=1e-12)
    assert np.max(np.abs(result - cited_with_negative_intercept)) > 0.5
    assert np.max(np.abs(result - cited_metric_intercept)) > 0.5


def test_hargreaves_samani_is_zero_when_temperature_range_is_zero() -> None:
    result = eto_methods.hargreaves_samani(
        t_min_c=np.array([25.0]),
        t_max_c=np.array([25.0]),
        t_mean_c=np.array([25.0]),
        ra_mj_m2_day=np.array([35.0]),
    )

    assert np.allclose(result, np.array([0.0]), rtol=0.0, atol=1e-12)


def test_hargreaves_samani_default_exponent_matches_square_root() -> None:
    kwargs = {
        "t_min_c": np.array([20.0, 21.0]),
        "t_max_c": np.array([30.0, 33.0]),
        "t_mean_c": np.array([25.0, 27.0]),
        "ra_mj_m2_day": np.array([34.0, 36.0]),
    }

    default = np.asarray(eto_methods.hargreaves_samani(**kwargs), dtype=float)
    explicit = np.asarray(eto_methods.hargreaves_samani(**kwargs, exponent=0.5), dtype=float)

    assert explicit == pytest.approx(default, rel=0.0, abs=0.0)


def test_hargreaves_samani_exponent_changes_temperature_range_power() -> None:
    result = eto_methods.hargreaves_samani(
        t_min_c=20.0,
        t_max_c=30.0,
        t_mean_c=25.0,
        ra_mj_m2_day=24.5,
        coefficient=0.0023,
        exponent=1.0,
    )
    # Ra_mm = 24.5 / 2.45 = 10; range = 10; (Tmean + 17.8) = 42.8
    assert result == pytest.approx(0.0023 * 10.0 * 10.0 * 42.8)


def test_hargreaves_samani_rejects_non_positive_exponent() -> None:
    with pytest.raises(ValueError, match="greater than 0"):
        eto_methods.hargreaves_samani(
            t_min_c=20.0,
            t_max_c=30.0,
            t_mean_c=25.0,
            ra_mj_m2_day=30.0,
            exponent=0.0,
        )


def test_hargreaves_samani_propagates_nan_for_non_default_exponent() -> None:
    scalar = eto_methods.hargreaves_samani(
        t_min_c=np.nan,
        t_max_c=30.0,
        t_mean_c=25.0,
        ra_mj_m2_day=30.0,
        exponent=0.4,
    )
    assert np.isnan(scalar)

    arr = eto_methods.hargreaves_samani(
        t_min_c=np.array([20.0, np.nan, 25.0]),
        t_max_c=np.array([30.0, 30.0, 25.0]),
        t_mean_c=np.array([25.0, 25.0, 25.0]),
        ra_mj_m2_day=np.array([30.0, 30.0, 30.0]),
        exponent=0.4,
    )
    assert np.isfinite(arr[0]) and arr[0] > 0.0
    assert np.isnan(arr[1])
    assert arr[2] == 0.0


def test_turc_propagates_nan_relative_humidity() -> None:
    result = eto_methods.turc(
        t_mean_c=np.array([25.0, 25.0, 25.0]),
        rs_mj_m2_day=np.array([18.0, 18.0, 18.0]),
        rh_mean_pct=np.array([40.0, np.nan, 70.0]),
    )
    assert np.isfinite(result[0])
    assert np.isnan(result[1])
    assert np.isfinite(result[2])
    assert result[0] > result[2]


def test_penman_monteith_fao56_matches_reference_scalar_calculation() -> None:
    result = penman_monteith_fao56(
        t_mean_c=25.0,
        rn_mj_m2_day=10.0,
        g_mj_m2_day=0.0,
        wind_2m_m_s=2.0,
        saturation_vapor_pressure_kpa=3.1678,
        actual_vapor_pressure_kpa=2.0,
        delta_kpa_c=0.1887,
        gamma_kpa_c=0.0665,
    )

    assert np.isclose(result, 4.124144185, rtol=1e-10, atol=1e-10)


def test_all_public_method_functions_have_unit_docstrings_and_type_hints() -> None:
    for function_name in PUBLIC_METHODS:
        function = getattr(eto_methods, function_name)
        doc = inspect.getdoc(function)

        assert doc is not None
        assert "Parameters" in doc
        assert "Units" in doc
        assert "Returns" in doc
        assert inspect.signature(function).return_annotation != inspect.Signature.empty

    assert inspect.getdoc(penman_monteith_fao56)
    assert "FAO-56" in inspect.getdoc(penman_monteith_fao56)
