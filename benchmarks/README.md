# Benchmarks

Question: does a space-filling startup (Sobol, LHS, random) with n_init
trials beat Optuna's default `TPESampler` (10 random startup trials)?

## Setup

```
uv venv --python 3.12 .venv-bench
uv pip install --python .venv-bench/bin/python -r benchmarks/requirements.txt
```

Do not install the repo. Run from the repo root with the parent directory on
`PYTHONPATH` so that `import qmc_tpe` works:

```
export PYTHONPATH=/path/to/parent/of/qmc_tpe
.venv-bench/bin/python benchmarks/run.py --pilot --workers 12
.venv-bench/bin/python benchmarks/run.py --workers 12      # full run
.venv-bench/bin/python benchmarks/analyze.py benchmarks/results/raw.csv
```

The first run downloads the three OptunaHub packages (`benchmarks/hpolib`,
`benchmarks/hpobench_nn`, `benchmarks/bbob_mixint`) into
`~/.cache/optunahub`. `run.py` loads them once in the parent so workers reuse
the cache. `run.py` is resumable: rerun the same command to skip finished
(task, config, seed) runs.

## What is measured

- 60 tasks: hpolib 0-3, hpobench_nn 0-7, bbob_mixint f1-24 x d{5,10}, instance 1.
- 13 configs: `default`, `sobol-{8,16,32,64}`, `lhs-{8,16,32,64}`,
  `random-{10,16,32,64}`. All other TPE settings are identical.
- Seeds 0..N-1 (default 20), 200 trials, checkpoints 10, 25, 50, 100, 200.
  The benchmark noise seed is 10000 + seed, the same for every config.
- Primary metric: oracle regret. At each checkpoint it is the distance from
  the optimum of the best true value among ALL configurations evaluated so
  far. It measures whether the sampler found good configurations, independent
  of noisy selection. Secondary metric: incumbent regret, the true value of
  the best observed configuration. On the noisy suites the observed best can
  freeze at a noise ceiling (for example hpobench/0 at val_acc 1.0), so the
  incumbent regret stops moving even while the search continues. For
  bbob_mixint the two are identical.
- The noise seed is shared per run (one RNG per Problem, seeded with 10000 +
  seed), not per evaluated point. Repeat evaluations of one config draw
  different stored training seeds, but the stream is the same across configs
  for a given seed.
- True value and optimum:
  hpolib and hpobench are noisy: the true value is the mean over all stored
  training seeds, and the optimum is the best such mean in the table.
  bbob_mixint is noiseless; the optimum is COCO's `_best_value` (f_opt).
- Checkpoints 10 and 25 are reported as anytime only.

`analyze.py` writes `results/summary.md` and `results/rank_vs_ninit.png`.
Raw CSVs in `results/` are git-ignored.

## Speed to target

`run.py --trace PATH` also writes one line per run (task, config, seed, then
the best-so-far oracle regret after each trial, `;`-joined). A run counts as
complete for resume only if both the CSV and the trace file have it.
`speed.py` reads the traces and, per task, takes default TPE's median oracle
regret after k trials (k = 25, 50, 100, 200) as the target, using the upper
median (11th smallest of 20 seeds) so that at least half of default's runs
reach it by trial k. It reports how many trials each config needs to reach it
(censored runs count as n_trials + 1), the success rate (share of runs that
reach the target at any trial within n_trials), and the geometric-mean
speed-up vs default. random-10 behaves like default, so its speed-up shows
the size of seed noise.
Output: `results/speed.md` and `results/speed.png`.

```
.venv-bench/bin/python benchmarks/speed.py benchmarks/results/traces.csv
```

## Pilot

`--pilot` runs 3 tasks x 13 configs x 3 seeds. It checks the harness and gives
timings. It is not a result: 3 seeds and 3 tasks cannot support any conclusion.
