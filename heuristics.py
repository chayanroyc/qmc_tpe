"""How many startup trials? Coverage measured on the actual design matrix.

The coupon collector formula answers "how many *random* draws cover m of k
cells". A space-filling design is not a random draw, so the formula overstates
its needs. Here we bin the real design matrix and binary-search the smallest n
that reaches the coverage target. The closed forms are still reported, for
reference and as the random baseline.
"""

from __future__ import annotations

import math
import numbers
import warnings

import numpy as np
from optuna.distributions import (
    BaseDistribution,
    CategoricalDistribution,
    IntDistribution,
)

from .init_designs import get_design

_RANDOMISED = {
    "random",
    "lhs",
    "lhs_cd",
    "lhs_lloyd",
    "lhs_centered",
    "sobol",
    "halton",
    "poisson_disk",
    "korobov",
    "r2",
}


def effective_bins(dist: BaseDistribution, bins_per_axis: int) -> int:
    """Number of strata an axis actually has under the unit-cube mapping."""
    if isinstance(dist, CategoricalDistribution):
        return len(dist.choices)
    if isinstance(dist, IntDistribution):
        step = dist.step or 1
        n_levels = (dist.high - dist.low) // step + 1
        return int(min(bins_per_axis, n_levels))
    return int(bins_per_axis)


def coupon_collector_partial(k: int, m: int) -> float:
    """Expected random draws to occupy m of k cells: sum_{i=k-m+1}^{k} k / i."""
    if m > k:
        raise ValueError("m must be <= k.")
    return float(sum(k / i for i in range(k - m + 1, k + 1)))


def _cells(points: np.ndarray, bins: list[int]) -> int:
    """Number of distinct joint cells occupied by the design points."""
    idx = np.empty(points.shape, dtype=np.int64)
    for j, b in enumerate(bins):
        idx[:, j] = np.minimum((points[:, j] * b).astype(np.int64), b - 1)
    flat = np.zeros(len(points), dtype=np.int64)
    for j, b in enumerate(bins):
        flat = flat * b + idx[:, j]
    return int(np.unique(flat).size)


def _coverage(design, n, d_full, cols, bins, seeds) -> float:
    """Mean fraction of joint cells occupied by an n-point design."""
    k = int(np.prod(bins))
    fracs = []
    for s in seeds:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            pts = design.generate(n, d_full, s)
        fracs.append(_cells(pts[:, cols], bins) / k)
    return float(np.mean(fracs))


def suggest_n_init(
    search_space: dict[str, BaseDistribution],
    design: str = "sobol",
    dominant_params: list[str] | None = None,
    bins_per_axis: int = 3,
    coverage: float = 0.8,
    gamma: float | None = None,
    min_good_trials: int | None = None,
    n_seeds: int = 5,
    n_max: int = 4096,
    base_seed: int = 0,
    n_trials: int | None = None,
    max_startup_fraction: float = 0.5,
    startup_fraction: float | None = None,
    min_startup: int = 10,
) -> dict:
    """Size the startup phase for a given design.

    Parameters
    ----------
    search_space
        The full startup search space (all params, in sampler order).
    design
        Registry name, or an object with ``generate(n, d, seed)``.
    dominant_params
        Names of the parameters that actually drive the objective. Coverage is
        measured on these only. Defaults to all of them, which grows
        quickly with dimension.
    bins_per_axis
        Strata per continuous axis. 3 (low/mid/high) follows the Kaggle notebook
        "TPE - How Many Startup Trials Are Enough?"
        (https://www.kaggle.com/code/jerrytang88/tpe-how-many-startup-trials-are-enough).
        Categoricals use their cardinality; small ints use their level count.
    coverage
        Target fraction of joint cells to occupy. 1.0 means full coverage.
    gamma
        Deprecated for sizing. TPE's quantile for the good/bad split. It only
        sets the info field ``n_kde_floor`` and does not affect ``n_init``.
        ``None`` means 0.1. Passing any value, even 0.1, warns. Must be in (0, 1].
    min_good_trials
        Deprecated for sizing. Good-side points assumed for l(x). It only sets
        ``n_kde_floor = ceil(min_good_trials / gamma)``. Default 10 when not
        passed.
    n_seeds
        Design realisations averaged per candidate n (1 for deterministic designs).
    n_max
        Upper bound of the search.
    n_trials
        Total number of trials you plan to run. When set, ``n_init`` is capped
        at ``floor(max_startup_fraction * n_trials)`` (at least 1). For Sobol
        designs the capped value is rounded down to a power of two. A warning
        is raised when the cap applies. ``None`` means no cap.
    max_startup_fraction
        Largest share of ``n_trials`` used for startup, in (0, 1]. The default
        0.5 is a project default, not a value from a paper. It keeps at least
        half the budget for TPE.
    startup_fraction
        Opt-in share of ``n_trials`` to use for startup, in (0, 1] and at most
        ``max_startup_fraction``. Needs ``n_trials``. The rule becomes
        ``max(min_startup, floor(startup_fraction * n_trials))``. The benchmark
        only tested a 200-trial budget, so no fraction value is backed by
        measurements. Large values (for example 0.05 of 1000 trials = 50) were
        worse in that benchmark.
    min_startup
        Number of startup trials used by default. 10 is Optuna's default number
        of random startup trials. It applies before Sobol rounding, so the
        default 10 gives 8 for Sobol.

    Returns
    -------
    dict with n_init and the components behind it. ``n_init_source`` is
    ``"default"`` or ``"fraction"``. ``n_design``, ``n_random_closed_form``,
    ``n_doe_10d`` and ``n_kde_floor`` are info only. ``n_design`` is ``None``
    when the joint cell count exceeds 10**5. ``n_init_uncapped`` is the
    value before the budget cap, ``budget_cap`` is the cap (``None`` without
    ``n_trials``) and ``capped`` says whether the cap lowered ``n_init``.
    """
    names = list(search_space)
    dominant = list(dominant_params) if dominant_params else names
    missing = set(dominant) - set(names)
    if missing:
        raise ValueError(f"dominant_params not in search_space: {sorted(missing)}")
    if not 0.0 < coverage <= 1.0:
        raise ValueError("coverage must be in (0, 1].")
    if n_trials is not None and (
        isinstance(n_trials, bool)
        or not isinstance(n_trials, numbers.Integral)
        or n_trials < 1
    ):
        raise ValueError("n_trials must be a positive integer.")
    if not 0.0 < max_startup_fraction <= 1.0:
        raise ValueError("max_startup_fraction must be in (0, 1].")
    if (
        isinstance(min_startup, bool)
        or not isinstance(min_startup, numbers.Integral)
        or min_startup < 1
    ):
        raise ValueError("min_startup must be a positive integer.")
    if startup_fraction is not None:
        if n_trials is None:
            raise ValueError("startup_fraction requires n_trials.")
        if not 0.0 < startup_fraction <= 1.0:
            raise ValueError("startup_fraction must be in (0, 1].")
        if startup_fraction > max_startup_fraction:
            raise ValueError("startup_fraction must be <= max_startup_fraction.")
    if gamma is not None and not 0.0 < gamma <= 1.0:
        raise ValueError("gamma must be in (0, 1].")
    if min_good_trials is not None and min_good_trials < 1:
        raise ValueError("min_good_trials must be >= 1.")
    if gamma is not None or min_good_trials is not None:
        warnings.warn(
            "gamma and min_good_trials no longer affect n_init; they only set "
            "n_kde_floor and will be removed in a future release.",
            DeprecationWarning,
            stacklevel=2,
        )
    if gamma is None:
        gamma = 0.1
    if min_good_trials is None:
        min_good_trials = 10

    cols = [names.index(p) for p in dominant]
    bins = [effective_bins(search_space[p], bins_per_axis) for p in dominant]
    k = int(np.prod(bins))
    m = max(1, math.ceil(coverage * k))
    d_eff = len(dominant)

    dsg = get_design(design)
    dsg_name = getattr(dsg, "name", type(dsg).__name__)
    is_sobol = dsg_name.startswith("sobol")

    n_design = None
    if k > 100_000:
        warnings.warn(
            f"{k} joint cells over {d_eff} dominant params. Coverage was skipped "
            "(n_design is None); restrict dominant_params or lower bins_per_axis "
            "to measure it.",
            stacklevel=2,
        )
    else:
        seeds = (
            [base_seed + i for i in range(n_seeds)]
            if dsg_name in _RANDOMISED
            else [base_seed]
        )
        target = m / k

        # Coverage is monotone in n in expectation, so bisect.
        hi = min(max(8, k), n_max)
        while _coverage(dsg, hi, len(names), cols, bins, seeds) < target and hi < n_max:
            hi = min(hi * 2, n_max)

        reached = _coverage(dsg, hi, len(names), cols, bins, seeds)
        if reached < target:
            warnings.warn(
                f"{dsg_name} reached only {reached:.1%} coverage at n_max={n_max}.",
                stacklevel=2,
            )
            n_design = n_max
        else:
            lo = 1
            while lo < hi:
                mid = (lo + hi) // 2
                if _coverage(dsg, mid, len(names), cols, bins, seeds) >= target:
                    hi = mid
                else:
                    lo = mid + 1
            n_design = lo

    n_random = coupon_collector_partial(k, m)
    n_doe = 10 * d_eff  # 10d rule of thumb; see Loeppky, Sacks & Welch (2009)
    n_kde = math.ceil(min_good_trials / gamma)

    n_init = min_startup
    source = "default"
    if startup_fraction is not None:
        n_init = max(min_startup, math.floor(startup_fraction * n_trials + 1e-9))
        source = "fraction"
    n_init = int(n_init)

    cap = None
    if n_trials is not None:
        cap = max(1, math.floor(max_startup_fraction * n_trials + 1e-9))
    n_init_pre = n_init
    if cap is not None and n_init > cap:
        n_init = cap
    if is_sobol:
        n_init = 1 << (n_init.bit_length() - 1)  # largest power of 2 <= n_init

    # n_init_uncapped: the value the rule gives before the budget cap.
    n_init_uncapped = (
        1 << (n_init_pre.bit_length() - 1) if is_sobol else n_init_pre
    )
    capped = n_init < n_init_uncapped
    if capped:
        msg = (
            f"Startup budget: n_init={n_init_uncapped} exceeds "
            f"max_startup_fraction={max_startup_fraction:g} of "
            f"n_trials={n_trials}; using n_init={n_init}."
        )
        if n_init < min_startup:
            msg += " n_init is below min_startup because of the budget cap."
        warnings.warn(msg, stacklevel=2)

    return {
        "n_init": int(n_init),
        "n_init_uncapped": int(n_init_uncapped),
        "budget_cap": None if cap is None else int(cap),
        "capped": capped,
        "n_init_source": source,
        "n_design": None if n_design is None else int(n_design),
        "n_random_closed_form": round(n_random, 1),
        "n_doe_10d": int(n_doe),
        "n_kde_floor": int(n_kde),
        "design": dsg_name,
        "dominant_params": dominant,
        "bins": dict(zip(dominant, bins)),
        "k_cells": k,
        "cells_targeted": m,
        "coverage": coverage,
    }
