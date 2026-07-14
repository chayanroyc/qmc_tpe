# qmc_tpe

[![Tests](https://github.com/chayanroyc/qmc_tpe/actions/workflows/tests.yml/badge.svg)](https://github.com/chayanroyc/qmc_tpe/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Cite](https://img.shields.io/badge/cite-CITATION.cff-blue.svg)](CITATION.cff)

TPE with a swappable space-filling startup design. scipy is the only dependency
beyond optuna and numpy.

## Why this exists

Optuna's default TPE draws its startup trials uniformly at random. That works,
but a space-filling design (Sobol, LHS, Halton, ...) covers the parameter space
much more evenly with fewer points. This means TPE's Bayesian phase starts with
a better picture of the landscape, which matters most when trials are expensive.

`InitDesignTPESampler` is a drop-in replacement for `TPESampler` that runs a
configurable space-filling startup, then hands off to standard TPE.

## Usage

```python
from optuna.distributions import FloatDistribution, IntDistribution, CategoricalDistribution
from qmc_tpe import InitDesignTPESampler, available_designs

space = {
    "sf_dust":  FloatDistribution(low=0.1, high=10.0, log=True),
    "sf_bc":    FloatDistribution(low=0.1, high=10.0, log=True),
    "n_layers": IntDistribution(low=1, high=6),
    "scheme":   CategoricalDistribution(choices=["gocart", "afwa", "shao"]),
}

sampler = InitDesignTPESampler(
    space,
    n_init=128,             # startup trials drawn from the design
    design="sobol",         # or an InitDesign instance
    design_seed=42,
    seed=0,                 # TPE seed
    multivariate=True,      # any other TPESampler kwarg
)

study = optuna.create_study(sampler=sampler, storage=PG_URL, study_name="inv")
study.optimize(objective, n_trials=400, n_jobs=8)
```

### InitDesignTPESampler parameters

| parameter | type | default | meaning |
|---|---|---|---|
| `search_space` | `dict[str, Distribution]` | required | The full parameter space. Must be fixed (no dynamic params). Every trial during startup is drawn from this space. |
| `n_init` | `int` | 100 | How many trials to draw from the design before TPE takes over. Larger = better initial coverage, but delays Bayesian optimization. Use `suggest_n_init()` to pick a principled value. |
| `design` | `str` or `InitDesign` | `"lhs"` | Which space-filling design to use. Pass a registry name (see `available_designs()`) or a custom object with a `generate(n, d, seed)` method. |
| `design_seed` | `int` or `None` | 42 | Seed for the design generator. Independent of the TPE seed, so you can vary the design layout without changing TPE's Bayesian behavior. |
| `**tpe_kwargs` | | | Anything else is forwarded to `optuna.samplers.TPESampler` (e.g. `seed`, `multivariate`, `n_ei_candidates`). Do not pass `n_startup_trials` -- it is forced to 0 because `n_init` replaces it. |

`available_designs()` lists the registry.

## Designs

A design generates `n` points in `d` dimensions, all in the unit cube [0, 1).
These are then mapped to your actual parameter ranges (see Parameter mapping
below). The key property is **low discrepancy**: the points fill the space
more evenly than random sampling.

Mean centered discrepancy over 5 seeds, n=64, d=4 (lower is better; random ~0.018):

| name | CD | notes |
|---|---|---|
| `sobol` | 0.00105 | Owen-scrambled. Best default. Balance properties need n = 2^m |
| `lhs_cd` | 0.00106 | LHS with random-cd optimisation. Slow for large n |
| `korobov` | 0.00121 | rank-1 lattice, generator picked by discrepancy search |
| `sobol_unscrambled` | 0.00124 | deterministic |
| `halton` | 0.00178 | scrambled |
| `hammersley` | 0.00182 | first axis is i/n, so n must be fixed in advance |
| `lhs` | 0.00373 | plain scrambled LHS |
| `lhs_centered` | 0.00393 | points at stratum midpoints |
| `lhs_lloyd` | 0.00506 | Lloyd relaxation, targets spacing not discrepancy |
| `r2` | 0.00553 | golden-ratio lattice, cheap and extensible |
| `poisson_disk` | 0.018 | optimises maximin spacing, not discrepancy |
| `grid` | 0.018 | full factorial, only sensible when n = k^d and d <= 4 |
| `random` | 0.018 | default TPE startup, baseline |
| `custom` | - | user-supplied (n, d) array in [0, 1); use for warm starts |

Recommendation: `sobol` with n_init a power of 2. Use `lhs_cd` if you want an
LHS guarantee (one point per stratum per axis) with good discrepancy.

## Parameter mapping

Design points live in [0, 1). Each coordinate is mapped to a parameter value:

- **FloatDistribution**: linear interpolation from `low` to `high`. If `log=True`,
  interpolation is in log-space (so the midpoint u=0.5 maps to the geometric
  mean of `low` and `high`). If `step` is set, the result is snapped to the
  nearest legal value.
- **IntDistribution**: the [0, 1) interval is divided into equal-width strata,
  one per legal integer value. `log` and `step` are respected. For example,
  `IntDistribution(1, 4)` splits [0, 1) into 4 equal bins mapping to 1, 2, 3, 4.
- **CategoricalDistribution**: the [0, 1) interval is divided into equal strata,
  one per category. This means a QMC design covers categories evenly by
  construction, unlike random startup which can over/under-sample categories.

## Sizing the startup phase

How many startup trials do you need? Too few and TPE starts with gaps in its
picture of the landscape. Too many and you waste budget on pure exploration
when TPE could already be exploiting good regions.

`suggest_n_init()` answers this by combining three independent estimates:

```python
from qmc_tpe import suggest_n_init

result = suggest_n_init(
    space,
    design="sobol",
    dominant_params=["sf_dust", "sf_bc", "sf_oc"],
    bins_per_axis=3,
    coverage=1.0,
    gamma=0.1,
    min_good_trials=10,
)
```

### Input parameters

| parameter | type | default | meaning |
|---|---|---|---|
| `search_space` | `dict[str, Distribution]` | required | The full parameter space (same dict you pass to the sampler). |
| `design` | `str` | `"sobol"` | Which design to measure coverage for. Different designs fill space at different rates, so the answer depends on the design. |
| `dominant_params` | `list[str]` or `None` | all params | The parameters that actually drive your objective. Coverage is measured over combinations of these only. You typically know which 2-5 params matter most; listing all of them makes the combinatorics blow up (3^10 = 59049 cells). |
| `bins_per_axis` | `int` | 3 | How finely to bin each continuous axis when measuring coverage. 3 means low/mid/high. Higher values demand more trials. Categoricals and small integers use their natural level count instead. |
| `coverage` | `float` | 0.8 | Fraction of the joint cells you want occupied. 1.0 = every combination of low/mid/high has at least one trial. 0.8 = 80% of combinations are covered. Lower values need fewer trials. |
| `gamma` | `float` | 0.1 | TPE's quantile split. The top `gamma` fraction of trials are "good" and used to fit the density l(x). Optuna's default is 0.1. This parameter feeds into the KDE floor calculation. |
| `min_good_trials` | `int` | 10 | Minimum number of "good" trials needed for TPE's density estimate l(x) to be meaningful. With `gamma=0.1`, you need at least `min_good_trials / gamma` total trials before the KDE has enough data. |
| `n_seeds` | `int` | 5 | How many random seeds to average over when measuring design coverage (1 for deterministic designs). |
| `n_max` | `int` | 4096 | Upper bound on the binary search. If coverage can't be reached within this, a warning is raised. |

### Interpreting the output

```python
{
    "n_init": 2048,               # <-- use this value
    "n_design": 1109,             # coverage requirement
    "n_random_closed_form": 1475.6, # random baseline
    "n_doe_10d": 50,              # classical sanity check
    "n_kde_floor": 1000,          # TPE readiness floor
    "design": "sobol",
    "dominant_params": ["alpha_ea", "alpha_kj", "alpha_row", "alpha_off", "f_abs"],
    "bins": {"alpha_ea": 3, "alpha_kj": 3, ...},
    "k_cells": 243,
    "cells_targeted": 243,
    "coverage": 1.0,
}
```

**The bottom section** describes what you asked for: 5 dominant params, 3 bins
each, producing `3^5 = 243` joint cells, with `coverage=1.0` targeting all 243.

**The middle section** gives three independent estimates of how many trials you
need, each answering a different question:

| field | what it answers |
|---|---|
| `n_design` | "How many points from this design until the coverage target is met?" Measured by actually generating the design and counting occupied cells, not a formula. |
| `n_random_closed_form` | "How many *random* draws would it take?" This is the coupon collector expected value -- the classical answer if you weren't using a space-filling design. Reported as a baseline to show how much the design saves. |
| `n_kde_floor` | "How many total trials does TPE need before its density estimate is usable?" Computed as `ceil(min_good_trials / gamma)`. With defaults (10 good points, gamma=0.1), this is 100. There's no point starting TPE if it doesn't have enough data to fit l(x). |
| `n_doe_10d` | "What does the classical 10-points-per-dimension rule say?" (Loeppky, Sacks & Welch 2009.) Just a sanity cross-check, not used in the final answer. |

**The top line** is the recommendation:

    n_init = max(n_design, n_kde_floor)

rounded up to the next power of 2 if the design is Sobol (for its balance
properties). This rounding can be costly -- e.g. 1109 jumps to 2048. If the
jump is too large, consider:

- Lowering `coverage` (e.g. 0.9 instead of 1.0) to reduce `n_design`
- Using `lhs_cd` instead of `sobol` to avoid the power-of-2 rounding
- Reducing `dominant_params` to the 2-3 that matter most

### Coverage comparison

n needed for full coverage of 27 cells (3 dominant params, 3 bins):

| design | n |
|---|---|
| `hammersley` | 35 |
| `lhs_cd` | 75 |
| `sobol` | 76 |
| `halton` | 81 |
| `lhs` | 108 |
| `poisson_disk` | 164 |
| `random` | 166 (closed form: 105 expected, 166 to be at the median) |

### Caveats on the heuristic

- `dominant_params` is your guess. Coverage over all d params is hopeless past
  d ~ 5, and the function warns above 10^5 joint cells
- the coupon collector formula sizes *random* draws. Applying it to a QMC startup
  overstates the cost by roughly 2x at full coverage, which is the point of using
  the simulation instead
- the KDE floor often dominates: with gamma = 0.1 and 10 good points required, no
  startup below 100 trials gives TPE a usable l(x)

## Caveats

- The startup search space is fixed at construction and must be static
- Design rows are indexed by `trial.number`, so parallel workers never duplicate a
  row, but a FAILed startup trial consumes its row permanently
- The design name, n_init, seed and parameter list are written to study system attrs;
  a worker attaching with a different config raises ValueError
- Multi-objective works unchanged (TPESampler handles it natively)
- `poisson_disk` runs `fill_space()` then subsamples; cost grows quickly with n and d

## Citation

If you use `qmc_tpe` in research or published work, please cite the software
using the metadata in [`CITATION.cff`](CITATION.cff). GitHub also provides a
**Cite this repository** menu with ready-to-copy citation formats.

Author: Chayan Roychoudhury
([ORCID 0000-0001-5008-5522](https://orcid.org/0000-0001-5008-5522)).

## Tests

```
pytest -q tests_qmc_tpe.py tests_heuristics.py
```

57 tests across `tests_qmc_tpe.py` and `tests_heuristics.py`: shape and bounds per design, discrepancy vs random, maximin for poisson,
mapping for float/int/categorical incl. log and step, exact TPE takeover at n_init,
pruned trials counting toward startup, seed reproducibility, parallel SQLite with no
duplicated rows, config-mismatch rejection, multi-objective, custom warm starts.
