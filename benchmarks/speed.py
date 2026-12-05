"""Trials needed to match default TPE's result after k trials."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

KS = (25, 50, 100, 200)
SUITE_ORDER = ["hpolib", "hpobench", "bbob_mixint"]
REL_TOL = 1e-9
ABS_TOL = 1e-12
PLOT_K = 100


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("traces", nargs="?", default="benchmarks/results/traces.csv")
    ap.add_argument("--meta", default=None, help="unused; designs are parsed from names")
    ap.add_argument("--out", default="benchmarks/results/speed.md")
    ap.add_argument("--plot", default="benchmarks/results/speed.png")
    a = ap.parse_args()

    rows = {}
    with open(a.traces, newline="") as fh:
        for r in csv.DictReader(fh):
            rows[(r["task"], r["config"], int(r["seed"]))] = np.array(
                [float(x) for x in r["trace"].split(";")]
            )
    configs_all = sorted({k[1] for k in rows})
    configs = sorted(configs_all, key=lambda c: (c != "default",) + (
        (c.split("-")[0], int(c.split("-")[1])) if "-" in c else ("", 0)))
    n_trials = max(len(v) for v in rows.values())
    suite_of = {t: t.split("/")[0] for t in {k[0] for k in rows}}
    notes = []
    tasks = []
    for t in sorted(suite_of):
        miss = [c for c in configs if not any(k[:2] == (t, c) for k in rows)]
        if miss:
            notes.append(f"task {t} dropped: missing configs {miss}")
        else:
            tasks.append(t)
    suites = [s for s in SUITE_ORDER if any(suite_of[t] == s for t in tasks)]
    ks = [k for k in KS if k <= n_trials]
    seeds = {(t, c): sorted(k[2] for k in rows if k[:2] == (t, c)) for t in tasks for c in configs}
    for (t, c), sd in seeds.items():
        if len(sd) != max(len(v) for v in seeds.values()):
            notes.append(f"seed count differs: {t} {c} has {len(sd)}")

    # tries[k][(t, c)] -> array over seeds; reached likewise
    tries, reached = {}, {}
    for k in ks:
        for t in tasks:
            d = np.array([rows[(t, "default", s)][k - 1] for s in seeds[(t, "default")]])
            target = float(np.sort(d)[len(d) // 2])  # upper median
            tol = max(ABS_TOL, REL_TOL * abs(target))
            for c in configs:
                tr, rc = [], []
                for s in seeds[(t, c)]:
                    hit = np.nonzero(rows[(t, c, s)] <= target + tol)[0]
                    if len(hit):
                        tr.append(hit[0] + 1)
                        rc.append(True)
                    else:
                        tr.append(n_trials + 1)
                        rc.append(False)
                tries[(k, t, c)] = np.array(tr)
                reached[(k, t, c)] = np.array(rc)

    def by_suite(vals_by_task, fn=np.mean):
        """Per-suite aggregate, then overall = mean of suites (equal weights)."""
        res = {s: fn([vals_by_task[t] for t in tasks if suite_of[t] == s]) for s in suites}
        return res, float(np.mean(list(res.values())))

    out = [
        "# Speed to target",
        "",
        "1. Per task, the target for k is the upper median of default TPE's best-so-far oracle regret after k trials over seeds (the sorted value at index n_seeds // 2, the 11th smallest of 20). At least half of default's runs reach it by trial k.",
        "2. For each run, tries to target is the first trial (1-based) whose best-so-far oracle regret is at most the target plus max(1e-12, 1e-9 * target).",
        f"3. A run that never reaches the target within {n_trials} trials is censored and counts as {n_trials + 1}. Success rate is the share of runs that reach the target at any trial within {n_trials} (not only within k).",
        "4. Median tries is taken over seeds per task, then averaged over tasks per suite; overall is the mean of the suite values (suites weighted equally).",
        "5. Speed-up per task is default median tries divided by config median tries; summaries are geometric means. random-10 uses the same kind of start as default, so its speed-up (about 1.13 overall at k=100, and 0.86 on bbob_mixint at k=25) shows the size of seed noise.",
        "",
    ]
    if notes:
        out += ["## WARNINGS", ""] + [f"- {n}" for n in notes] + [""]
    out += [f"Tasks used: " + ", ".join(f"{s}: {sum(suite_of[t] == s for t in tasks)}" for s in suites), ""]

    overall_tries = {}
    for k in ks:
        out += [f"## Target: default's upper-median result after {k} trials", ""]
        rows_a, rows_b = [], []
        for c in configs:
            succ = {s: float(np.mean(np.concatenate(
                [reached[(k, t, c)] for t in tasks if suite_of[t] == s]))) for s in suites}
            med = {t: float(np.median(tries[(k, t, c)])) for t in tasks}
            ms, mo = by_suite(med)
            overall_tries[(k, c)] = mo
            so = float(np.mean(list(succ.values())))
            rows_a.append([c, f"{so:.2f}"] + [f"{succ[s]:.2f}" for s in suites]
                          + [f"{mo:.1f}"] + [f"{ms[s]:.1f}" for s in suites])
            ratio = {t: float(np.median(tries[(k, t, "default")]) / np.median(tries[(k, t, c)]))
                     for t in tasks}
            gm = {s: float(np.exp(np.mean(np.log([ratio[t] for t in tasks if suite_of[t] == s]))))
                  for s in suites}
            sh = {s: float(np.mean([ratio[t] > 1 for t in tasks if suite_of[t] == s])) for s in suites}
            go = float(np.exp(np.mean(np.log(list(gm.values())))))
            rows_b.append([c, f"{go:.2f}"] + [f"{gm[s]:.2f}" for s in suites]
                          + [f"{np.mean(list(sh.values())):.2f}"] + [f"{sh[s]:.2f}" for s in suites])
        out += ["### Success rate and median tries to target", "",
                md_table(["config", "success (overall)"] + [f"success {s}" for s in suites]
                         + ["tries (overall)"] + [f"tries {s}" for s in suites], rows_a), "",
                "### Speed-up vs default (geometric mean of default/config median tries)", "",
                md_table(["config", "speed-up (overall)"] + [f"speed-up {s}" for s in suites]
                         + ["share tasks > 1 (overall)"] + [f"share > 1 {s}" for s in suites], rows_b), ""]
    with open(a.out, "w") as fh:
        fh.write("\n".join(out) + "\n")

    if PLOT_K in ks:
        fig, ax = plt.subplots(figsize=(5.5, 4))
        for design, mk in (("sobol", "o"), ("lhs", "s"), ("random", "^")):
            pts = sorted((int(c.split("-")[1]), overall_tries[(PLOT_K, c)])
                         for c in configs if c.startswith(design + "-"))
            if pts:
                ax.plot(*zip(*pts), marker=mk, label=design)
        ax.axhline(overall_tries[(PLOT_K, "default")], color="k", ls="--", label="default TPE")
        ax.set_xscale("log", base=2)
        ax.set_xlabel("n_init")
        ax.set_ylabel("tries needed to match default's result after 100 tries")
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(a.plot, dpi=150)
    print("wrote", a.out, a.plot)


if __name__ == "__main__":
    main()
