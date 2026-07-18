"""Tests for qmc_tpe. Run with: pytest -q tests_qmc_tpe.py"""

from __future__ import annotations

import json
import warnings

import numpy as np
import optuna
import pytest
from optuna.distributions import (
    CategoricalDistribution,
    FloatDistribution,
    IntDistribution,
)
from scipy.stats import qmc

from qmc_tpe import InitDesignTPESampler, available_designs
from qmc_tpe.init_designs import CustomDesign, get_design
from qmc_tpe.param_mapping import map_unit

optuna.logging.set_verbosity(optuna.logging.WARNING)

N, D, SEED = 64, 4, 7
DESIGNS = available_designs()


# 1. Every design returns the right shape, stays in [0, 1), and (except for the
#    random baseline) has lower centered discrepancy than random.
@pytest.mark.parametrize("name", DESIGNS)
def test_shape_and_bounds(name):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        pts = get_design(name).generate(N, D, SEED)
    assert pts.shape == (N, D)
    assert pts.min() >= 0.0 and pts.max() < 1.0


_LOW_DISCREPANCY = [
    d for d in DESIGNS if d not in ("random", "grid", "poisson_disk")
]


@pytest.mark.parametrize("name", _LOW_DISCREPANCY)
def test_discrepancy_beats_random(name):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        pts = get_design(name).generate(N, D, SEED)
    baseline = np.median(
        [
            qmc.discrepancy(get_design("random").generate(N, D, s), method="CD")
            for s in range(20)
        ]
    )
    assert qmc.discrepancy(pts, method="CD") < baseline


def _min_pairwise(pts):
    from scipy.spatial.distance import pdist

    return pdist(pts).min()


def test_poisson_disk_beats_random_on_maximin():
    # Poisson disk optimises point separation, not discrepancy.
    pts = get_design("poisson_disk").generate(N, D, SEED)
    baseline = np.median(
        [_min_pairwise(get_design("random").generate(N, D, s)) for s in range(20)]
    )
    assert _min_pairwise(pts) > baseline


def test_grid_is_exact_when_n_is_a_power():
    pts = get_design("grid").generate(16, 2, SEED)  # 4^2
    assert len(np.unique(pts[:, 0])) == 4
    assert len(np.unique(pts, axis=0)) == 16


# 2. Mapping: bounds, log, step, int and categorical.
def test_map_float_linear():
    d = FloatDistribution(low=-3.0, high=5.0)
    assert map_unit(0.0, d) == pytest.approx(-3.0)
    assert map_unit(0.5, d) == pytest.approx(1.0)
    assert map_unit(1.0 - 1e-15, d) <= 5.0


def test_map_float_log():
    d = FloatDistribution(low=1e-4, high=1e2, log=True)
    assert map_unit(0.5, d) == pytest.approx(np.sqrt(1e-4 * 1e2))
    for u in np.linspace(0, 1, 101):
        assert d.low <= map_unit(u, d) <= d.high


def test_map_float_step():
    d = FloatDistribution(low=0.0, high=1.0, step=0.25)
    vals = {map_unit(u, d) for u in np.linspace(0, 1, 50)}
    assert vals <= {0.0, 0.25, 0.5, 0.75, 1.0}


def test_map_int_uniform_levels():
    d = IntDistribution(low=1, high=4)
    counts = np.bincount([map_unit(u, d) for u in (np.arange(400) + 0.5) / 400])
    assert set(np.nonzero(counts)[0]) == {1, 2, 3, 4}
    assert counts[1:].std() == 0  # equal strata


def test_map_int_step_and_log():
    d = IntDistribution(low=0, high=10, step=5)
    assert {map_unit(u, d) for u in np.linspace(0, 1, 30)} == {0, 5, 10}
    dl = IntDistribution(low=1, high=1000, log=True)
    for u in np.linspace(0, 1, 101):
        assert 1 <= map_unit(u, dl) <= 1000


def test_map_categorical_is_stratified():
    d = CategoricalDistribution(choices=["a", "b", "c"])
    got = [map_unit(u, d) for u in (np.arange(300) + 0.5) / 300]
    assert {got.count(c) for c in "abc"} == {100}


# 3. TPE takes over at exactly n_init completed trials, and the startup params
#    match the design matrix row by row.
def _space():
    return {
        "x": FloatDistribution(low=-5.0, high=5.0),
        "y": FloatDistribution(low=1e-3, high=1e1, log=True),
        "k": IntDistribution(low=1, high=6),
        "c": CategoricalDistribution(choices=["u", "v", "w"]),
    }


def test_startup_rows_then_tpe():
    space, n_init = _space(), 16
    sampler = InitDesignTPESampler(space, n_init=n_init, design="sobol", design_seed=1)
    expected = sampler._points.copy()

    study = optuna.create_study(sampler=sampler)
    study.optimize(
        lambda t: (
            t.suggest_float("x", -5, 5) ** 2
            + t.suggest_float("y", 1e-3, 1e1, log=True)
            + t.suggest_int("k", 1, 6)
            + len(t.suggest_categorical("c", ["u", "v", "w"]))
        ),
        n_trials=n_init + 5,
    )

    for i in range(n_init):
        row = {
            name: map_unit(expected[i][j], space[name])
            for j, name in enumerate(space)
        }
        for name in space:
            if isinstance(row[name], str):
                assert study.trials[i].params[name] == row[name]
            else:
                assert study.trials[i].params[name] == pytest.approx(
                    row[name], rel=1e-9
                )
    assert len(study.trials) == n_init + 5


def test_pruned_trials_count_toward_startup():
    space = {"x": FloatDistribution(low=0.0, high=1.0)}
    sampler = InitDesignTPESampler(space, n_init=4, design="lhs")
    study = optuna.create_study(sampler=sampler)

    def obj(t):
        t.suggest_float("x", 0, 1)
        raise optuna.TrialPruned

    study.optimize(obj, n_trials=4)
    assert sampler._startup_finished(study)


# 4. Reproducibility.
def test_reproducible_with_seed():
    def run():
        s = InitDesignTPESampler(
            _space(), n_init=8, design="lhs_cd", design_seed=123, seed=0
        )
        st = optuna.create_study(sampler=s)
        st.optimize(
            lambda t: t.suggest_float("x", -5, 5)
            + t.suggest_float("y", 1e-3, 1e1, log=True)
            + t.suggest_int("k", 1, 6)
            + len(t.suggest_categorical("c", ["u", "v", "w"])),
            n_trials=12,
        )
        return [t.params for t in st.trials]

    assert run() == run()


# 5. Parallel workers on an RDB: no design row is used twice.
def test_parallel_rdb_unique_rows(tmp_path):
    url = f"sqlite:///{tmp_path}/p.db"
    space = {"x": FloatDistribution(low=0.0, high=1.0)}
    n_init = 20

    def make():
        return InitDesignTPESampler(space, n_init=n_init, design="halton", design_seed=5)

    study = optuna.create_study(storage=url, study_name="p", sampler=make())
    study.optimize(lambda t: t.suggest_float("x", 0, 1), n_trials=n_init, n_jobs=4)

    xs = [t.params["x"] for t in study.trials[:n_init]]
    assert len(set(xs)) == n_init
    expected = sorted(make()._points[:, 0].tolist())
    assert sorted(xs) == pytest.approx(expected)


def test_config_mismatch_is_rejected(tmp_path):
    url = f"sqlite:///{tmp_path}/m.db"
    space = {"x": FloatDistribution(low=0.0, high=1.0)}
    study = optuna.create_study(
        storage=url,
        study_name="m",
        sampler=InitDesignTPESampler(space, n_init=10, design="lhs", design_seed=1),
    )
    study.optimize(lambda t: t.suggest_float("x", 0, 1), n_trials=2)

    study2 = optuna.load_study(
        storage=url,
        study_name="m",
        sampler=InitDesignTPESampler(space, n_init=10, design="sobol", design_seed=1),
    )
    with pytest.raises(ValueError, match="differs"):
        study2.optimize(lambda t: t.suggest_float("x", 0, 1), n_trials=1)


def test_config_distribution_mismatch_is_rejected(tmp_path):
    url = f"sqlite:///{tmp_path}/distribution-mismatch.db"
    study = optuna.create_study(
        storage=url,
        study_name="distribution-mismatch",
        sampler=InitDesignTPESampler(
            {"x": FloatDistribution(low=0.0, high=1.0)},
            n_init=4,
            design="lhs",
            design_seed=1,
        ),
    )
    study.optimize(lambda t: t.suggest_float("x", 0, 1), n_trials=1)

    study2 = optuna.load_study(
        storage=url,
        study_name="distribution-mismatch",
        sampler=InitDesignTPESampler(
            {"x": FloatDistribution(low=0.0, high=2.0)},
            n_init=4,
            design="lhs",
            design_seed=1,
        ),
    )
    with pytest.raises(ValueError, match="differs"):
        study2.optimize(lambda t: t.suggest_float("x", 0, 2), n_trials=1)


def test_config_includes_supported_distribution_definitions():
    sampler = InitDesignTPESampler(
        {
            "f": FloatDistribution(low=0.0, high=1.0, step=0.25),
            "i": IntDistribution(low=1, high=9, step=2),
            "c": CategoricalDistribution(choices=["a", "b"]),
        },
        n_init=2,
        design="lhs",
    )
    config = json.loads(sampler._config())
    assert config["distributions"] == {
        "f": {"type": "float", "low": 0.0, "high": 1.0, "log": False, "step": 0.25},
        "i": {"type": "int", "low": 1, "high": 9, "log": False, "step": 2},
        "c": {"type": "categorical", "choices": ["a", "b"]},
    }


def test_config_custom_points_mismatch_is_rejected(tmp_path):
    url = f"sqlite:///{tmp_path}/custom-mismatch.db"
    space = {"x": FloatDistribution(low=0.0, high=1.0)}
    study = optuna.create_study(
        storage=url,
        study_name="custom-mismatch",
        sampler=InitDesignTPESampler(
            space,
            n_init=2,
            design=CustomDesign(np.array([[0.1], [0.9]])),
            design_seed=1,
        ),
    )
    study.optimize(lambda t: t.suggest_float("x", 0, 1), n_trials=1)

    study2 = optuna.load_study(
        storage=url,
        study_name="custom-mismatch",
        sampler=InitDesignTPESampler(
            space,
            n_init=2,
            design=CustomDesign(np.array([[0.2], [0.8]])),
            design_seed=1,
        ),
    )
    with pytest.raises(ValueError, match="differs"):
        study2.optimize(lambda t: t.suggest_float("x", 0, 1), n_trials=1)


def test_custom_design_rejects_non_finite_points():
    with pytest.raises(ValueError, match="finite"):
        CustomDesign(np.array([[np.nan]]))


def test_sampler_rejects_non_finite_design_output():
    class InvalidDesign:
        name = "invalid"

        def generate(self, n, d, seed):
            return np.full((n, d), np.nan)

    with pytest.raises(ValueError, match="finite"):
        InitDesignTPESampler(
            {"x": FloatDistribution(low=0.0, high=1.0)},
            n_init=1,
            design=InvalidDesign(),
        )


@pytest.mark.parametrize("bad_value", [-1e-9, 1.0])
def test_sampler_rejects_out_of_range_design_output(bad_value):
    class InvalidDesign:
        name = "invalid"

        def generate(self, n, d, seed):
            return np.full((n, d), bad_value)

    with pytest.raises(ValueError, match=r"lie in \[0, 1\)"):
        InitDesignTPESampler(
            {"x": FloatDistribution(low=0.0, high=1.0)},
            n_init=1,
            design=InvalidDesign(),
        )


def test_design_metadata_does_not_affect_config():
    class DesignWithMetadata:
        name = "metadata"
        points = "unrelated metadata"

        def generate(self, n, d, seed):
            return np.zeros((n, d))

    sampler = InitDesignTPESampler(
        {"x": FloatDistribution(low=0.0, high=1.0)},
        n_init=1,
        design=DesignWithMetadata(),
    )
    assert "points_sha256" not in sampler._config()


def test_empty_search_space_is_supported():
    sampler = InitDesignTPESampler({}, n_init=1, design="random")
    assert sampler._points.shape == (1, 0)


# 6. Multi-objective.
def test_multi_objective():
    space = {"x": FloatDistribution(low=0.0, high=1.0)}
    sampler = InitDesignTPESampler(space, n_init=8, design="sobol")
    study = optuna.create_study(directions=["minimize", "maximize"], sampler=sampler)
    study.optimize(
        lambda t: (lambda x: (x**2, (1 - x) ** 2))(t.suggest_float("x", 0, 1)),
        n_trials=16,
    )
    assert len(study.trials) == 16
    assert study.best_trials


# 7. Custom design (warm starts).
def test_custom_design():
    pts = np.array([[0.1], [0.9], [0.5]])
    space = {"x": FloatDistribution(low=0.0, high=10.0)}
    sampler = InitDesignTPESampler(space, n_init=3, design=CustomDesign(pts))
    study = optuna.create_study(sampler=sampler)
    study.optimize(lambda t: t.suggest_float("x", 0, 10), n_trials=3)
    assert [t.params["x"] for t in study.trials] == pytest.approx([1.0, 9.0, 5.0])


def test_n_startup_trials_rejected():
    with pytest.raises(ValueError):
        InitDesignTPESampler(
            {"x": FloatDistribution(low=0, high=1)}, n_init=4, n_startup_trials=10
        )
