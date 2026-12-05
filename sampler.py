"""TPE with a configurable space-filling startup design."""

from __future__ import annotations

import hashlib
import json
import warnings

import numpy as np
import optuna
from optuna.distributions import (
    BaseDistribution,
    CategoricalDistribution,
    FloatDistribution,
    IntDistribution,
)
from optuna.trial import TrialState

from .init_designs import CustomDesign, InitDesign, available_designs, get_design
from .param_mapping import map_row

_CONFIG_KEY = "qmc_tpe:init_config"
_MISSING = object()


def _distribution_config(dist: BaseDistribution) -> dict:
    if isinstance(dist, FloatDistribution):
        return {
            "type": "float",
            "low": dist.low,
            "high": dist.high,
            "log": dist.log,
            "step": dist.step,
        }
    if isinstance(dist, IntDistribution):
        return {
            "type": "int",
            "low": dist.low,
            "high": dist.high,
            "log": dist.log,
            "step": dist.step,
        }
    if isinstance(dist, CategoricalDistribution):
        return {"type": "categorical", "choices": list(dist.choices)}
    raise TypeError(f"Unsupported distribution: {type(dist).__name__}")


def _design_config(design: InitDesign) -> dict:
    config = {"name": getattr(design, "name", type(design).__name__)}
    if isinstance(design, CustomDesign):
        points = design.points
        array = np.ascontiguousarray(np.asarray(points, dtype=np.float64))
        config["points_shape"] = list(array.shape)
        config["points_sha256"] = hashlib.sha256(array.tobytes()).hexdigest()
    return config


class InitDesignTPESampler(optuna.samplers.TPESampler):
    """TPE preceded by a space-filling startup design.

    Parameters
    ----------
    search_space
        Fixed dict of ``name -> Distribution`` used during the startup phase.
        Float, Int and Categorical distributions are supported.
    n_init
        Number of startup trials drawn from the design. Default 10, which
        matches Optuna's default number of random startup trials. For Sobol,
        8 or another power of two keeps the sequence balanced.
    design
        Registry name (see ``available_designs()``) or an object exposing
        ``generate(n, d, seed) -> ndarray (n, d)`` in [0, 1).
    design_seed
        Seed for the design. Independent of the TPE seed.
    **tpe_kwargs
        Passed to ``TPESampler``. ``n_startup_trials`` is forced to 0 because
        the startup phase is handled here.

    Notes
    -----
    * Works for single- and multi-objective studies, and under parallel workers
      on an RDB, since design rows are indexed by ``trial.number``, which the
      storage guarantees is unique.
    * A failed startup trial uses up its design row; it is not retried. Only
      COMPLETE and PRUNED trials count toward ``n_init``, so after failures the
      extra trials (trial number >= ``n_init``) sample random values until
      ``n_init`` trials have completed or been pruned. Then TPE takes over.
    * The startup search space must be static.
    """

    def __init__(
        self,
        search_space: dict[str, BaseDistribution],
        n_init: int = 10,
        design: str | InitDesign = "lhs",
        design_seed: int | None = 42,
        **tpe_kwargs,
    ):
        if tpe_kwargs.pop("n_startup_trials", 0) != 0:
            raise ValueError("n_startup_trials is controlled by n_init; do not set it.")
        super().__init__(n_startup_trials=0, **tpe_kwargs)

        if n_init < 1:
            raise ValueError("n_init must be >= 1.")

        self._space = dict(search_space)
        self._names = list(search_space)
        self._n_init = n_init
        self._design = get_design(design)
        self._builtin_design = isinstance(design, str)
        self._warned_no_storage = False
        self._warned_output_mismatch = False
        self._design_seed = design_seed
        self._points = np.asarray(
            self._design.generate(n_init, len(self._names), design_seed), dtype=float
        )

        if self._points.shape != (n_init, len(self._names)):
            raise ValueError(
                f"Design returned shape {self._points.shape}, "
                f"expected ({n_init}, {len(self._names)})."
            )
        if not np.isfinite(self._points).all():
            raise ValueError("Design output must contain only finite values.")
        if self._points.size and (
            self._points.min() < 0.0 or self._points.max() >= 1.0
        ):
            raise ValueError("Design output must lie in [0, 1).")

        # Quantized so tiny float noise does not change the fingerprint.
        quantized = np.round(self._points * 2**32).astype(np.int64)
        self._output_sha256 = hashlib.sha256(
            np.ascontiguousarray(quantized).tobytes()
        ).hexdigest()

    # -- config bookkeeping -------------------------------------------------

    def _config(self) -> str:
        return json.dumps(
            {
                "design": _design_config(self._design),
                "n_init": self._n_init,
                "design_output_sha256": self._output_sha256,
                "design_seed": self._design_seed,
                "params": self._names,
                "distributions": {
                    name: _distribution_config(self._space[name]) for name in self._names
                },
            },
            sort_keys=True,
        )

    def _check_config(self, study: optuna.Study) -> None:
        """Persist the startup config, and fail loudly if a worker disagrees."""
        storage = getattr(study, "_storage", None)
        study_id = getattr(study, "_study_id", None)
        if storage is None or study_id is None:
            if not self._warned_no_storage:
                self._warned_no_storage = True
                warnings.warn(
                    "qmc_tpe cannot read this study's storage, so it cannot check "
                    "that all workers use the same startup design.",
                    RuntimeWarning,
                    stacklevel=3,
                )
            return

        attrs = storage.get_study_system_attrs(study_id)
        stored_raw = attrs.get(_CONFIG_KEY)
        if stored_raw is None:
            storage.set_study_system_attr(study_id, _CONFIG_KEY, self._config())
            return

        stored = json.loads(stored_raw)
        current = json.loads(self._config())
        message = (
            "Startup design config differs from the one already stored in this "
            f"study.\n  stored: {stored_raw}\n  this worker: {self._config()}"
        )
        if isinstance(stored.get("design"), str):
            # This branch accepts configs written by v0.1.0, which stored fewer keys.
            same = (
                stored["design"] == current["design"]["name"]
                and stored.get("n_init", _MISSING) == current["n_init"]
                and stored.get("design_seed", _MISSING) == current["design_seed"]
                and stored.get("params", _MISSING) == current["params"]
            )
            if not same:
                raise ValueError(message)
            return
        fingerprint = "design_output_sha256"
        if fingerprint not in stored:
            # Config written before the output fingerprint was added.
            current.pop(fingerprint, None)
        if stored == current:
            return

        other_keys = {k for k in set(stored) | set(current) if stored.get(k) != current.get(k)}
        if other_keys != {fingerprint}:
            raise ValueError(message)
        if self._design_seed is None or not self._builtin_design:
            raise ValueError(
                message
                + "\nThe startup design produced different points on this worker. "
                "Common causes: design_seed is None for a design that uses "
                "randomness, a custom design that changed, or different "
                "numpy/scipy versions between workers. Pass an integer "
                "design_seed and use the same library versions on every worker."
            )
        if self._warned_output_mismatch:
            return
        self._warned_output_mismatch = True
        warnings.warn(
            "Startup design points differ from the ones stored in this study, "
            "probably because numpy or scipy versions differ between workers or "
            "since the study started. Startup rows may not match the original "
            "design.",
            RuntimeWarning,
            stacklevel=2,
        )

    # -- startup phase ------------------------------------------------------

    def _startup_finished(self, study: optuna.Study) -> bool:
        trials = study.get_trials(
            deepcopy=False, states=(TrialState.COMPLETE, TrialState.PRUNED)
        )
        return len(trials) >= self._n_init

    def infer_relative_search_space(self, study, trial):
        if not self._startup_finished(study) and trial.number < self._n_init:
            return self._space
        return super().infer_relative_search_space(study, trial)

    def sample_relative(self, study, trial, search_space):
        if not self._startup_finished(study):
            self._check_config(study)
            if trial.number < self._n_init:
                return map_row(self._points[trial.number], self._names, self._space)
            # Parallel overshoot: more workers than remaining design rows.
            return {}
        return super().sample_relative(study, trial, search_space)

    def sample_independent(self, study, trial, param_name, param_distribution):
        if not self._startup_finished(study):
            return self._random_sampler.sample_independent(
                study, trial, param_name, param_distribution
            )
        return super().sample_independent(
            study, trial, param_name, param_distribution
        )


__all__ = ["InitDesignTPESampler", "available_designs"]
