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

## Small-budget test

Pre-specified primary question: at a budget of 20 trials, does an evenly
spread startup (Sobol or LHS) of size k beat a random startup of the same size
k (k = 4, 8, 16)? The primary effect is the log ratio of median oracle regret,
per suite, with no pooling across suites.

```
PYTHONPATH=... .venv-bench/bin/python benchmarks/run.py --n-trials 50 --seeds 100 \
  --checkpoints 5 10 15 20 30 50 \
  --configs default sobol-4 sobol-8 sobol-16 lhs-4 lhs-8 lhs-16 random-4 random-8 random-16 \
  --out benchmarks/results/small_raw.csv --trace benchmarks/results/small_traces.csv
.venv-bench/bin/python benchmarks/small_budget.py
```

`small_budget.py` writes `results/small_summary.md` and
`results/small_effects.png`. Sobol and random starts are nested (sobol-8 is
the first 8 points of sobol-16 for the same seed); LHS starts are not.

## Pilot

`--pilot` runs 3 tasks x 13 configs x 3 seeds. It checks the harness and gives
timings. It is not a result: 3 seeds and 3 tasks cannot support any conclusion.

## Harder tasks (YAHPO LCBench)

34 LCBench tasks from YAHPO Gym (surrogate neural-net training curves, 7
tunable parameters, evaluated at the last epoch, target val_accuracy, higher is
better). The surrogate is deterministic. It needs Python 3.11, so it uses its
own venv; the old suites keep using the 3.12 venv.

Environment (already built here): venv
`/Users/chayanroychoudhury/.cache/qmc_tpe/venv-yahpo`, data
`/Users/chayanroychoudhury/.cache/qmc_tpe/yahpo_data` (override with the
`YAHPO_DATA` environment variable). To rebuild: `uv venv --python 3.11 PATH`,
then install the pinned versions listed in
`/Users/chayanroychoudhury/.cache/qmc_tpe/venv-yahpo-freeze.txt`, and download
the YAHPO data v1.0.2.

```
export PYTHONPATH=/Users/chayanroychoudhury/Documents
PY=/Users/chayanroychoudhury/.cache/qmc_tpe/venv-yahpo/bin/python
```

1. Reference optimum (once). Best of 100,000 random configs and 5 TPE runs of
   300 trials, per task. Writes `results/yahpo_reference.json` with package
   versions. `run.py` aborts if a task is missing from it.
   `$PY benchmarks/yahpo_reference.py`
2. Pilot (small check, not a result):
   `$PY benchmarks/run.py --suites yahpo_lcbench --tasks yahpo_lcbench/3945 --seeds 3 --n-trials 20 --checkpoints 4 8 16 20 --configs default sobol-4 random-4 --out benchmarks/results/yahpo_pilot.csv`
3. Full run, then analysis:
   `$PY benchmarks/run.py --suites yahpo_lcbench --n-trials 50 --seeds 100 --checkpoints 4 8 16 20 30 50 --configs default sobol-4 sobol-8 sobol-16 lhs-4 lhs-8 lhs-16 random-4 random-8 random-16 --out benchmarks/results/yahpo_raw.csv --trace benchmarks/results/yahpo_traces.csv`
   `$PY benchmarks/small_budget.py benchmarks/results/yahpo_raw.csv benchmarks/results/yahpo_traces.csv`

Regret on yahpo tasks is stored raw and can be negative if a run beats the
reference. `small_budget.py` then applies a fixed rule once, before any
statistics: per task, final optimum = max(stored reference, best value seen in
any run), and all regrets and traces are recomputed against it. It prints how
much each reference was raised. Each `run.py` call also appends package
versions and the repo commit to `<out>.versions.json`.
