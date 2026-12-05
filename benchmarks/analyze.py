"""Summarize benchmark results: ranks, bootstrap CIs, Friedman, Mann-Whitney."""

from __future__ import annotations

import argparse
import csv
import zlib
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

ANYTIME = {10, 25}
SUITE_ORDER = ["hpolib", "hpobench", "bbob_mixint"]
N_BOOT = 2000
PLOT_CPS = (50, 100, 200)
TEST_CPS = (50, 100, 200)
ALPHA = 0.05
MIN_TASKS_FRIEDMAN = 8


def load(path):
    """Return metric dicts, config meta, suite per task. Dedup keeps the last row."""
    rows = {}
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            rows[(r["task"], r["config"], int(r["seed"]), int(r["checkpoint"]))] = r
    prim = defaultdict(dict)  # (task, config, cp) -> {seed: oracle regret}
    sec = defaultdict(dict)  # same, incumbent regret
    meta, suite_of = {}, {}
    for (t, c, seed, cp), r in rows.items():
        prim[(t, c, cp)][seed] = float(r["oracle_regret"])
        sec[(t, c, cp)][seed] = float(r["regret"])
        meta[c] = (r["design"], int(r["n_init"]))
        suite_of[t] = r["suite"]
    return prim, sec, meta, suite_of


def holm(p):
    p = np.asarray(p, float)
    order = np.argsort(p)
    adj = np.empty_like(p)
    run = 0.0
    m = len(p)
    for i, idx in enumerate(order):
        run = max(run, (m - i) * p[idx])
        adj[idx] = min(1.0, run)
    return adj


def label(cp):
    return f"{cp} (anytime only)" if cp in ANYTIME else str(cp)


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def rng_for(*parts):
    return np.random.default_rng(zlib.crc32("|".join(map(str, parts)).encode()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="?", default="benchmarks/results/raw.csv")
    ap.add_argument("--summary", default="benchmarks/results/summary.md")
    ap.add_argument("--plot", default="benchmarks/results/rank_vs_ninit.png")
    a = ap.parse_args()

    prim, sec, meta, suite_of = load(a.csv)
    configs = sorted(meta, key=lambda c: (c != "default", meta[c][0], meta[c][1]))
    cps = sorted({k[2] for k in prim})
    all_tasks = sorted({k[0] for k in prim})
    warnings_out = []

    # Drop tasks lacking any config at any checkpoint.
    tasks = []
    for t in all_tasks:
        missing = [c for c in configs for cp in cps if (t, c, cp) not in prim]
        if missing:
            warnings_out.append(f"task {t} dropped: missing {len(missing)} (config, checkpoint) cells")
        else:
            tasks.append(t)
    # Seed counts
    counts = {(t, c): len(prim[(t, c, cps[-1])]) for t in tasks for c in configs}
    mx = max(counts.values()) if counts else 0
    for (t, c), n in sorted(counts.items()):
        if n != mx:
            warnings_out.append(f"seed count differs: {t} {c} has {n}, max is {mx}")
    for w in warnings_out:
        print("WARNING:", w)

    suites = [s for s in SUITE_ORDER if any(suite_of[t] == s for t in tasks)]
    tasks_in = {s: [t for t in tasks if suite_of[t] == s] for s in suites}

    def make_ranks(reg):
        med, rank = {}, {}
        for cp in cps:
            for t in tasks:
                m = np.array([np.median(list(reg[(t, c, cp)].values())) for c in configs])
                med[(t, cp)] = m
                rank[(t, cp)] = stats.rankdata(m, method="average")
        return med, rank

    def suite_avg(rank, cp, s, idx=None):
        ts = tasks_in[s]
        if idx is not None:
            ts = [ts[i] for i in idx]
        return np.mean([rank[(t, cp)] for t in ts], axis=0)

    def overall_avg(rank, cp, rng=None):
        parts = []
        for s in suites:
            n = len(tasks_in[s])
            idx = rng.integers(0, n, n) if rng is not None else None
            parts.append(suite_avg(rank, cp, s, idx))
        return np.mean(parts, axis=0)

    def cis(rank, cp):
        out = {}
        rng = rng_for("overall", cp)
        bs = np.array([overall_avg(rank, cp, rng) for _ in range(N_BOOT)])
        out["overall"] = np.percentile(bs, [2.5, 97.5], axis=0)
        for s in suites:
            rng = rng_for(s, cp)
            n = len(tasks_in[s])
            bs = np.array([suite_avg(rank, cp, s, rng.integers(0, n, n)) for _ in range(N_BOOT)])
            out[s] = np.percentile(bs, [2.5, 97.5], axis=0)
        return out

    out = ["# Benchmark summary", ""]
    used = ", ".join(f"{s}: {len(tasks_in[s])}" for s in suites)
    out += [
        f"Source: `{a.csv}`. Tasks used: {used} (total {len(tasks)} of {len(all_tasks)} found). "
        f"Seeds per cell (max): {mx}. Configs: {len(configs)}.",
        "Primary metric: oracle regret (best true value among all evaluated configs, "
        "distance from the optimum). Secondary: incumbent regret (true value of the "
        "best observed config). For bbob_mixint the two are identical.",
        "Rank 1 = lowest median regret; ties get average ranks. Overall = mean of the "
        "suite averages (suites weighted equally). CI = 95% bootstrap over tasks "
        f"({N_BOOT} resamples, fixed seed per suite and checkpoint). "
        "Checkpoints 10 and 25 are anytime only.",
        "",
    ]
    if warnings_out:
        out += ["## WARNINGS", ""] + [f"- {w}" for w in warnings_out] + [""]

    if not tasks:
        out += ["No task has all configs; nothing to report.", ""]
        open(a.summary, "w").write("\n".join(out) + "\n")
        return

    med_p, rank_p = make_ranks(prim)
    _, rank_s = make_ranks(sec)

    for title, rank, with_ci in (("Primary: oracle regret", rank_p, True),
                                 ("Secondary: incumbent regret", rank_s, False)):
        for cp in cps:
            out += [f"## {title}, average rank at checkpoint {label(cp)}", ""]
            header = ["config"] + suites + ["overall"] + (["overall 95% CI"] if with_ci else [])
            avgs = {s: suite_avg(rank, cp, s) for s in suites}
            ov = overall_avg(rank, cp)
            ci = cis(rank, cp)["overall"] if with_ci else None
            rows = []
            for i, c in enumerate(configs):
                row = [c] + [f"{avgs[s][i]:.2f}" for s in suites] + [f"{ov[i]:.2f}"]
                if with_ci:
                    row.append(f"[{ci[0][i]:.2f}, {ci[1][i]:.2f}]")
                rows.append(row)
            out += [md_table(header, rows), ""]

    last = cps[-1]
    out += [f"## Friedman test per suite at checkpoint {last} (primary metric)", ""]
    rows = []
    for s in suites:
        ts = tasks_in[s]
        if len(ts) < MIN_TASKS_FRIEDMAN:
            rows.append([s, len(ts), "too few tasks for Friedman", "-"])
            continue
        data = np.array([med_p[(t, last)] for t in ts])
        stat, p = stats.friedmanchisquare(*[data[:, j] for j in range(data.shape[1])])
        rows.append([s, len(ts), f"{stat:.2f}", f"{p:.4g}"])
    out += [md_table(["suite", "tasks", "statistic", "p"], rows), ""]

    # Mann-Whitney vs default, Holm separately per checkpoint
    out += [
        "## Win / tie / loss vs default (primary metric)",
        "",
        "Per task: two-sided Mann-Whitney U on seed regrets, Holm correction within each "
        f"checkpoint across tasks x configs, alpha {ALPHA}. Checkpoints 10 and 25 are "
        "excluded. Win = significantly lower regret than default; loss = significantly "
        "higher; else tie. Cells are win/tie/loss counted over tasks. With few seeds the "
        "test has little power, so ties dominate.",
        "",
    ]
    if "default" not in configs:
        out += ["No `default` config in the data; tests skipped.", ""]
    for cp in [c for c in TEST_CPS if c in cps] if "default" in configs else []:
        tests = []
        for t in tasks:
            d = list(prim[(t, "default", cp)].values())
            for c in configs:
                if c == "default":
                    continue
                x = list(prim[(t, c, cp)].values())
                try:
                    p = stats.mannwhitneyu(x, d, alternative="two-sided").pvalue
                except ValueError:
                    p = 1.0
                tests.append((t, c, 1.0 if np.isnan(p) else p, np.median(x) - np.median(d)))
        adj = holm([x[2] for x in tests])
        wtl = defaultdict(lambda: [0, 0, 0])
        for (t, c, p, dm), pa in zip(tests, adj):
            k = (suite_of[t], c)
            if pa < ALPHA and dm < 0:
                wtl[k][0] += 1
            elif pa < ALPHA and dm > 0:
                wtl[k][2] += 1
            else:
                wtl[k][1] += 1
        out += [f"### Checkpoint {cp} ({len(tests)} tests)", ""]
        rows = []
        for c in configs:
            if c == "default":
                continue
            tot = [0, 0, 0]
            row = [c]
            for s in suites:
                w = wtl[(s, c)]
                tot = [x + y for x, y in zip(tot, w)]
                row.append("{}/{}/{}".format(*w))
            row.append("{}/{}/{}".format(*tot))
            rows.append(row)
        out += [md_table(["config"] + suites + ["total"], rows), ""]

    with open(a.summary, "w") as fh:
        fh.write("\n".join(out) + "\n")

    # Plot: overall average rank (primary) vs n_init per design.
    plot_cps = [cp for cp in PLOT_CPS if cp in cps]
    if not plot_cps:
        print("WARNING: none of the plot checkpoints present; plot skipped")
        return
    fig, axes = plt.subplots(1, len(plot_cps), figsize=(4.2 * len(plot_cps), 3.6),
                             sharey=True, squeeze=False)
    handles = {}
    for ax, cp in zip(axes[0], plot_cps):
        ov = overall_avg(rank_p, cp)
        for design, mk in (("sobol", "o"), ("lhs", "s"), ("random", "^")):
            pts = sorted((meta[c][1], ov[i]) for i, c in enumerate(configs)
                         if meta[c][0] == design)
            if not pts:
                continue
            (ln,) = ax.plot(*zip(*pts), marker=mk, label=design)
            handles[design] = ln
        if "default" in configs:
            ln = ax.axhline(ov[configs.index("default")], color="k", ls="--",
                            label="default TPE")
            handles["default TPE"] = ln
        else:
            print("WARNING: no default config; baseline line skipped")
        ax.set_xscale("log", base=2)
        ax.set_xlabel("n_init")
        ax.set_title(f"after {cp} trials")
    axes[0][0].set_ylabel("average rank (lower is better)")
    if handles:
        axes[0][-1].legend(handles.values(), handles.keys(), fontsize=8)
    fig.tight_layout()
    fig.savefig(a.plot, dpi=150)
    print("wrote", a.summary, a.plot)


if __name__ == "__main__":
    main()
