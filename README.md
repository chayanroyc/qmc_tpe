# qmc_tpe

[![Tests](https://github.com/chayanroyc/qmc_tpe/actions/workflows/tests.yml/badge.svg)](https://github.com/chayanroyc/qmc_tpe/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Cite](https://img.shields.io/badge/cite-CITATION.cff-blue.svg)](CITATION.cff)

`qmc_tpe` adds a space-filling startup phase to Optuna's TPE sampler. It uses
Sobol, Latin hypercube, Halton, or another design for the first trials, then
hands the study to standard TPE.

Use it when each trial is expensive and you want the startup trials to cover
the search space more evenly than independent random draws.

## Why use qmc_tpe?

- **Better startup coverage.** Low-discrepancy designs spread early trials
  across the parameter space.
- **One sampler for both phases.** The sampler switches from the startup design
  to Optuna's TPE after `n_init` usable trials.
- **Mixed parameter types.** It maps float, integer, logarithmic, stepped, and
  categorical distributions from the same unit-cube design.
- **Parallel study support.** Trial numbers select design rows, so workers do
  not reuse the same row.

## Installation

Install the latest release from GitHub:

```bash
python -m pip install "qmc-tpe @ git+https://github.com/chayanroyc/qmc_tpe.git@v0.1.0"
```

`qmc_tpe` requires Python 3.9 or later, Optuna, NumPy, and SciPy.

## Quick start

```python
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
    n_init=32,
    design="sobol",
    design_seed=42,
    seed=42,
)
study = optuna.create_study(direction="minimize", sampler=sampler)


def objective(trial):
    learning_rate = trial.suggest_float("learning_rate", 1e-4, 1e-1, log=True)
    depth = trial.suggest_int("depth", 2, 10)
    booster = trial.suggest_categorical("booster", ["gbtree", "dart"])
    # Train and evaluate your model here.
    return score


study.optimize(objective, n_trials=100)
```

> [!IMPORTANT]
> Pass the full, fixed startup search space to the sampler. During the startup
> phase, request the same parameter names and distributions in the objective.

## How it works

```text
space-filling design -> n_init startup observations -> Optuna TPE
```

The design generates points in `[0, 1)^d`. Each point has one coordinate for
each parameter.

Parameter mapping converts each coordinate to an Optuna value. It handles the
parameter's type and range.

TPE takes over after the study has enough complete or pruned trials. It uses
those trials to guide later suggestions.

## When to use it

Use `qmc_tpe` for:

- Expensive objectives.
- Fixed spaces with mixed parameter types.
- Studies where early coverage matters.

Prefer another sampler when:

- Your space changes during the study or trials are very cheap. Use standard
  `TPESampler`.
- You want the whole study to use QMC. Use Optuna's `QMCSampler`.

> [!TIP]
> For Sobol designs, choose `n_init` as a power of two, such as 32, 64, or 128.
> This preserves the sequence's balance properties.

## Sampler configuration

### InitDesignTPESampler parameters

| parameter | type | default | meaning |
|---|---|---|---|
| `search_space` | `dict[str, Distribution]` | required | The full parameter space. It must stay fixed. Every startup trial draws from this space. |
| `n_init` | `int` | 100 | The number of trials from the design before TPE takes over. A larger value improves initial coverage but delays Bayesian optimization. Use `suggest_n_init()` to choose a value. |
| `design` | `str` or `InitDesign` | `"lhs"` | The space-filling design. Pass a registry name from `available_designs()` or a custom object with a `generate(n, d, seed)` method. |
| `design_seed` | `int` or `None` | 42 | The design-generator seed. It is separate from the TPE seed, so you can change the design layout without changing TPE's Bayesian behavior. |
| `**tpe_kwargs` | | | Other arguments pass to `optuna.samplers.TPESampler`, such as `seed`, `multivariate`, and `n_ei_candidates`. Do not pass `n_startup_trials`; `n_init` replaces it. |

`available_designs()` lists the registry.

## Available designs

A design generates `n` points in `d` dimensions in the unit cube `[0, 1)`.
Parameter mapping then converts them to your parameter ranges. The table uses
centered discrepancy, a measure of space coverage. Lower centered discrepancy
means more even coverage. It does not guarantee a better optimization result.

Mean centered discrepancy over 5 seeds, `n=64`, `d=4` (lower is better; random
is about `0.018`):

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

Use `sobol` with an `n_init` power of two. Use `lhs_cd` when you need one point
per stratum on each axis and good discrepancy.

## Parameter mapping

Design points use coordinates in `[0, 1)`. The sampler maps each coordinate to
a parameter value:

- **FloatDistribution:** Linear interpolation runs from `low` to `high`. If
  `log=True`, interpolation runs in log-space. The midpoint `u=0.5` then maps
  to the geometric mean of `low` and `high`. If `step` is set, the sampler
  snaps the result to the nearest legal value.
- **IntDistribution:** The sampler divides `[0, 1)` into equal-width strata,
  one for each legal integer value. It respects `log` and `step`. For example,
  `IntDistribution(1, 4)` divides `[0, 1)` into four equal bins that map to
  1, 2, 3, and 4.
- **CategoricalDistribution:** The sampler divides `[0, 1)` into equal strata,
  one for each category. A quasi-Monte Carlo (QMC) design therefore covers
  categories evenly by construction. Random startup can over-sample or
  under-sample a category.

## Choosing the startup size

`suggest_n_init()` combines three estimates to choose a startup size. It
measures coverage on the actual design instead of treating it as random draws.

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
| `search_space` | `dict[str, Distribution]` | required | The full parameter space. Pass the same dictionary that you pass to the sampler. |
| `design` | `str` | `"sobol"` | The design used to measure coverage. Designs fill space at different rates, so the result depends on the design. |
| `dominant_params` | `list[str]` or `None` | all params | The parameters that drive the objective. The function measures coverage over their combinations only. Listing all parameters can make the number of combinations grow quickly (`3^10 = 59049` cells). |
| `bins_per_axis` | `int` | 3 | The number of bins for each continuous axis. `3` means low, middle, and high. Higher values need more trials. Categorical parameters and small integers use their natural number of levels. |
| `coverage` | `float` | 0.8 | The fraction of joint cells to occupy. `1.0` targets every low/middle/high combination. `0.8` targets 80% of combinations. Lower values need fewer trials. |
| `gamma` | `float` | 0.1 | TPE's quantile split. The top `gamma` fraction of trials are "good" and fit the density `l(x)`. Optuna's default is `0.1`. This value sets the density-estimate floor. |
| `min_good_trials` | `int` | 10 | The minimum number of "good" trials for TPE's density estimate `l(x)`. With `gamma=0.1`, you need at least `min_good_trials / gamma` total trials before the estimate has enough data. |
| `n_seeds` | `int` | 5 | The number of random seeds to average when measuring design coverage. Deterministic designs use `1`. |
| `n_max` | `int` | 4096 | The upper bound for the binary search. The function raises a warning if it cannot reach coverage within this bound. |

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

The bottom section describes your request: five dominant parameters, three
bins each, and `3^5 = 243` joint cells. With `coverage=1.0`, it targets all
243 cells.

The middle section gives three independent estimates. Each answers a different
question:

| field | what it answers |
|---|---|
| `n_design` | How many points from this design meet the coverage target? The function generates the design and counts occupied cells. It does not use a formula. |
| `n_random_closed_form` | How many random draws would it take? This is the coupon collector expected value. It is the classical answer without a space-filling design. It shows how much the design saves. |
| `n_kde_floor` | How many total trials does TPE need before its density estimate is usable? It is `ceil(min_good_trials / gamma)`. With the defaults of 10 good points and `gamma=0.1`, it is 100. |
| `n_doe_10d` | What does the classical 10-points-per-dimension rule say? Loeppky, Sacks & Welch (2009) provide this sanity check. The function does not use it in the final answer. |

The top line is the recommendation:

    n_init = max(n_design, n_kde_floor)

For Sobol, the function rounds this value up to the next power of two. This
preserves its balance properties. The rounding can be costly. For example,
1109 becomes 2048. If the jump is too large:

- Lower `coverage`, such as from `1.0` to `0.9`, to reduce `n_design`.
- Use `lhs_cd` instead of `sobol` to avoid power-of-two rounding.
- Reduce `dominant_params` to the two or three that matter most.

### Coverage comparison

Trials needed for full coverage of 27 cells (3 dominant parameters, 3 bins):

| design | n |
|---|---|
| `hammersley` | 35 |
| `lhs_cd` | 75 |
| `sobol` | 76 |
| `halton` | 81 |
| `lhs` | 108 |
| `poisson_disk` | 164 |
| `random` | 166 (closed form: 105 expected, 166 to be at the median) |

### Limits of the heuristic

- `dominant_params` is your estimate. Coverage over all `d` parameters becomes
  impractical past `d ~ 5`, and the function warns above `10^5` joint cells.
- The coupon collector formula sizes random draws. Using it for a QMC startup
  overstates the cost by roughly 2x at full coverage. The simulation avoids
  that overestimate.
- The density-estimate floor often dominates. With `gamma = 0.1` and 10 good
  points, a startup below 100 trials does not give TPE enough data for `l(x)`.

## Operational caveats

- The startup search space is fixed at construction and must stay static.
- Design rows use `trial.number`, so parallel workers do not duplicate a row.
  A failed startup trial consumes its row permanently.
- The sampler stores the design name, `n_init`, seed, and parameter list in
  study system attributes. A worker with a different configuration raises
  `ValueError`.
- Multi-objective studies work unchanged because `TPESampler` handles them.
- `poisson_disk` runs `fill_space()` and then subsamples. Its cost grows quickly
  with `n` and `d`.

## Source layout

```text
qmc_tpe/
├── sampler.py          # Optuna sampler and startup-to-TPE handoff
├── init_designs.py     # Space-filling design implementations and registry
├── param_mapping.py    # Unit-cube to Optuna distribution mapping
├── heuristics.py       # Startup-size coverage heuristic
├── tests_qmc_tpe.py    # Sampler, mapping, design, and parallel tests
└── tests_heuristics.py # Startup-size heuristic tests
```

## Contributing

Issues and focused pull requests are welcome. To set up a development checkout:

```bash
git clone https://github.com/chayanroyc/qmc_tpe.git
cd qmc_tpe
python -m pip install -e '.[test]'
python -m pytest -q
```

Please add or update tests when you change sampler behavior, parameter mapping,
startup designs, or sizing logic. The GitHub Actions workflow runs the suite on
Python 3.10, 3.11, and 3.12.

## Citation

If you use `qmc_tpe` in research or published work, please cite the software
using the metadata in [`CITATION.cff`](CITATION.cff).

Author: Chayan Roychoudhury
([ORCID 0000-0001-5008-5522](https://orcid.org/0000-0001-5008-5522)).

## License

`qmc_tpe` is available under the [MIT License](LICENSE).
