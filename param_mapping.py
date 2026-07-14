"""Map unit-cube coordinates to Optuna parameter values."""

from __future__ import annotations

import numpy as np
from optuna.distributions import (
    BaseDistribution,
    CategoricalDistribution,
    FloatDistribution,
    IntDistribution,
)

_EPS = 1e-12


def _snap_to_step(value: float, low: float, step: float, high: float) -> float:
    k = round((value - low) / step)
    return float(min(low + k * step, high))


def map_unit(u: float, dist: BaseDistribution):
    """Map u in [0, 1) to a value of ``dist``."""
    u = float(min(max(u, 0.0), 1.0 - _EPS))

    if isinstance(dist, FloatDistribution):
        if dist.log:
            value = float(
                np.exp(np.log(dist.low) + u * (np.log(dist.high) - np.log(dist.low)))
            )
        else:
            value = dist.low + u * (dist.high - dist.low)
        if dist.step is not None:
            value = _snap_to_step(value, dist.low, dist.step, dist.high)
        return float(min(max(value, dist.low), dist.high))

    if isinstance(dist, IntDistribution):
        if dist.log:
            # Uniform over the log range, then round to the nearest legal integer.
            value = np.exp(
                np.log(dist.low) + u * (np.log(dist.high + 1.0) - np.log(dist.low))
            )
            return int(min(max(int(np.floor(value)), dist.low), dist.high))
        step = dist.step or 1
        n_levels = (dist.high - dist.low) // step + 1
        idx = min(int(u * n_levels), n_levels - 1)
        return int(dist.low + idx * step)

    if isinstance(dist, CategoricalDistribution):
        n = len(dist.choices)
        return dist.choices[min(int(u * n), n - 1)]

    raise TypeError(f"Unsupported distribution: {type(dist).__name__}")


def map_row(row: np.ndarray, names: list[str], space: dict[str, BaseDistribution]) -> dict:
    """Map one design row to a params dict."""
    return {name: map_unit(u, space[name]) for u, name in zip(row, names)}
