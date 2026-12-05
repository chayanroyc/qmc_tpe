"""Tests for qmc_tpe.heuristics. Run with: pytest -q tests_heuristics.py"""

from __future__ import annotations

import warnings

import numpy as np
import pytest
from optuna.distributions import (
    CategoricalDistribution,
    FloatDistribution,
    IntDistribution,
)

from qmc_tpe.heuristics import (
    coupon_collector_partial,
    effective_bins,
    suggest_n_init,
)

SPACE = {
    "a": FloatDistribution(low=0.1, high=10.0, log=True),
    "b": FloatDistribution(low=0.1, high=10.0, log=True),
    "c": FloatDistribution(low=0.1, high=10.0, log=True),
    "k": IntDistribution(low=1, high=6),
    "s": CategoricalDistribution(choices=["u", "v", "w"]),
}
DOM = ["a", "b", "c"]
KW = dict(dominant_params=DOM, bins_per_axis=3)


# Closed form matches a Monte Carlo coupon collector simulation.
@pytest.mark.parametrize("k,m", [(10, 10), (27, 22), (50, 40)])
def test_closed_form_matches_simulation(k, m):
    rng = np.random.default_rng(0)
    draws = []
    for _ in range(3000):
        seen, n = set(), 0
        while len(seen) < m:
            seen.add(int(rng.integers(k)))
            n += 1
        draws.append(n)
    assert np.mean(draws) == pytest.approx(coupon_collector_partial(k, m), rel=0.03)


def test_notebook_numbers():
    # k = 27, full coverage ~105; 80% coverage ~43
    # (Kaggle notebook linked in heuristics.suggest_n_init).
    assert coupon_collector_partial(27, 27) == pytest.approx(105.07, abs=0.1)
    assert coupon_collector_partial(27, 22) == pytest.approx(43.4, abs=1.0)


# Space-filling designs need fewer trials than the random closed form.
@pytest.mark.parametrize("design", ["sobol", "lhs_cd", "halton", "hammersley"])
def test_design_beats_random_closed_form(design):
    r = suggest_n_init(SPACE, design=design, coverage=1.0, **KW)
    assert r["n_design"] < r["n_random_closed_form"]


def test_random_design_reproduces_closed_form():
    r = suggest_n_init(SPACE, design="random", coverage=1.0, **KW)
    # Bisection on mean coverage, so within ~60% of the expectation.
    assert 0.8 * r["n_random_closed_form"] < r["n_design"] < 2.0 * r["n_random_closed_form"]


# Monotone in coverage.
def test_monotone_in_coverage():
    ns = [
        suggest_n_init(SPACE, design="lhs", coverage=c, **KW)["n_design"]
        for c in (0.5, 0.7, 0.9, 1.0)
    ]
    assert ns == sorted(ns)


# Fewer dominant params means fewer trials.
def test_fewer_dominant_params_is_cheaper():
    kw = dict(bins_per_axis=3, coverage=1.0)
    n2 = suggest_n_init(SPACE, design="lhs", dominant_params=["a", "b"], **kw)["n_design"]
    n3 = suggest_n_init(SPACE, design="lhs", dominant_params=DOM, **kw)["n_design"]
    assert n2 < n3


# Bins: categoricals use cardinality, small ints use their level count.
def test_effective_bins():
    assert effective_bins(CategoricalDistribution(choices=["u", "v", "w", "x"]), 3) == 4
    assert effective_bins(IntDistribution(low=1, high=2), 3) == 2
    assert effective_bins(IntDistribution(low=0, high=100), 3) == 3
    assert effective_bins(FloatDistribution(low=0, high=1), 5) == 5


def test_categorical_cardinality_drives_cells():
    r = suggest_n_init(
        SPACE, design="lhs", dominant_params=["a", "s"], bins_per_axis=3,
        coverage=1.0,
    )
    assert r["bins"] == {"a": 3, "s": 3}
    assert r["k_cells"] == 9


# Info fields: n_design for Sobol is measured, n_init is not tied to it.
def test_sobol_info_fields():
    r = suggest_n_init(SPACE, design="sobol", coverage=1.0, **KW)
    assert r["n_design"] >= 1
    assert r["n_init"] == 8


def test_default_n_init():
    for design in ("lhs", "random"):
        r = suggest_n_init(SPACE, design=design, **KW)
        assert r["n_init"] == 10
        assert r["n_init_source"] == "default"
    r = suggest_n_init(SPACE, design="sobol", **KW)
    assert r["n_init"] == 8
    assert r["n_init_source"] == "default"


def test_startup_fraction():
    r = suggest_n_init(SPACE, design="lhs", n_trials=1000, startup_fraction=0.05, **KW)
    assert r["n_init"] == 50
    assert r["n_init_source"] == "fraction"
    r = suggest_n_init(SPACE, design="sobol", n_trials=1000, startup_fraction=0.05, **KW)
    assert r["n_init"] == 32
    assert r["n_init_source"] == "fraction"


def test_min_startup_floor():
    r = suggest_n_init(SPACE, design="lhs", n_trials=100, startup_fraction=0.05, **KW)
    assert r["n_init"] == 10


def test_cap_below_min_startup():
    with pytest.warns(UserWarning, match="budget"):
        r = suggest_n_init(
            SPACE, design="lhs", n_trials=12, min_startup=10,
            max_startup_fraction=0.5, **KW
        )
    assert r["n_init"] == 6
    assert r["capped"] is True


def test_startup_validation():
    with pytest.raises(ValueError):
        suggest_n_init(SPACE, startup_fraction=0.05)
    with pytest.raises(ValueError):
        suggest_n_init(SPACE, n_trials=100, startup_fraction=0.8, max_startup_fraction=0.5)
    with pytest.raises(ValueError):
        suggest_n_init(SPACE, n_trials=100, startup_fraction=0)
    with pytest.raises(ValueError):
        suggest_n_init(SPACE, min_startup=True)
    with pytest.raises(ValueError):
        suggest_n_init(SPACE, min_startup=0)


def test_gamma_min_good_trials_deprecated():
    base = suggest_n_init(SPACE, design="lhs", **KW)
    assert base["n_kde_floor"] == 100
    with pytest.warns(DeprecationWarning, match="no longer affect n_init"):
        r = suggest_n_init(SPACE, design="lhs", gamma=0.05, min_good_trials=20, **KW)
    assert r["n_kde_floor"] == 400
    assert r["n_init"] == base["n_init"]
    with pytest.warns(DeprecationWarning):
        r = suggest_n_init(SPACE, design="lhs", min_good_trials=5, **KW)
    assert r["n_kde_floor"] == 50
    assert r["n_init"] == 10


def test_large_space_skips_coverage():
    big = {
        f"x{i}": FloatDistribution(low=0.0, high=1.0) for i in range(11)
    }  # 3^11 = 177147 cells
    with pytest.warns(UserWarning, match="Coverage was skipped"):
        r = suggest_n_init(big, design="lhs")
    assert r["n_design"] is None
    assert r["n_init"] == 10
    assert r["k_cells"] == 3**11


def test_bad_inputs():
    with pytest.raises(ValueError):
        suggest_n_init(SPACE, dominant_params=["zzz"])
    with pytest.raises(ValueError):
        suggest_n_init(SPACE, coverage=1.5)


def test_budget_cap_non_sobol():
    r = suggest_n_init(SPACE, design="lhs", n_trials=50, startup_fraction=0.5, **KW)
    assert r["n_init"] == 25
    assert r["capped"] is False
    with pytest.warns(UserWarning, match="budget"):
        r = suggest_n_init(SPACE, design="lhs", n_trials=15, **KW)
    assert r["n_init"] == 7
    assert r["capped"] is True
    assert r["budget_cap"] == 7
    assert r["n_init_uncapped"] == 10


def test_budget_cap_sobol_power_of_two():
    with pytest.warns(UserWarning, match="budget"):
        r = suggest_n_init(SPACE, design="sobol", n_trials=15, **KW)
    assert r["n_init"] == 4
    assert r["capped"] is True
    assert r["budget_cap"] == 7


def test_large_budget_no_cap():
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = suggest_n_init(SPACE, design="lhs", n_trials=10_000, **KW)
    assert r["n_init"] == 10
    assert r["capped"] is False
    assert not any("budget" in str(x.message) for x in w)


def test_no_budget_means_no_cap():
    r = suggest_n_init(SPACE, design="lhs", **KW)
    assert r["budget_cap"] is None
    assert r["capped"] is False
    assert r["n_init_uncapped"] == r["n_init"]


def test_bad_budget_inputs():
    with pytest.raises(ValueError):
        suggest_n_init(SPACE, n_trials=0)
    with pytest.raises(ValueError):
        suggest_n_init(SPACE, max_startup_fraction=0)
    with pytest.raises(ValueError):
        suggest_n_init(SPACE, max_startup_fraction=1.5)


def test_bad_n_trials_type():
    with pytest.raises(ValueError):
        suggest_n_init(SPACE, n_trials=True)
    with pytest.raises(ValueError):
        suggest_n_init(SPACE, n_trials=50.0)


def test_cap_float_flooring():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = suggest_n_init(
            SPACE, design="lhs", coverage=1.0, n_trials=100,
            max_startup_fraction=0.29, **KW
        )
    assert r["budget_cap"] == 29


def test_n_trials_one():
    with pytest.warns(UserWarning, match="budget"):
        r = suggest_n_init(SPACE, design="lhs", n_trials=1, **KW)
    assert r["n_init"] == 1


def test_sobol_n_trials_two():
    with pytest.warns(UserWarning, match="budget"):
        r = suggest_n_init(SPACE, design="sobol", n_trials=2, **KW)
    assert r["n_init"] == 1


def test_sobol_fraction_equals_max():
    r = suggest_n_init(
        SPACE, design="sobol", n_trials=200, startup_fraction=0.5,
        max_startup_fraction=0.5, **KW
    )
    assert r["n_init"] == 64


def test_explicit_default_gamma_warns():
    with pytest.warns(DeprecationWarning):
        suggest_n_init(SPACE, design="lhs", gamma=0.1, **KW)


def test_below_min_startup_message():
    with pytest.warns(UserWarning, match="below min_startup"):
        suggest_n_init(SPACE, design="lhs", n_trials=12, **KW)


def test_bad_gamma_and_min_good_trials():
    with pytest.raises(ValueError):
        suggest_n_init(SPACE, gamma=0)
    with pytest.raises(ValueError):
        suggest_n_init(SPACE, min_good_trials=0)
