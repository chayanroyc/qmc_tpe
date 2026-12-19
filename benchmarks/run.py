"""Benchmark harness: default TPE vs space-filling startup + TPE.

Run from the repo root with PYTHONPATH set to the directory holding qmc_tpe.
"""

from __future__ import annotations

import argparse
import csv
import functools
import json
import os
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed

SUITES = ("hpolib", "hpobench", "bbob_mixint", "yahpo_lcbench", "jahs")
DEFAULT_SUITES = ("hpolib", "hpobench", "bbob_mixint")
# Surrogate suites: deterministic, no table, regret measured from a stored
# reference optimum. suite -> (environment variable, default reference file).
REFERENCES = {
    "yahpo_lcbench": ("YAHPO_REFERENCE", "benchmarks/results/yahpo_reference.json"),
    "jahs": ("JAHS_REFERENCE", "benchmarks/results/jahs_reference.json"),
}
PACKAGES = {
    "hpolib": "benchmarks/hpolib",
    "hpobench": "benchmarks/hpobench_nn",
    "bbob_mixint": "benchmarks/bbob_mixint",
}
CHECKPOINTS = (10, 25, 50, 100, 200)
NOISE_OFFSET = 10_000
FIELDS = [
    "suite", "task", "config", "design", "n_init", "seed", "checkpoint",
    "observed_best", "true_best", "optimum", "optimum_source", "regret",
    "oracle_best_true", "oracle_regret",
    "incumbent_params", "run_seconds", "n_warnings",
]


DEFAULT_CONFIGS = (
    ["default"]
    + [f"{d}-{n}" for d in ("sobol", "lhs") for n in (8, 16, 32, 64)]
    + [f"random-{n}" for n in (10, 16, 32, 64)]
)


def all_configs():
    """Registry of every known config: (name, design, n_init)."""
    cfgs = [("default", "tpe_default", 10)]
    for design in ("sobol", "lhs"):
        cfgs += [(f"{design}-{n}", design, n) for n in (4, 8, 16, 32, 64)]
    cfgs += [(f"random-{n}", "random", n) for n in (4, 8, 10, 16, 32, 64)]
    return cfgs


def all_tasks(suites):
    tasks = []
    if "hpolib" in suites:
        tasks += [f"hpolib/{i}" for i in range(4)]
    if "hpobench" in suites:
        tasks += [f"hpobench/{i}" for i in range(8)]
    if "bbob_mixint" in suites:
        tasks += [f"bbob_mixint/f{f}_d{d}_i1" for f in range(1, 25) for d in (5, 10)]
    if "yahpo_lcbench" in suites:
        import yahpo_suite

        tasks += [f"yahpo_lcbench/{i}" for i in yahpo_suite.list_instances("lcbench")]
    if "jahs" in suites:
        import jahs_suite

        tasks += [f"jahs/{t}" for t in jahs_suite.TASKS]
    return tasks


def uses_reference(suite):
    return suite in REFERENCES


@functools.lru_cache(maxsize=None)
def _reference(path):
    with open(path) as fh:
        return json.load(fh)


def reference_optimum(task):
    suite, key = task.split("/")
    var, default = REFERENCES[suite]
    path = os.environ.get(var, default)
    ref = _reference(os.path.abspath(path))
    if key not in ref:
        raise KeyError(f"{task} missing from {path}; run benchmarks/yahpo_reference.py")
    return float(ref[key]["optimum"])


@functools.lru_cache(maxsize=None)
def _module(suite):
    import optunahub

    # Uses the local cache under ~/.cache/optunahub; no re-download.
    return optunahub.load_module(PACKAGES[suite])


def _is_max(direction):
    import optuna

    return direction == optuna.study.StudyDirection.MAXIMIZE


def make_problem(task, seed):
    suite, rest = task.split("/")
    if suite == "yahpo_lcbench":
        import yahpo_suite

        return yahpo_suite.YahpoProblem("lcbench", rest)
    if suite == "jahs":
        import jahs_suite

        return jahs_suite.JahsProblem(rest)
    mod = _module(suite)
    if suite in ("hpolib", "hpobench"):
        return mod.Problem(dataset_id=int(rest), seed=NOISE_OFFSET + seed)
    f, d, i = rest.split("_")
    return mod.Problem(function_id=int(f[1:]), dimension=int(d[1:]), instance_id=int(i[1:]))


def _param_id(params):
    # Index-based params in problem search-space order, as the benchmark builds its key.
    return "".join(str(int(v)) for v in params.values())


def _table(problem):
    bench = problem._problem
    return bench._dataset, bench._main_metric_name


@functools.lru_cache(maxsize=None)
def table_optimum(task):
    """Best seed-mean value over the whole table, direction aware."""
    import numpy as np

    problem = make_problem(task, 0)
    data, metric = _table(problem)
    means = np.array([np.mean(v[metric]) for v in data.values()])
    maximize = _is_max(problem.directions[0])
    return float(means.max() if maximize else means.min())


def true_value(task, problem, params):
    suite = task.split("/")[0]
    if suite == "bbob_mixint" or uses_reference(suite):
        return None
    import numpy as np

    data, metric = _table(problem)
    return float(np.mean(data[_param_id(params)][metric]))


def bbob_optimum(problem):
    return float(problem._best_value)  # private cocoex attribute holding f_opt


def run_one(task, config, seed, n_trials, checkpoints=CHECKPOINTS):
    import optuna
    from optuna.distributions import CategoricalDistribution, FloatDistribution

    optuna.logging.set_verbosity(optuna.logging.CRITICAL)
    name, design, n_init = next(c for c in all_configs() if c[0] == config)
    suite = task.split("/")[0]
    t0 = time.time()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        problem = make_problem(task, seed)
        space = problem.search_space
        direction = problem.directions[0]
        maximize = _is_max(direction)

        if config == "default":
            sampler = optuna.samplers.TPESampler(seed=seed)
        else:
            from qmc_tpe import InitDesignTPESampler

            sampler = InitDesignTPESampler(
                space, n_init=n_init, design=design, design_seed=seed, seed=seed
            )

        def objective(trial):
            params = {}
            for pname, dist in space.items():
                if isinstance(dist, CategoricalDistribution):
                    params[pname] = trial.suggest_categorical(pname, list(dist.choices))
                elif isinstance(dist, FloatDistribution):
                    params[pname] = trial.suggest_float(
                        pname, dist.low, dist.high, log=dist.log, step=dist.step
                    )
                else:
                    params[pname] = trial.suggest_int(
                        pname, dist.low, dist.high, log=dist.log, step=dist.step
                    )
            out = problem.evaluate(params)
            return float(out[0] if isinstance(out, (list, tuple)) else out)

        study = optuna.create_study(sampler=sampler, direction=direction)
        study.optimize(objective, n_trials=n_trials)

        if suite == "bbob_mixint":
            optimum, source = bbob_optimum(problem), "coco_best_value"
        elif uses_reference(suite):
            optimum, source = reference_optimum(task), REFERENCES[suite][0].lower()
        else:
            optimum, source = table_optimum(task), "table_seed_mean_best"

        trials = sorted(study.trials, key=lambda t: t.number)
        rows_data = []
        trace = []
        best = None
        oracle = None  # best true value among all evaluated configs
        for t in trials:
            if best is None or (t.value > best.value if maximize else t.value < best.value):
                best = t
            tt = true_value(task, problem, t.params)
            tt = t.value if tt is None else tt
            if oracle is None or (tt > oracle if maximize else tt < oracle):
                oracle = tt
            traw = (optimum - oracle) if maximize else (oracle - optimum)
            trace.append(traw if uses_reference(suite) else max(traw, 0.0))
            k = t.number + 1
            if k in checkpoints and k <= n_trials:
                tv = true_value(task, problem, best.params)
                tv = best.value if tv is None else tv
                raw = (optimum - tv) if maximize else (tv - optimum)
                oraw = (optimum - oracle) if maximize else (oracle - optimum)
                rows_data.append((k, best.value, tv, raw, best.params, oracle, oraw))
    secs = time.time() - t0
    wmsgs = sorted({str(x.message)[:80] for x in caught})
    if wmsgs and os.environ.get('BENCH_SHOW_WARN'):
        print('WARN', task, config, wmsgs, file=sys.stderr)
    rows = []
    for k, ov, tv, raw, params, orc, oraw in rows_data:
        if not uses_reference(suite) and min(raw, oraw) < -1e-9:
            print(f"NEG_REGRET {task} {config} {seed} {k} {raw}", file=sys.stderr)
        rows.append({
            "suite": suite, "task": task, "config": config, "design": design,
            "n_init": n_init, "seed": seed, "checkpoint": k,
            "observed_best": ov, "true_best": tv, "optimum": optimum,
            "optimum_source": source,
            "regret": raw if uses_reference(suite) else max(raw, 0.0),
            "oracle_best_true": orc,
            "oracle_regret": oraw if uses_reference(suite) else max(oraw, 0.0),
            "incumbent_params": json.dumps(params, sort_keys=True),
            "run_seconds": round(secs, 3), "n_warnings": len(caught),
        })
    return rows, ";".join(repr(float(x)) for x in trace)


def clean_output(path, expected_cps, restrict=None):
    """Drop incomplete groups and duplicate rows, rewrite atomically.

    A group is complete iff expected_cps is a subset of its checkpoints. A group
    whose checkpoints are a strict subset of expected_cps and whose largest
    checkpoint is below max(expected_cps) is truncated and dropped. Any other
    incomplete group (e.g. a different, non-nested checkpoint set) aborts the run
    without touching the file (restrict is None only on the first pass).
    Returns the set of complete (task, config, seed) groups.
    """
    expected_cps = set(expected_cps)
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        return set()
    seen = {}
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            if not r.get("checkpoint") or not r.get("oracle_regret"):
                continue  # truncated or old-format row
            key = (r["task"], r["config"], int(r["seed"]))
            seen.setdefault(key, {})[int(r["checkpoint"])] = r  # dedup, keep last
    top = max(expected_cps) if expected_cps else 0
    keep = {}
    for k, v in seen.items():
        have = set(v)
        if expected_cps <= have:
            if restrict is None or k in restrict:
                keep[k] = v
        elif restrict is None and not (have < expected_cps and max(have) < top):
            sys.exit(
                f"ABORT: {path} has a group with checkpoints {sorted(have)}, e.g. "
                f"task={k[0]} config={k[1]} seed={k[2]}, that is neither complete for "
                f"{sorted(expected_cps)} nor a truncated prefix of it. Nothing was "
                "deleted; use a different --out."
            )
    tmp = path + ".tmp"
    with open(tmp, "w", newline="") as fh:
        w = csv.DictWriter(fh, FIELDS, extrasaction="ignore")
        w.writeheader()
        for v in keep.values():
            for cp in sorted(v):
                w.writerow(v[cp])
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)
    return set(keep)


TRACE_FIELDS = ["task", "config", "seed", "trace"]


def clean_trace(path, n_trials, restrict):
    """Keep complete, unique trace lines for runs in restrict; rewrite atomically."""
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        return set()
    seen = {}
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            if not r.get("trace") or len(r["trace"].split(";")) != n_trials:
                continue
            seen[(r["task"], r["config"], int(r["seed"]))] = r  # keep last
    keep = {k: v for k, v in seen.items() if k in restrict}
    tmp = path + ".tmp"
    with open(tmp, "w", newline="") as fh:
        w = csv.DictWriter(fh, TRACE_FIELDS)
        w.writeheader()
        w.writerows(keep.values())
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)
    return set(keep)


def write_versions(out):
    """Append this invocation's package versions to <out>.versions.json."""
    import importlib.metadata as md
    import platform
    import subprocess

    info = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "python": platform.python_version()}
    for pkg in ("optuna", "numpy", "scipy", "yahpo-gym", "jahs-bench-201", "xgboost"):
        try:
            info[pkg.replace("-", "_")] = md.version(pkg)
        except md.PackageNotFoundError:
            info[pkg.replace("-", "_")] = None
    try:
        repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        info["qmc_tpe_commit"] = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True
        ).stdout.strip() or None
    except Exception:
        info["qmc_tpe_commit"] = None
    path = out + ".versions.json"
    hist = []
    if os.path.exists(path):
        try:
            with open(path) as fh:
                hist = json.load(fh)
        except (ValueError, OSError):
            hist = []
    hist.append(info)
    with open(path, "w") as fh:
        json.dump(hist, fh, indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--suites", nargs="+", default=list(DEFAULT_SUITES), choices=SUITES)
    ap.add_argument("--tasks", nargs="+")
    ap.add_argument("--seeds", type=int, default=20)
    ap.add_argument("--configs", nargs="+", default=None,
                    help="config names (default: the 13 standard configs)")
    ap.add_argument("--checkpoints", nargs="+", type=int, default=list(CHECKPOINTS))
    ap.add_argument("--n-trials", type=int, default=200)
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--out", default="benchmarks/results/raw.csv")
    ap.add_argument("--trace", default=None,
                    help="optional CSV of per-trial oracle regret traces")
    ap.add_argument("--force", action="store_true",
                    help="allow --trace when the CSV has runs but the trace file is missing")
    ap.add_argument("--yahpo-reference", default=REFERENCES["yahpo_lcbench"][1],
                    help="reference optimum JSON for yahpo suites")
    ap.add_argument("--jahs-reference", default=REFERENCES["jahs"][1],
                    help="reference optimum JSON for the jahs suite")
    ap.add_argument("--pilot", action="store_true")
    a = ap.parse_args()
    if a.pilot:
        a.tasks = ["hpolib/0", "hpobench/0", "bbob_mixint/f15_d10_i1"]
        a.seeds = 3
        a.out = "benchmarks/results/pilot.csv"
    tasks = a.tasks or all_tasks(a.suites)

    for s in {t.split("/")[0] for t in tasks}:
        if not uses_reference(s):
            _module(s)  # warm the optunahub cache once in the parent
    ref_files = {"yahpo_lcbench": a.yahpo_reference, "jahs": a.jahs_reference}
    for suite in sorted({t.split("/")[0] for t in tasks} & set(REFERENCES)):
        path = ref_files[suite]
        os.environ[REFERENCES[suite][0]] = os.path.abspath(path)
        if not os.path.exists(path):
            sys.exit(f"ABORT: reference file {path} not found; "
                     "run benchmarks/yahpo_reference.py")
        missing = []
        for t in tasks:
            if t.split("/")[0] == suite:
                try:
                    reference_optimum(t)
                except KeyError:
                    missing.append(t)
        if missing:
            sys.exit(f"ABORT: no reference optimum in {path} for {missing}")
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    known = {c[0] for c in all_configs()}
    names = a.configs or list(DEFAULT_CONFIGS)
    bad = [c for c in names if c not in known]
    if bad:
        sys.exit(f"unknown configs: {bad}")
    checkpoints = tuple(sorted(c for c in set(a.checkpoints) if c <= a.n_trials))
    if a.trace and not a.force:
        no_trace = not os.path.exists(a.trace) or os.path.getsize(a.trace) == 0
        has_rows = os.path.exists(a.out) and os.path.getsize(a.out) > 0
        if no_trace and has_rows:
            sys.exit(
                f"ABORT: {a.out} has runs but trace file {a.trace} is missing; "
                "those runs would be redone. Pass --force to allow this."
            )
    done = clean_output(a.out, checkpoints)
    write_versions(a.out)
    if a.trace:
        os.makedirs(os.path.dirname(a.trace) or ".", exist_ok=True)
        trace_done = clean_trace(a.trace, a.n_trials, done)
        if trace_done != done:
            done = trace_done  # a run is complete only if both files have it
            clean_output(a.out, checkpoints, restrict=done)
    jobs = [
        (t, c, s)
        for s in range(a.seeds) for t in tasks for c in names
        if (t, c, s) not in done
    ]
    print(f"{len(jobs)} runs to do, {len(done)} already done", flush=True)
    new = not os.path.exists(a.out) or os.path.getsize(a.out) == 0
    t0 = time.time()
    tnew = bool(a.trace) and (not os.path.exists(a.trace) or os.path.getsize(a.trace) == 0)
    tfh = open(a.trace, "a", newline="") if a.trace else None
    with open(a.out, "a", newline="") as fh, ProcessPoolExecutor(a.workers) as ex:
        w = csv.DictWriter(fh, FIELDS)
        tw = csv.writer(tfh) if tfh else None
        if new:
            w.writeheader()
        if tw and tnew:
            tw.writerow(TRACE_FIELDS)
        futs = {ex.submit(run_one, t, c, s, a.n_trials, checkpoints): (t, c, s) for t, c, s in jobs}
        n = 0
        errors = 0
        for f in as_completed(futs):
            try:
                rows, trace = f.result()
                w.writerows(rows)
                fh.flush()
                if tw:
                    tw.writerow([*futs[f], trace])
                    tfh.flush()
            except Exception as e:  # keep going, report
                errors += 1
                print(f"ERROR {futs[f]}: {e!r}", file=sys.stderr, flush=True)
            n += 1
            if n % 50 == 0:
                print(f"{n}/{len(jobs)} {time.time() - t0:.0f}s", flush=True)
    if tfh:
        tfh.close()
    print(f"wall_seconds {time.time() - t0:.1f}", flush=True)
    if errors:
        print(f"{errors} runs failed; rerun to resume", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
