"""Space-filling designs on the unit hypercube [0, 1)^d.

Every design exposes ``generate(n, d, seed) -> ndarray of shape (n, d)``.
Values are in [0, 1). scipy is the only dependency.
"""

from __future__ import annotations

import warnings
from typing import Callable, Protocol

import numpy as np
from scipy.stats import qmc


class InitDesign(Protocol):
    """Protocol for startup designs."""

    def generate(self, n: int, d: int, seed: int | None) -> np.ndarray:
        ...


def _clip_unit(x: np.ndarray) -> np.ndarray:
    return np.clip(x, 0.0, np.nextafter(1.0, 0.0))


class RandomDesign:
    """Uniform random. Reproduces the default TPE startup."""

    name = "random"

    def generate(self, n, d, seed):
        return _clip_unit(np.random.default_rng(seed).random((n, d)))


class LatinHypercubeDesign:
    """Latin hypercube.

    ``optimization``: None, "random-cd" (centered discrepancy) or "lloyd".
    ``scramble=False`` gives the centered variant (points at stratum midpoints).
    """

    def __init__(self, scramble: bool = True, optimization: str | None = None):
        self.scramble = scramble
        self.optimization = optimization
        self.name = "lhs"
        if not scramble:
            self.name = "lhs_centered"
        elif optimization == "random-cd":
            self.name = "lhs_cd"
        elif optimization == "lloyd":
            self.name = "lhs_lloyd"

    def generate(self, n, d, seed):
        engine = qmc.LatinHypercube(
            d=d,
            scramble=self.scramble,
            optimization=self.optimization,
            seed=seed,
        )
        return _clip_unit(engine.random(n))


class SobolDesign:
    """Sobol' sequence. Balance properties hold for n = 2^m."""

    def __init__(self, scramble: bool = True):
        self.scramble = scramble
        self.name = "sobol" if scramble else "sobol_unscrambled"

    def generate(self, n, d, seed):
        if n > 0 and (n & (n - 1)) != 0:
            warnings.warn(
                f"Sobol' balance properties require n = 2^m; got n={n}.",
                stacklevel=2,
            )
        engine = qmc.Sobol(d=d, scramble=self.scramble, seed=seed)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            return _clip_unit(engine.random(n))


class HaltonDesign:
    """Halton sequence, scrambled by default (plain Halton correlates in high d)."""

    def __init__(self, scramble: bool = True):
        self.scramble = scramble
        self.name = "halton" if scramble else "halton_unscrambled"

    def generate(self, n, d, seed):
        engine = qmc.Halton(d=d, scramble=self.scramble, seed=seed)
        return _clip_unit(engine.random(n))


class PoissonDiskDesign:
    """Blue-noise / maximin spacing.

    The engine is run with ``fill_space()`` and the result is subsampled to n.
    Drawing the first n points instead would cluster them around the seed point.
    The radius is shrunk until at least n points fit; the shortfall (if the
    retry budget runs out) is filled at random.
    """

    name = "poisson_disk"

    def __init__(self, radius: float | None = None, max_retries: int = 6):
        self.radius = radius
        self.max_retries = max_retries

    def generate(self, n, d, seed):
        rng = np.random.default_rng(seed)
        radius = self.radius or 0.7 * (1.0 / n) ** (1.0 / d)
        pts = np.empty((0, d))
        for _ in range(self.max_retries):
            engine = qmc.PoissonDisk(d=d, radius=radius, seed=seed)
            pts = engine.fill_space()
            if len(pts) >= n:
                break
            radius *= 0.75
        if len(pts) >= n:
            pts = pts[rng.choice(len(pts), size=n, replace=False)]
        else:
            pts = np.vstack([pts, rng.random((n - len(pts), d))])
        return _clip_unit(pts[:n])


def _lattice_points(n: int, d: int, generator: int) -> np.ndarray:
    powers = np.empty(d, dtype=np.int64)
    powers[0] = 1
    for j in range(1, d):
        powers[j] = (powers[j - 1] * generator) % n
    return (np.arange(n)[:, None] * powers[None, :]) % n / n


def _van_der_corput(n: int, base: int) -> np.ndarray:
    out = np.zeros(n)
    for i in range(n):
        f, r, k = 1.0, 0.0, i + 1
        while k > 0:
            f /= base
            r += f * (k % base)
            k //= base
        out[i] = r
    return out


_PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61,
           67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113]


class HammersleyDesign:
    """Hammersley set: first axis is i/n, remaining axes are van der Corput."""

    name = "hammersley"

    def generate(self, n, d, seed):
        if d > len(_PRIMES):
            raise ValueError(f"Hammersley supports d <= {len(_PRIMES)}; got d={d}.")
        pts = np.empty((n, d))
        pts[:, 0] = (np.arange(n) + 0.5) / n
        for j in range(1, d):
            pts[:, j] = _van_der_corput(n, _PRIMES[j - 1])
        return _clip_unit(pts)


class R2Design:
    """Kronecker / R2 sequence: a generalised golden-ratio lattice."""

    name = "r2"

    def generate(self, n, d, seed):
        # phi_d solves x^(d+1) = x + 1
        phi = 2.0
        for _ in range(64):
            phi = (1.0 + phi) ** (1.0 / (d + 1))
        alpha = (1.0 / phi) ** np.arange(1, d + 1)
        offset = 0.5 if seed is None else np.random.default_rng(seed).random(d)
        idx = np.arange(1, n + 1)[:, None]
        return _clip_unit((offset + idx * alpha[None, :]) % 1.0)


class KorobovDesign:
    """Rank-1 lattice with a Korobov generator, randomly shifted."""

    name = "korobov"

    def __init__(self, generator: int | None = None):
        self.generator = generator

    def generate(self, n, d, seed):
        rng = np.random.default_rng(seed)
        a = self.generator
        if a is None:
            best, best_disc = 1, np.inf
            cands = [g for g in range(2, min(n, 200)) if np.gcd(g, n) == 1]
            for g in cands or [1]:
                pts = _lattice_points(n, d, g)
                disc = qmc.discrepancy(np.clip(pts, 0, 1 - 1e-12), method="CD")
                if disc < best_disc:
                    best, best_disc = g, disc
            a = best
        pts = _lattice_points(n, d, a)
        shift = rng.random(d)
        return _clip_unit((pts + shift[None, :]) % 1.0)


class GridDesign:
    """Full factorial grid. Only sensible for small d.

    n is rounded down to k^d with k = floor(n ** (1/d)); the shortfall is
    filled with random points so exactly n rows are returned.
    """

    name = "grid"

    def generate(self, n, d, seed):
        k = int(np.floor(n ** (1.0 / d)))
        if k < 2:
            raise ValueError(
                f"Grid needs n >= 2^d; got n={n}, d={d}. Use a QMC design instead."
            )
        axis = (np.arange(k) + 0.5) / k
        mesh = np.meshgrid(*([axis] * d), indexing="ij")
        pts = np.stack([m.ravel() for m in mesh], axis=1)
        if len(pts) < n:
            rng = np.random.default_rng(seed)
            pts = np.vstack([pts, rng.random((n - len(pts), d))])
        return _clip_unit(pts[:n])


class CustomDesign:
    """User-supplied points in [0, 1)^d, e.g. warm starts from a previous study."""

    name = "custom"

    def __init__(self, points: np.ndarray):
        self.points = np.asarray(points, dtype=float)
        if self.points.ndim != 2:
            raise ValueError("points must be 2-D with shape (n, d).")
        if not np.isfinite(self.points).all():
            raise ValueError("points must contain only finite values.")
        if self.points.min() < 0.0 or self.points.max() >= 1.0:
            raise ValueError("points must lie in [0, 1).")

    def generate(self, n, d, seed):
        if self.points.shape != (n, d):
            raise ValueError(
                f"custom design has shape {self.points.shape}, expected ({n}, {d})."
            )
        return self.points


_REGISTRY: dict[str, type[InitDesign] | Callable[[], InitDesign]] = {
    "random": RandomDesign,
    "lhs": LatinHypercubeDesign,
    "lhs_centered": lambda: LatinHypercubeDesign(scramble=False),
    "lhs_cd": lambda: LatinHypercubeDesign(optimization="random-cd"),
    "lhs_lloyd": lambda: LatinHypercubeDesign(optimization="lloyd"),
    "sobol": SobolDesign,
    "sobol_unscrambled": lambda: SobolDesign(scramble=False),
    "halton": HaltonDesign,
    "halton_unscrambled": lambda: HaltonDesign(scramble=False),
    "poisson_disk": PoissonDiskDesign,
    "hammersley": HammersleyDesign,
    "r2": R2Design,
    "korobov": KorobovDesign,
    "grid": GridDesign,
}


def get_design(name_or_design) -> InitDesign:
    """Resolve a registry name to a design instance; pass instances through."""
    if isinstance(name_or_design, str):
        try:
            return _REGISTRY[name_or_design]()
        except KeyError:
            raise ValueError(
                f"Unknown design '{name_or_design}'. "
                f"Available: {sorted(_REGISTRY)} or a custom InitDesign instance."
            ) from None
    if not hasattr(name_or_design, "generate"):
        raise TypeError("Design must be a registry name or expose generate(n, d, seed).")
    return name_or_design


def available_designs() -> list[str]:
    return sorted(_REGISTRY)
