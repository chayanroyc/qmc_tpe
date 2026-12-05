"""Tests for qmc_tpe. Run with: pytest -q tests_qmc_tpe.py"""

from __future__ import annotations

import json
import types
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


# Every design returns the right shape, stays in [0, 1), and (except for the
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


# Mapping: bounds, log, step, int and categorical.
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


# TPE takes over at exactly n_init completed trials, and the startup params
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


# Reproducibility.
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


# Parallel workers on an RDB: no design row is used twice.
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


def _v010_study(tmp_path, name, **overrides):
    def make():
        return InitDesignTPESampler(_FSPACE, n_init=4, design="lhs", design_seed=5)

    study, study2 = _two_samplers_same_study(tmp_path, name, make, make)
    old = {"design": "lhs", "n_init": 4, "design_seed": 5, "params": ["x"]}
    old.update(overrides)
    study._storage.set_study_system_attr(
        study._study_id, "qmc_tpe:init_config", json.dumps(old, sort_keys=True)
    )
    return study2


def test_v010_config_is_accepted(tmp_path):
    study2 = _v010_study(tmp_path, "v010-ok")
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        study2.optimize(lambda t: t.suggest_float("x", 0, 1), n_trials=1)
    assert not [w for w in caught if "differ" in str(w.message)]
    after = study2._storage.get_study_system_attrs(study2._study_id)
    assert json.loads(after["qmc_tpe:init_config"]) == {
        "design": "lhs",
        "n_init": 4,
        "design_seed": 5,
        "params": ["x"],
    }


@pytest.mark.parametrize(
    "override",
    [{"n_init": 8}, {"design": "sobol"}, {"design_seed": 2}, {"params": ["y"]}],
)
def test_v010_config_mismatch_is_rejected(tmp_path, override):
    study2 = _v010_study(tmp_path, "v010-bad", **override)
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


# Multi-objective.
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


# Custom design (warm starts).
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


# Failed startup trials use up their design row and are not retried.
def test_failed_startup_trial_extra_trials_sample_randomly(monkeypatch):
    space = {"x": FloatDistribution(low=0.0, high=1.0)}
    sampler = InitDesignTPESampler(space, n_init=4, design="lhs", design_seed=3)
    design_col = sampler._points[:, 0]

    calls = {"n": 0}
    real = sampler._random_sampler.sample_independent

    def spy(*args, **kwargs):
        calls["n"] += 1
        return real(*args, **kwargs)

    monkeypatch.setattr(sampler._random_sampler, "sample_independent", spy)

    counts = {}

    def obj(trial):
        x = trial.suggest_float("x", 0, 1)
        counts[trial.number] = calls["n"]
        if trial.number == 1:
            raise RuntimeError("boom")
        return x

    study = optuna.create_study(sampler=sampler)
    study.optimize(obj, n_trials=8, catch=(RuntimeError,))
    trials = study.trials

    assert trials[1].state == optuna.trial.TrialState.FAIL
    # Trial 4 is the first extra trial: it went through the random sampler.
    assert counts[4] == counts[3] + 1
    assert not np.isclose(design_col, trials[4].params["x"]).any()
    # At the start of trial 4 only 3 trials are COMPLETE, so it samples randomly.
    # Once it completes, startup is over and later trials use TPE.
    complete = [t for t in trials if t.state == optuna.trial.TrialState.COMPLETE]
    assert len(complete) >= 4
    assert sampler._startup_finished(study)
    # Later trials do not use the random sampler.
    for n in range(5, 8):
        assert counts[n] == counts[4]


# Design output fingerprint.
def _two_samplers_same_study(tmp_path, name, make_a, make_b):
    url = f"sqlite:///{tmp_path}/{name}.db"
    study = optuna.create_study(storage=url, study_name=name, sampler=make_a())
    study.optimize(lambda t: t.suggest_float("x", 0, 1), n_trials=1)
    study2 = optuna.load_study(storage=url, study_name=name, sampler=make_b())
    return study, study2


_FSPACE = {"x": FloatDistribution(low=0.0, high=1.0)}


def test_stochastic_design_with_no_seed_is_rejected(tmp_path):
    def make():
        return InitDesignTPESampler(_FSPACE, n_init=4, design="lhs", design_seed=None)

    _, study2 = _two_samplers_same_study(tmp_path, "noseed", make, make)
    with pytest.raises(ValueError, match="differs"):
        study2.optimize(lambda t: t.suggest_float("x", 0, 1), n_trials=1)


def test_deterministic_design_with_no_seed_is_accepted(tmp_path):
    def make():
        return InitDesignTPESampler(
            _FSPACE, n_init=4, design="hammersley", design_seed=None
        )

    _, study2 = _two_samplers_same_study(tmp_path, "hammersley", make, make)
    study2.optimize(lambda t: t.suggest_float("x", 0, 1), n_trials=1)


def test_custom_designs_with_same_name_are_told_apart(tmp_path):
    def make_class(value):
        class Same:
            name = "same"

            def generate(self, n, d, seed):
                return np.full((n, d), value)

        return Same

    A, B = make_class(0.25), make_class(0.75)

    def make_a():
        return InitDesignTPESampler(_FSPACE, n_init=2, design=A(), design_seed=1)

    def make_b():
        return InitDesignTPESampler(_FSPACE, n_init=2, design=B(), design_seed=1)

    _, study2 = _two_samplers_same_study(tmp_path, "same-name", make_a, make_b)
    with pytest.raises(ValueError, match="differs"):
        study2.optimize(lambda t: t.suggest_float("x", 0, 1), n_trials=1)


def test_config_without_output_fingerprint_is_accepted(tmp_path):
    def make():
        return InitDesignTPESampler(_FSPACE, n_init=4, design="lhs", design_seed=5)

    study, study2 = _two_samplers_same_study(tmp_path, "old-format", make, make)
    old = json.loads(make()._config())
    old.pop("design_output_sha256")
    study._storage.set_study_system_attr(
        study._study_id, "qmc_tpe:init_config", json.dumps(old, sort_keys=True)
    )
    study2.optimize(lambda t: t.suggest_float("x", 0, 1), n_trials=1)


def test_registry_design_with_seed_warns_on_output_mismatch(tmp_path):
    def make():
        return InitDesignTPESampler(_FSPACE, n_init=4, design="lhs", design_seed=5)

    study, study2 = _two_samplers_same_study(tmp_path, "warn-mismatch", make, make)
    stored = json.loads(
        study._storage.get_study_system_attrs(study._study_id)["qmc_tpe:init_config"]
    )
    stored["design_output_sha256"] = "0" * 64
    study._storage.set_study_system_attr(
        study._study_id, "qmc_tpe:init_config", json.dumps(stored, sort_keys=True)
    )
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        study2.optimize(lambda t: t.suggest_float("x", 0, 1), n_trials=2)
    msgs = [w for w in caught if "Startup design points differ" in str(w.message)]
    assert len(msgs) == 1
    assert issubclass(msgs[0].category, RuntimeWarning)


def test_matching_fingerprint_does_not_warn(tmp_path):
    def make():
        return InitDesignTPESampler(_FSPACE, n_init=4, design="lhs", design_seed=5)

    _, study2 = _two_samplers_same_study(tmp_path, "match-fp", make, make)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        study2.optimize(lambda t: t.suggest_float("x", 0, 1), n_trials=2)
    assert not [
        w
        for w in caught
        if issubclass(w.category, RuntimeWarning)
        and "Startup design points differ" in str(w.message)
    ]


def test_check_config_warns_once_without_storage():
    sampler = InitDesignTPESampler(_FSPACE, n_init=2, design="lhs", design_seed=1)
    stub = types.SimpleNamespace()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        sampler._check_config(stub)
        sampler._check_config(stub)
    runtime = [w for w in caught if issubclass(w.category, RuntimeWarning)]
    assert len(runtime) == 1


def test_default_n_init_is_10():
    sampler = InitDesignTPESampler(_FSPACE)
    assert sampler._n_init == 10
