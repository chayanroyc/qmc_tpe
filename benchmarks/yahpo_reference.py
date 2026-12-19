"""Reference optimum for surrogate tasks: YAHPO LCBench or JAHS-Bench-201.

Best of (a) uniform random configs at max fidelity and (b) 5 TPE runs.
Run with the yahpo env (Python 3.11) for lcbench, or the conda-jahs env
(Python 3.10) with --suite jahs; see README.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yahpo_suite as ys  # noqa: E402


def sample_random(space, n, rng):
    from optuna.distributions import CategoricalDistribution, FloatDistribution

    cols = {}
    for name, d in space.items():
        if isinstance(d, CategoricalDistribution):
            cols[name] = [d.choices[i] for i in rng.integers(0, len(d.choices), n)]
        elif isinstance(d, FloatDistribution):
            if d.log:
                cols[name] = np.exp(rng.uniform(math.log(d.low), math.log(d.high), n))
            else:
                cols[name] = rng.uniform(d.low, d.high, n)
        elif d.log:  # int, log: same scheme as Optuna (log-uniform over +-0.5, round)
            x = np.exp(rng.uniform(math.log(d.low - 0.5), math.log(d.high + 0.5), n))
            cols[name] = np.clip(np.rint(x), d.low, d.high).astype(int)
        else:
            cols[name] = rng.integers(d.low, d.high + 1, n)
    return [
        {k: (v[i].item() if hasattr(v[i], "item") else v[i]) for k, v in cols.items()}
        for i in range(n)
    ]


def to_unit(d, v):
    """Position of v in [0, 1] on the sampled scale (log if log)."""
    lo, hi = d.low, d.high
    if getattr(d, "log", False):
        return (math.log(v) - math.log(lo)) / (math.log(hi) - math.log(lo))
    return (v - lo) / (hi - lo)


def make_problem(suite, task):
    if suite == "jahs":
        import jahs_suite

        return jahs_suite.JahsProblem(task)
    return ys.YahpoProblem(suite, task)


def list_tasks(suite):
    if suite == "jahs":
        import jahs_suite

        return list(jahs_suite.TASKS)
    return ys.list_instances(suite)


def reference(task, n_random, n_tpe_runs, n_tpe_trials, batch=5000, suite="lcbench"):
    import optuna
    from optuna.distributions import CategoricalDistribution, IntDistribution

    optuna.logging.set_verbosity(optuna.logging.CRITICAL)
    prob = make_problem(suite, task)
    space = prob.search_space
    sgn = 1.0 if prob.maximize else -1.0
    rng = np.random.default_rng(0)
    best_r, best_p = -np.inf, None
    done = 0
    while done < n_random:
        m = min(batch, n_random - done)
        cfgs = sample_random(space, m, rng)
        vals = np.array(prob.evaluate_batch(cfgs)) * sgn
        i = int(vals.argmax())
        if vals[i] > best_r:
            best_r, best_p = float(vals[i]), cfgs[i]
        done += m
    best_t, best_tp = -np.inf, None
    for seed in range(n_tpe_runs):
        study = optuna.create_study(
            sampler=optuna.samplers.TPESampler(seed=seed), direction=prob.directions[0]
        )

        def obj(trial):
            p = {}
            for n, d in space.items():
                if isinstance(d, CategoricalDistribution):
                    p[n] = trial.suggest_categorical(n, list(d.choices))
                elif isinstance(d, IntDistribution):
                    p[n] = trial.suggest_int(n, d.low, d.high, log=d.log)
                else:
                    p[n] = trial.suggest_float(n, d.low, d.high, log=d.log)
            return prob.evaluate(p)

        study.optimize(obj, n_trials=n_tpe_trials)
        v = sgn * study.best_value
        if v > best_t:
            best_t, best_tp = float(v), dict(study.best_params)
    if best_r >= best_t:
        opt, arg = best_r, best_p
    else:
        opt, arg = best_t, best_tp
    at_bound = []
    for n, d in space.items():
        if isinstance(d, CategoricalDistribution):
            continue
        u = to_unit(d, arg[n])
        if u <= 0.01 or u >= 0.99:
            at_bound.append(n)
    return {
        "optimum": sgn * opt,
        "source": f"random{n_random}+tpe{n_tpe_runs}x{n_tpe_trials}",
        "n_random": n_random, "n_tpe_runs": n_tpe_runs, "n_tpe_trials": n_tpe_trials,
        "random_best": sgn * best_r, "tpe_best": sgn * best_t,
        "argmax_params": arg, "at_bound": at_bound,
    }


def versions():
    import importlib.metadata as md

    out = {"python": sys.version.split()[0]}
    for pkg in ("optuna", "numpy", "scipy", "yahpo_gym", "onnxruntime", "jahs_bench_201",
                "xgboost"):
        try:
            out[pkg] = md.version(pkg.replace("_", "-"))
        except md.PackageNotFoundError:
            try:
                out[pkg] = md.version(pkg)
            except md.PackageNotFoundError:
                out[pkg] = None
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", default="lcbench", choices=["lcbench", "jahs"])
    ap.add_argument("--tasks", nargs="+", help="task ids (default: all tasks of the suite)")
    ap.add_argument("--n-random", type=int, default=100_000)
    ap.add_argument("--n-tpe-runs", type=int, default=5)
    ap.add_argument("--n-tpe-trials", type=int, default=300)
    ap.add_argument("--skip-existing", action="store_true",
                    help="skip tasks already present in --out")
    ap.add_argument("--out", default=None, help="default: results/yahpo_reference.json, "
                    "or results/jahs_reference.json with --suite jahs")
    a = ap.parse_args()
    a.out = a.out or ("benchmarks/results/jahs_reference.json" if a.suite == "jahs"
                      else "benchmarks/results/yahpo_reference.json")
    tasks = a.tasks or list_tasks(a.suite)
    res = {}
    if os.path.exists(a.out):
        with open(a.out) as fh:
            res = json.load(fh)
    res["_versions"] = versions()
    res["_budget"] = {"n_random": a.n_random, "n_tpe_runs": a.n_tpe_runs,
                      "n_tpe_trials": a.n_tpe_trials}
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    for t in tasks:
        if a.skip_existing and str(t) in res:
            print(t, "skipped (exists)", flush=True)
            continue
        res[str(t)] = reference(str(t), a.n_random, a.n_tpe_runs, a.n_tpe_trials,
                                suite=a.suite)
        print(t, res[str(t)]["optimum"], res[str(t)]["at_bound"], flush=True)
        tmp = a.out + ".tmp"
        with open(tmp, "w") as fh:
            json.dump(res, fh, indent=1)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, a.out)


if __name__ == "__main__":
    main()
