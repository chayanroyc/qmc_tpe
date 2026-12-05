# qmc_tpe

[![Tests](https://github.com/chayanroyc/qmc_tpe/actions/workflows/tests.yml/badge.svg)](https://github.com/chayanroyc/qmc_tpe/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Cite](https://img.shields.io/badge/cite-CITATION.cff-blue.svg)](CITATION.cff)

`qmc_tpe` adds a space-filling startup phase to Optuna's tree-structured
Parzen estimator (TPE) sampler. It can use quasi-Monte Carlo (QMC) methods such
as Sobol and Halton, Latin hypercube sampling, random points, or a custom
design. It then hands the study to standard TPE.

It suits studies with expensive trials, a fixed search space, and mixed
parameter types. Early trials then cover the space more evenly than
independent random draws.

## Installation

Install from the main branch:

```bash
python -m pip install "qmc-tpe @ git+https://github.com/chayanroyc/qmc_tpe.git"
```

`qmc_tpe` requires Python 3.9 or later, Optuna, NumPy, and SciPy.

## Quick start

```python
import math

import optuna
from optuna.distributions import (
    CategoricalDistribution,
    FloatDistribution,
    IntDistribution,
)

from qmc_tpe import InitDesignTPESampler

space = {
    "learning_rate": FloatDistribution(1e-4, 1e-1, log=True),
    "depth": IntDistribution(2, 10),
    "booster": CategoricalDistribution(["gbtree", "dart"]),
}

sampler = InitDesignTPESampler(
    space,
    n_init=8,
    design="sobol",
    design_seed=42,
    seed=42,
)
study = optuna.create_study(direction="minimize", sampler=sampler)


def objective(trial):
    learning_rate = trial.suggest_float("learning_rate", 1e-4, 1e-1, log=True)
    depth = trial.suggest_int("depth", 2, 10)
    booster = trial.suggest_categorical("booster", ["gbtree", "dart"])
    # Demonstration objective: replace this with model training and evaluation.
    return (math.log10(learning_rate) + 2) ** 2 + 0.01 * (depth - 6) ** 2 + (
        0.005 if booster == "dart" else 0.0
    )


study.optimize(objective, n_trials=200)
```

> [!IMPORTANT]
> Pass the full, fixed startup search space to the sampler. During the startup
> phase, request the same parameter names and distributions in the objective.

## How it works

```text
space-filling design -> n_init startup observations -> Optuna TPE
```

The design generates points in `[0, 1)^d`, one coordinate per parameter.
Parameter mapping converts each coordinate to an Optuna value. TPE takes over
after `n_init` complete or pruned trials.

## When to use it

Prefer another sampler in these cases:

- The space changes during the study, or trials are very cheap. Use standard
  `TPESampler`.
- You want the whole study to use QMC. Use Optuna's `QMCSampler`.

> [!TIP]
> For Sobol designs, choose `n_init` as a power of two, such as 8 or 16.
> This preserves the sequence's balance properties.

## Sampler configuration

### InitDesignTPESampler parameters

| parameter | type | default | meaning |
|---|---|---|---|
| `search_space` | `dict[str, Distribution]` | required | The full parameter space. It must stay fixed. Every startup trial draws from this space. |
| `n_init` | `int` | 10 | The number of trials from the design before TPE takes over. 10 matches Optuna's default random startup. In the benchmark, 8 to 16 matched the default and 32 or more was worse. For Sobol use a power of two such as 8. See `suggest_n_init()`. |
| `design` | `str` or `InitDesign` | `"lhs"` | The space-filling design. Pass a registry name from `available_designs()` or a custom object with a `generate(n, d, seed)` method. |
| `design_seed` | `int` or `None` | 42 | The design-generator seed. It is separate from the TPE seed, so you can change the design layout without changing TPE's Bayesian behavior. With `None`, designs that use randomness (random, lhs variants, scrambled sobol and halton, poisson_disk, korobov, grid fill-in) give different points in each process, so resuming a study or running parallel workers raises an error during startup. Pass an integer. |
| `**tpe_kwargs` | | | Other arguments pass to `optuna.samplers.TPESampler`, such as `seed`, `multivariate`, and `n_ei_candidates`. Do not pass `n_startup_trials`; `n_init` replaces it. |

`available_designs()` lists the registry.

## Available designs

A design generates `n` points in `d` dimensions in the unit cube `[0, 1)`.
Parameter mapping then converts them to your parameter ranges. The table uses
centered discrepancy (CD), a measure of space coverage. Lower CD means more
even coverage. It does not guarantee a better optimization result.

Mean CD over 5 seeds, `n=64`, `d=4` (lower is better; random is about
`0.018`):

| name | CD | notes |
|---|---|---|
| `sobol` | 0.00105 | Uses Owen scrambling. It has the lowest listed centered discrepancy. Its balance properties require n = 2^m. |
| `lhs_cd` | 0.00106 | Uses LHS with random-cd optimization. It can be slow for large n. |
| `korobov` | 0.00121 | Uses a rank-1 lattice. A discrepancy search selects the generator. |
| `sobol_unscrambled` | 0.00124 | Produces the same points without scrambling. |
| `halton` | 0.00178 | Scrambles the Halton sequence to reduce correlations. |
| `hammersley` | 0.00182 | Uses `(i + 0.5) / n` for the first axis. Choose n before generating points. |
| `lhs` | 0.00373 | Uses plain scrambled LHS. |
| `lhs_centered` | 0.00393 | Places LHS points at stratum midpoints. |
| `halton_unscrambled` | 0.00427 | Produces the same Halton points without scrambling. |
| `lhs_lloyd` | 0.00506 | Uses Lloyd relaxation to improve spacing instead of discrepancy. |
| `r2` | 0.00553 | Uses an extensible golden-ratio lattice with low generation cost. |
| `poisson_disk` | 0.018 | Optimizes maximin spacing instead of discrepancy. |
| `grid` | 0.018 | Uses a full factorial grid. It is practical only when n = k^d and d <= 4. |
| `random` | 0.018 | Matches the default TPE startup and provides a baseline. |
| `CustomDesign(points)` | - | A class, not an `available_designs()` registry name. It accepts a user-supplied `(n, d)` array in `[0, 1)` for warm starts. |

Terms used in the notes:

- Owen scrambling randomizes the digits of a Sobol sequence while keeping its
  space-filling structure.
- Latin hypercube sampling (LHS) divides each axis into equal strata and uses
  each stratum once.
- Random-cd tries random coordinate permutations and keeps changes that lower
  centered discrepancy.
- A rank-1 lattice creates points from multiples of one generator vector, with
  coordinates wrapped into `[0, 1)`.
- A maximin design tries to increase the smallest distance between any two
  points.

## Parameter mapping

Design points use coordinates in `[0, 1)`. The sampler maps each coordinate to
a parameter value:

- `FloatDistribution`: Linear interpolation runs from `low` to `high`. If
  `log=True`, interpolation runs in log-space. The midpoint `u=0.5` then maps
  to the geometric mean of `low` and `high`. If `step` is set, the sampler
  snaps the result to the nearest legal value.
- `IntDistribution`: The sampler divides `[0, 1)` into equal-width strata,
  one for each legal integer value. It respects `log` and `step`. For example,
  `IntDistribution(1, 4)` divides `[0, 1)` into four equal bins that map to
  1, 2, 3, and 4.
- `CategoricalDistribution`: The sampler divides `[0, 1)` into equal strata,
  one for each category. Unit-interval stratification can improve category
  balance, but exact counts depend on the design, prefix length, and number of
  categories. Random startup can over-sample or under-sample a category.

## Choosing the startup size

Recommendation: start small. Use about 10 startup trials, as Optuna does, and
8 for Sobol. In the benchmark (60 tasks, 200 trials, 20 seeds), startup sizes
of 8 to 16 matched Optuna's default TPE within noise. Sizes of 32 and 64 were
clearly worse and needed 40 to 80% more trials to reach the same result. See
[`benchmarks/results/summary.md`](benchmarks/results/summary.md) and
[`benchmarks/results/speed.md`](benchmarks/results/speed.md).

`suggest_n_init()` returns this small start by default:

```python
from qmc_tpe import suggest_n_init

result = suggest_n_init(
    space,
    design="sobol",
    dominant_params=["learning_rate", "depth", "booster"],
    bins_per_axis=3,
    coverage=1.0,
    n_seeds=5,
    base_seed=0,
)
```

If you set a trial budget, `startup_fraction` is an opt-in way to scale the
start with it:

```python
suggest_n_init(space, design="lhs", n_trials=1000, startup_fraction=0.05)
```

This gives `max(min_startup, floor(startup_fraction * n_trials))`. The
benchmark tested only a 200-trial budget, so no fraction value is backed by
measurements. Large starts (for example 0.05 of 1000 trials = 50) were worse
in that benchmark.

The coverage numbers (`n_design` and the coverage comparison below) are for
reference. Use them if you want more exploration than the default and accept
the cost shown by the benchmark.

### Input parameters

| parameter | type | default | meaning |
|---|---|---|---|
| `search_space` | `dict[str, Distribution]` | required | The full parameter space. Pass the same dictionary that you pass to the sampler. |
| `design` | `str` | `"sobol"` | The design used to measure coverage. Designs fill space at different rates, so the result depends on the design. |
| `dominant_params` | `list[str]` or `None` | all params | The parameters that drive the objective. The function measures coverage over their combinations only. Listing all parameters can make the number of combinations grow quickly (`3^10 = 59049` cells). |
| `bins_per_axis` | `int` | 3 | The number of bins for each continuous axis. `3` means low, middle, and high (see References). Higher values need more trials. Categorical parameters and small integers use their natural number of levels. |
| `coverage` | `float` | 0.8 | The fraction of joint cells to occupy. `1.0` targets every low/middle/high combination. `0.8` targets 80% of combinations. Lower values need fewer trials. |
| `gamma` | `float` or `None` | `None` (0.1) | Deprecated. Info only: it sets `n_kde_floor` and does not affect `n_init`. Passing any value, even the old default, raises a `DeprecationWarning`. |
| `min_good_trials` | `int` or `None` | `None` (10) | Deprecated. Info only: it sets `n_kde_floor = ceil(min_good_trials / gamma)` and does not affect `n_init`. Passing any value, even the old default, raises a `DeprecationWarning`. |
| `n_seeds` | `int` | 5 | The number of random seeds to average when measuring design coverage. Deterministic designs use `1`. |
| `base_seed` | `int` | 0 | The first seed used to measure design coverage. The function uses consecutive seeds from this value. |
| `n_max` | `int` | 4096 | The upper bound for the binary search. The function raises a warning if it cannot reach coverage within this bound. |
| `n_trials` | `int` or `None` | `None` | The total number of trials you plan to run. When set, `n_init` is capped at `max(1, floor(max_startup_fraction * n_trials))` (Sobol rounds the cap down to a power of two), and the function warns. |
| `max_startup_fraction` | `float` | 0.5 | The largest share of `n_trials` used for startup. This is a project default, not a value from a paper. It keeps at least half the budget for TPE. |
| `startup_fraction` | `float` or `None` | `None` | Opt-in share of `n_trials` for startup, in (0, 1] and at most `max_startup_fraction`. It needs `n_trials`. Untested beyond a 200-trial budget. |
| `min_startup` | `int` | 10 | The default `n_init` (Optuna's default random startup count). It applies before Sobol rounding, so Sobol gets 8. |

### Interpreting the output

```python
{
    "n_init": 8,
    "n_init_uncapped": 8,
    "budget_cap": None,
    "capped": False,
    "n_init_source": "default",
    "n_design": 70,
    "n_random_closed_form": 62.9,
    "n_doe_10d": 30,
    "n_kde_floor": 100,
    "design": "sobol",
    "dominant_params": ["learning_rate", "depth", "booster"],
    "bins": {"learning_rate": 3, "depth": 3, "booster": 2},
    "k_cells": 18,
    "cells_targeted": 18,
    "coverage": 1.0,
}
```

The bottom section describes the request. `learning_rate` and `depth` each use
three bins. `booster` uses its two categories. These levels produce
`3 * 3 * 2 = 18` joint cells. With `coverage=1.0`, the function targets all
18 cells.

The middle section reports these estimates:

| field | meaning |
|---|---|
| `n_design` | The number of points from this design that meet the coverage target. The function generates the design and counts occupied cells. It does not use a formula. It is `None` when the joint cell count exceeds `10^5`. |
| `n_random_closed_form` | The expected count for independent random draws, from the coupon-collector formula. It is a reference value, not a measured result. |
| `n_kde_floor` | The density-estimate floor, `ceil(min_good_trials / gamma)`. With 10 good trials and `gamma=0.1`, it is 100. Info only. |
| `n_doe_10d` | The 10-runs-per-input rule of thumb (Chapman et al. 1994; Jones, Schonlau & Welch 1998), supported by Loeppky, Sacks & Welch (2009). It is a sanity check and does not enter the final answer. |

The top line is the recommendation:

    n_init = min_startup                                        (default)
    n_init = max(min_startup, floor(startup_fraction * n_trials))  (opt-in)

`n_init_source` reports which rule applied (`"default"` or `"fraction"`). All
the estimate fields above are info only and do not enter `n_init`.

Then, if `n_trials` is set, the function caps the value at
`max(1, floor(max_startup_fraction * n_trials))`. For Sobol, the function
rounds the result down to a power of two, which preserves its balance
properties. The rounding comes after `min_startup`, so the default 10 gives 8.
Three fields report the budget cap:

| field | meaning |
|---|---|
| `n_init_uncapped` | `n_init` before the budget cap (for Sobol, after rounding down to a power of two). It equals `n_init` when `n_trials` is not given. |
| `budget_cap` | The cap from `n_trials` and `max_startup_fraction`, or `None` without `n_trials`. |
| `capped` | `True` if the cap lowered `n_init`. |

### Coverage comparison

Design points needed for full coverage of the quick-start space's 18 cells.
These measured values use the same parameters, five seeds, and `base_seed=0`:

| design | n |
|---|---|
| `hammersley` | 34 |
| `lhs_cd` | 44 |
| `sobol` | 70 |
| `halton` | 49 |
| `lhs` | 75 |
| `poisson_disk` | 63 |
| `random` | 122 (five-seed measured coverage; closed-form expected value: 62.9) |

The random row is measured over five seeds. The closed-form value uses a
different criterion, so the two are not comparable.

### Limits of the heuristic

- `dominant_params` is your estimate. Coverage over all `d` parameters becomes
  impractical past `d ~ 5`, and the function warns above `10^5` joint cells.
- No fraction value is backed by measurements. The benchmark tested only a
  200-trial budget and at most 10 dimensions.
- `n_design` and the other estimates do not predict optimization speed. The
  benchmark found larger starts, which meet the coverage targets, were worse.
- Without `n_trials`, the function does not know your budget. Pass it so
  startup never uses more than `max_startup_fraction` of the trials.

## Benchmark results

`benchmarks/` compares the sampler with Optuna's default `TPESampler`, which
starts with 10 random trials. It uses 60 tasks: HPOlib (4), HPOBench (8) and
BBOB mixed-integer (24 functions in 5 and 10 dimensions). Each run has 200
trials, and each setup is repeated with 20 seeds. The score is the distance
from the known optimum. See `benchmarks/README.md` to reproduce the run and
`benchmarks/results/summary.md` for all tables.

![Average rank against startup size](benchmarks/results/rank_vs_ninit.png)

Average rank after 200 trials (lower is better, suites weighted equally, 95%
bootstrap interval over tasks):

| Setup | Average rank | 95% interval |
|---|---|---|
| `random`, 10 startup trials | 4.59 | 3.47 to 5.85 |
| `sobol`, 8 | 4.63 | 3.67 to 5.65 |
| `lhs`, 8 | 4.97 | 3.98 to 6.03 |
| Optuna default | 5.85 | 4.88 to 6.94 |
| `sobol`, 16 | 5.89 | 4.85 to 7.01 |
| `sobol`, 32 | 7.53 | 6.47 to 8.65 |
| `sobol`, 64 | 9.88 | 9.36 to 10.39 |
| `lhs`, 64 | 10.69 | 9.71 to 11.49 |

Findings:

- No setup beat the default on any task with statistical significance
  (two-sided Mann-Whitney U per task, Holm correction, 20 seeds).
- Large startups hurt. With 64 startup trials, results were significantly worse
  than the default on 31 to 35 of 60 tasks after 50 trials, 14 to 18 after 100
  trials and 2 to 3 after 200 trials, mostly on BBOB.
- Small startups (8 to 16 trials) rank slightly better than the default on
  average, but the difference is not significant.
- At the same startup size, Sobol and LHS points do not clearly beat random
  points.
- An earlier `suggest_n_init` rule returned 64 for Sobol at 200 trials, the
  worst-ranked Sobol size tested. It came from an unsourced good-trial floor.
  Now it returns 8 for Sobol by default.

Speed to a target (`benchmarks/results/speed.md`): each setup is timed by how
many trials it needs to match the default's result after 100 trials. The
default needs 85 trials (median over seeds, averaged over tasks). `sobol` with
8 startup trials needs 83, `lhs` with 8 needs 89 and `random` with 10 needs 81.
`sobol` with 32 needs 118 and `sobol` with 64 needs 154. A `random` 10-trial
start works like the default yet differs from it by up to about 14% by chance,
so the small-start differences are noise. A check that fed identical startup
points to both samplers gave identical results, so the sampler adds no bias.

Scope: one budget (200 trials), at most 10 dimensions, and HPOlib and HPOBench
search spaces are fully discrete.

## Operational caveats

- The startup search space is fixed at construction.
- Design rows use `trial.number`, so parallel workers do not reuse a row.
- A failed startup trial uses up its design row and is not retried. Only
  COMPLETE and PRUNED trials count toward `n_init`. After failures, extra
  trials (trial number >= `n_init`) sample random values until `n_init` trials
  have completed or been pruned. Then TPE takes over.
- During startup, the sampler stores these values in study system attributes
  and compares them on later runs: design name, `n_init`, design seed,
  parameter names, and supported distribution definitions. For `CustomDesign`,
  it also compares a hash of the point array. It also compares a fingerprint of
  the design output points. A mismatch raises `ValueError`. A fingerprint-only
  mismatch raises `ValueError` when `design_seed` is `None` or the design is a
  custom object, and only warns for a registry design with an integer seed.
  Studies started with v0.1.0 can still be resumed; for them only the design
  name, `n_init`, `design_seed` and parameter names are compared. For a custom
  design, v0.1.0 stored no points hash, so changed custom points are not
  detected. The sampler does not compare TPE keyword arguments, and it checks nothing after
  the handoff to TPE.
- The initial system-attribute write is not an atomic compare-and-set across
  all storage backends. If incompatible workers initialize a fresh study at the
  same time, the last write can win. Start workers with the same configuration.
- Multi-objective studies work unchanged because `TPESampler` handles them.
- `poisson_disk` runs `fill_space()` and then subsamples. Its cost grows quickly
  with `n` and `d`.

## Contributing

Issues and focused pull requests are welcome. To set up a development checkout:

```bash
git clone https://github.com/chayanroyc/qmc_tpe.git
cd qmc_tpe
python -m pip install -e '.[test]'
python -m pytest -q
```

Add or update tests when you change sampler behavior, parameter mapping,
startup designs, or sizing logic. GitHub Actions runs the suite on Python 3.9
to 3.12.

## References

- Loeppky, J. L., Sacks, J., and Welch, W. J. (2009). Choosing the sample size of a computer experiment: a practical guide. *Technometrics*, 51(4), 366-376. https://doi.org/10.1198/TECH.2009.08040
- jerrytang88. "TPE - How Many Startup Trials Are Enough?" Kaggle notebook. https://www.kaggle.com/code/jerrytang88/tpe-how-many-startup-trials-are-enough

## Citation

Cite the software using [`CITATION.cff`](CITATION.cff). Author: Chayan
Roychoudhury ([ORCID 0000-0001-5008-5522](https://orcid.org/0000-0001-5008-5522)).

## License

MIT License. See [LICENSE](LICENSE).
