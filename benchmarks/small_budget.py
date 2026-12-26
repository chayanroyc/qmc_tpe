"""Small-budget analysis: space-filling vs random startup of the same size."""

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

SUITE_ORDER = ["hpolib", "hpobench", "bbob_mixint", "yahpo_lcbench", "jahs"]
REFERENCE_SUITES = ("yahpo_lcbench", "jahs")  # regret from a stored reference optimum
START_KS = (4, 8, 16)
KS = (4, 8, 16)
DESIGNS = ("sobol", "lhs")
FLOOR = 1e-12
N_BOOT = 2000
N_BOOT_SEEDS = 500
RANK_CPS = (20, 30, 50, 100, 200)
LONG_CPS = (50, 100, 200)  # reported together once a run goes past 50 trials


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def rng_for(*parts):
    return np.random.default_rng(zlib.crc32("|".join(map(str, parts)).encode()))


def wilcoxon_p(x):
    n = len(x)
    if n == 0 or not np.any(x != 0):
        return 1.0
    method = "exact" if n <= 25 else "approx"
    try:
        return float(stats.wilcoxon(x, zero_method="zsplit", method=method).pvalue)
    except (ValueError, NotImplementedError):
        try:
            return float(stats.wilcoxon(x, zero_method="zsplit", method="approx").pvalue)
        except ValueError:
            return 1.0


def summarize(effects, floored, *key):
    """effects: array over tasks. floored: number of tasks with an arm at the floor."""
    x = np.asarray(effects, float)
    n = len(x)
    if n == 0:
        return None
    rng = rng_for(*key)
    boots = x[rng.integers(0, n, (N_BOOT, n))].mean(axis=1)
    ci_lo, ci_hi = np.percentile(boots, [2.5, 97.5])
    return (float(x.mean()), float(ci_lo), float(ci_hi), wilcoxon_p(x),
            float(np.mean(x > 0)), n, float(np.median(x)), int(floored))


def fmt(sm):
    if sm is None:
        return "-"
    m, lo, hi, p, sh, n, md, fl = sm
    return (f"mean {m:+.3f} [{lo:+.3f}, {hi:+.3f}], median {md:+.3f}, p={p:.3g}, "
            f"share>0={sh:.2f}, floored={fl} (n={n})")


def holm(pvals):
    """Holm step-down adjusted p-values, same order as input."""
    m = len(pvals)
    order = np.argsort(pvals)
    adj = np.empty(m)
    run = 0.0
    for i, j in enumerate(order):
        run = max(run, (m - i) * pvals[j])
        adj[j] = min(1.0, run)
    return adj


def auc_less(design, rand):
    """P(design < random) over all seed pairs, ties count 0.5 (Mann-Whitney AUC)."""
    d = np.asarray(design, float)[:, None]
    r = np.asarray(rand, float)[None, :]
    return float(np.mean((d < r) + 0.5 * (d == r)))


def p_note(suites, tin):
    notes = []
    for s in suites:
        n = len(tin[s])
        if n <= 5:
            notes.append(f"{s}: with {n} tasks the smallest possible two-sided Wilcoxon p is "
                         f"{2 / 2 ** n:.3f}, so it cannot reach 0.05.")
    return notes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw", nargs="?", default="benchmarks/results/small_raw.csv")
    ap.add_argument("traces", nargs="?", default="benchmarks/results/small_traces.csv")
    ap.add_argument("--summary", default="benchmarks/results/small_summary.md")
    ap.add_argument("--plot", default="benchmarks/results/small_effects.png")
    a = ap.parse_args()

    rows = {}
    with open(a.raw, newline="") as fh:
        for r in csv.DictReader(fh):
            rows[(r["task"], r["config"], int(r["seed"]), int(r["checkpoint"]))] = r
    reg = defaultdict(dict)  # (task, config, cp) -> {seed: oracle regret}
    suite_of = {}
    # Pre-registered final-reference rule (reference suites, maximization): applied once,
    # before any statistics. final = max(stored reference, best oracle_best_true seen
    # over all rows of the task); regrets are then measured from final.
    stored_ref, best_seen = {}, {}
    for (t, c, s, cp), r in rows.items():
        suite_of[t] = r["suite"]
        if r["suite"] in REFERENCE_SUITES:
            stored_ref[t] = float(r["optimum"])
            best_seen[t] = max(best_seen.get(t, -np.inf), float(r["oracle_best_true"]))
    trace = {}
    with open(a.traces, newline="") as fh:
        for r in csv.DictReader(fh):
            trace[(r["task"], r["config"], int(r["seed"]))] = np.array(
                [float(x) for x in r["trace"].split(";")])
    # trace = optimum - oracle (maximize): best oracle value seen = optimum - min(trace)
    best_trace = {}
    for (t, c, s), tr in trace.items():
        if t in stored_ref:
            best_trace[t] = max(best_trace.get(t, -np.inf), stored_ref[t] - float(tr.min()))
    final_opt = {t: max(stored_ref[t], best_seen[t], best_trace.get(t, -np.inf))
                 for t in stored_ref}
    raised = {t: final_opt[t] - stored_ref[t] for t in stored_ref}
    for t in sorted(raised):
        print(f"reference raised {t}: {raised[t]:.6g}")
    for (t, c, s, cp), r in rows.items():
        if t in final_opt:
            v = final_opt[t] - float(r["oracle_best_true"])
            if v < -1e-9:
                raise ValueError(f"negative regret {v} for {(t, c, s, cp)} after reference update")
            reg[(t, c, cp)][s] = max(v, 0.0)
        else:
            reg[(t, c, cp)][s] = float(r["oracle_regret"])
    for k in list(trace):
        if k[0] in raised:
            tr = trace[k] + raised[k[0]]
            if tr.min() < -1e-9:
                raise ValueError(f"negative trace value {tr.min()} for {k} after reference update")
            trace[k] = np.maximum(tr, 0.0)

    configs = sorted({k[1] for k in reg})
    cps = sorted({k[2] for k in reg})
    notes = []
    # Per task: seeds where every config has every checkpoint and a trace.
    seeds_ok = {}
    for t in sorted(suite_of):
        per_cfg = []
        for c in configs:
            ok = {sd for (tt, cc, sd, cp) in rows if tt == t and cc == c}
            ok = {sd for sd in ok
                  if all((t, c, sd, cp) in rows for cp in cps) and (t, c, sd) in trace}
            per_cfg.append(ok)
        common = set.intersection(*per_cfg) if per_cfg else set()
        seeds_ok[t] = sorted(common)
    maxs = max((len(v) for v in seeds_ok.values()), default=0)
    tasks = []
    for t in sorted(seeds_ok):
        if 20 not in cps:
            break
        if not seeds_ok[t]:
            notes.append(f"task {t} dropped: no seed complete for every config and checkpoint")
        else:
            tasks.append(t)
            if len(seeds_ok[t]) < maxs:
                notes.append(f"task {t} uses {len(seeds_ok[t])} common seeds (max seen {maxs})")
    suites = [s for s in SUITE_ORDER if any(suite_of[t] == s for t in tasks)]
    tin = {s: [t for t in tasks if suite_of[t] == s] for s in suites}
    nseeds = min((len(seeds_ok[t]) for t in tasks), default=0)
    # Restrict to common seeds.
    reg = {(t, c, cp): {sd: reg[(t, c, cp)][sd] for sd in seeds_ok[t]}
           for t in tasks for c in configs for cp in cps}

    def med(t, c, cp):
        return float(np.median(list(reg[(t, c, cp)].values())))

    def per_task(pairs, cp):
        keys, aucs, ps = [], [], []
        for t, c, ref in pairs:
            x = list(reg[(t, c, cp)].values())
            y = list(reg[(t, ref, cp)].values())
            keys.append((t, c, ref))
            aucs.append(auc_less(x, y))
            ps.append(float(stats.mannwhitneyu(x, y, alternative="two-sided").pvalue))
        adj = holm(np.array(ps))
        return [[t, c, ref, f"{a_:.3f}", f"{p_:.3g}", f"{q:.3g}"]
                for (t, c, ref), a_, p_, q in zip(keys, aucs, ps, adj)]

    hdr = ["task", "config", "compared with", "AUC", "p", "p_holm"]

    def across_tasks(suite, pairs, cp):
        """One row per (config, reference) pair; Holm over the rows of this table."""
        sms, aucs = [], []
        for c, ref in pairs:
            meds = [(med(t, ref, cp), med(t, c, cp)) for t in tin[suite]]
            eff = [np.log(max(r_, FLOOR) / max(c_, FLOOR)) for r_, c_ in meds]
            sms.append(summarize(eff, sum(min(m) <= FLOOR for m in meds), "long", cp, suite, c, ref))
            aucs.append(np.mean([auc_less(list(reg[(t, c, cp)].values()),
                                          list(reg[(t, ref, cp)].values())) for t in tin[suite]]))
        adj = holm(np.array([sm[3] for sm in sms]))
        return [[c, ref, fmt(sm), f"{a_:.3f}", f"{q:.3g}"]
                for (c, ref), sm, a_, q in zip(pairs, sms, aucs, adj)]

    # AUC cache
    auc_cache = {}
    byrun = defaultdict(list)
    for (t, c, sd), tr in trace.items():
        if t in seeds_ok and sd in set(seeds_ok[t]):
            byrun[(t, c)].append(tr)

    def auc_med(t, c, B):
        key = (t, c, B)
        if key not in auc_cache:
            auc_cache[key] = float(np.median([np.mean(np.log(tr[:B] + FLOOR)) for tr in byrun[(t, c)]]))
        return auc_cache[key]

    def end_med(t, c, B):
        return float(np.median([tr[B - 1] for tr in byrun[(t, c)]]))

    out = [
        "# Small-budget summary", "",
        "Question (pre-specified, primary): at a tiny budget, does an evenly spread startup beat a random startup of the SAME size? "
        "Primary: oracle regret at 20 trials, effect = ln(median regret of random-k / median regret of sobol-k or lhs-k), k = 4, 8, 16. "
        "Positive = evenly spread is better. Medians are over seeds and floored at 1e-12 before the log. "
        "Across tasks, per suite: mean effect, bootstrap 95% CI over tasks (seeded), Wilcoxon signed-rank p over tasks, share of tasks with effect > 0. "
        "No pooling across suites; hpolib is not used for a headline. "
        "Floored tasks (either arm's median regret at the 1e-12 floor) give effects near +/-27.6; the median effect and the floored count are shown next to each mean. "
        "Wilcoxon: zsplit zeros, exact for <= 25 tasks, normal approximation otherwise.",
        f"Verified seeds per cell (min over tasks, common to all configs): {nseeds}. Tasks used: " + ", ".join(f"{s}: {len(tin[s])}" for s in suites) + ".", "",
    ]
    if notes:
        out += ["## WARNINGS", ""] + [f"- {n}" for n in notes] + [""]

    prim = {}  # (suite, design, k) -> summary
    if 20 in cps:
        out += ["## PRIMARY: oracle regret at 20 trials", ""]
        for s in suites:
            for d in DESIGNS:
                for k in KS:
                    eff = [np.log(max(med(t, f"random-{k}", 20), FLOOR) / max(med(t, f"{d}-{k}", 20), FLOOR))
                           for t in tin[s]]
                    fl = sum(min(med(t, f"random-{k}", 20), med(t, f"{d}-{k}", 20)) <= FLOOR
                             for t in tin[s])
                    prim[(s, d, k)] = summarize(eff, fl, "prim", s, d, k)
        # Holm across suites with more than 5 tasks, per (design, k)
        p_holm = {}
        for d in DESIGNS:
            for k in KS:
                big = [s for s in suites if len(tin[s]) > 5 and prim[(s, d, k)] is not None]
                if big:
                    adj = holm(np.array([prim[(s, d, k)][3] for s in big]))
                    for s, a_ in zip(big, adj):
                        p_holm[(s, d, k)] = float(a_)
        rws = [[s, d, k, fmt(prim[(s, d, k)]),
                f"{p_holm[(s, d, k)]:.3g}" if (s, d, k) in p_holm else "-"]
               for s in suites for d in DESIGNS for k in KS]
        out += [md_table(["suite", "design", "k", "effect vs random-k", "p_holm"], rws), ""]
        out += ["p_holm: Holm adjustment across suites with more than 5 tasks, per (design, k); "
                "'-' for suites with 5 or fewer tasks.", ""]
        out += [f"Note: {n}" for n in p_note(suites, tin)] + [""]
        if raised:
            out += ["Final-reference rule (yahpo_lcbench, jahs): per task, optimum = max(stored reference, best "
                    "oracle_best_true over all rows); amount raised: "
                    + ", ".join(f"{t}: {v:.4g}" for t, v in sorted(raised.items())) + ".", ""]

        out += ["## ROBUSTNESS (rank-based, no optimum needed): P(design-k regret < random-k regret) at 20 trials", "",
                "Mann-Whitney AUC over all seed pairs per task, ties count 0.5. 0.5 = no difference; above 0.5 = evenly spread better. "
                "Cells: mean AUC over tasks; tasks with AUC > 0.5.", ""]
        rws = []
        for s in suites:
            for d in DESIGNS:
                for k in KS:
                    aucs = [auc_less(list(reg[(t, f"{d}-{k}", 20)].values()),
                                     list(reg[(t, f"random-{k}", 20)].values())) for t in tin[s]]
                    rws.append([s, d, k, f"{np.mean(aucs):.3f}",
                                f"{sum(a_ > 0.5 for a_ in aucs)}/{len(aucs)}"])
        out += [md_table(["suite", "design", "k", "mean AUC", "tasks AUC>0.5"], rws), ""]

        small = [s for s in suites if len(tin[s]) <= 5]
        if small:
            out += ["## PER TASK (suites with 5 or fewer tasks)", "",
                    "Too few tasks for a test across tasks, so each task is tested on its own seeds. "
                    "AUC = P(row config regret < compared config regret) over all seed pairs, ties 0.5; "
                    "above 0.5 = row config better. p: two-sided Mann-Whitney U over seeds. "
                    "p_holm: Holm across all rows of the same table.", ""]

            pairs = [(t, f"{d}-{k}", f"random-{k}")
                     for s in small for t in tin[s] for d in DESIGNS for k in KS]
            out += ["### (a) evenly spread vs random start of the same size, at 20 trials", "",
                    md_table(hdr, per_task(pairs, 20)), ""]
            if "default" in configs:
                for cp in [c for c in (20, 50) if c in cps]:
                    pairs = [(t, c, "default") for s in small for t in tin[s]
                             for c in configs if c != "default"]
                    out += [f"### (b) each config vs default TPE, at {cp} trials", "",
                            md_table(hdr, per_task(pairs, cp)), ""]
    else:
        out += ["Checkpoint 20 missing; primary skipped.", ""]

    if any(k in cps for k in START_KS):
        out += ["## START-ONLY: regret at trial k (design alone, before TPE)", "",
                "Effect = ln(median regret random-k / median regret design-k) at checkpoint k. Positive = evenly spread better.", ""]
        for k in START_KS:
            if k not in cps:
                out += [f"Checkpoint {k} absent; skipped.", ""]
                continue
            rws = []
            for s in suites:
                for d in DESIGNS:
                    eff = [np.log(max(med(t, f"random-{k}", k), FLOOR) / max(med(t, f"{d}-{k}", k), FLOOR))
                           for t in tin[s]]
                    fl = sum(min(med(t, f"random-{k}", k), med(t, f"{d}-{k}", k)) <= FLOOR
                             for t in tin[s])
                    rws.append([s, d, fmt(summarize(eff, fl, "start", k, s, d))])
            out += [f"Checkpoint {k}", "", md_table(["suite", "design", f"effect vs random-{k}"], rws), ""]

    for B in (20, 50):
        if not trace or B > min(len(v) for v in trace.values()):
            continue  # no traces, or runs shorter than B
        out += [f"## CO-PRIMARY: regret over the whole run, AUC to trial {B}", "",
                "Per run, AUC = mean over trials 1..B of ln(oracle regret + 1e-12). Effect = median AUC(random-k) minus median AUC(design-k) per task; positive = evenly spread is better.", ""]
        rws = []
        for s in suites:
            for d in DESIGNS:
                for k in KS:
                    eff = [auc_med(t, f"random-{k}", B) - auc_med(t, f"{d}-{k}", B) for t in tin[s]]
                    fl = sum(min(end_med(t, f"random-{k}", B), end_med(t, f"{d}-{k}", B)) <= FLOOR
                             for t in tin[s])
                    rws.append([s, d, k, fmt(summarize(eff, fl, "auc", B, s, d, k))])
        out += [md_table(["suite", "design", "k", "effect vs random-k"], rws), ""]
        out += ["Floored here means the median regret at trial B is at the floor for either arm.", ""]
        out += [f"Note: {n}" for n in p_note(suites, tin)] + [""]

    if max(cps, default=0) > 50:
        out += ["## LONGER RUNS (rules fixed before the results were seen)", "",
                "Two questions, judged at 200 trials; earlier budgets show the trend. "
                "(a) Does a start of 4, 8 or 16 differ from default TPE? "
                "(b) Does an evenly spread start beat a random start of the same size? "
                "Clear = p_holm < 0.05, with Holm over all rows of one table. "
                "Suites with more than 5 tasks: effect = ln(median regret of the compared config / median regret of the row config), "
                "Wilcoxon over tasks, and mean AUC over tasks. Suites with 5 or fewer tasks: each task on its own seeds, "
                "Mann-Whitney U. Positive effect or AUC above 0.5 = row config better. "
                "Rule for the default: change 10 to 4 only if lhs-4 is clearly better than default TPE on LCBench "
                "and not clearly worse on any JAHS task, both at 200 trials.", ""]
        same = [(f"{d}-{k}", f"random-{k}") for d in DESIGNS for k in KS]
        questions = [("(b) evenly spread vs random start of the same size", same)]
        if "default" in configs:
            questions.insert(0, ("(a) each config vs default TPE",
                                 [(c, "default") for c in configs if c != "default"]))
        for title, pairs in questions:
            for cp in [c for c in LONG_CPS if c in cps]:
                for s in suites:
                    out += [f"### {title}, {s}, at {cp} trials", ""]
                    if len(tin[s]) > 5:
                        out += [md_table(["config", "compared with", "effect", "mean AUC", "p_holm"],
                                         across_tasks(s, pairs, cp)), ""]
                    else:
                        out += [md_table(hdr, per_task([(t, c, r) for t in tin[s] for c, r in pairs], cp)), ""]

    out += ["## EXPLORATORY (not pre-specified)", ""]
    others = [c for c in configs if c != "default"]
    if "default" in configs:
        out += ["### (a) vs default: ln(median default regret / median config regret), positive = config better", ""]
        for cp in (20, 50, 100, 200):
            if cp not in cps:
                continue
            rws = []
            for s in suites:
                for c in others:
                    eff = [np.log(max(med(t, "default", cp), FLOOR) / max(med(t, c, cp), FLOOR)) for t in tin[s]]
                    fl = sum(min(med(t, "default", cp), med(t, c, cp)) <= FLOOR for t in tin[s])
                    rws.append([s, c, fmt(summarize(eff, fl, "def", cp, s, c))])
            out += [f"Checkpoint {cp}", "", md_table(["suite", "config", "effect vs default"], rws), ""]
            out += [f"Note: {n}" for n in p_note(suites, tin)] + [""]

    out += ["### (b) average rank of all configs by median regret, checkpoints >= 16, per suite (rank 1 = best)", ""]
    for cp in [c for c in RANK_CPS if c in cps]:
        rws = []
        rk = {s: np.mean([stats.rankdata([med(t, c, cp) for c in configs]) for t in tin[s]], axis=0)
              for s in suites}
        for i, c in enumerate(configs):
            rws.append([c] + [f"{rk[s][i]:.2f}" for s in suites])
        out += [f"Checkpoint {cp}", "", md_table(["config"] + suites, rws), ""]

    out += ["### (c) reliability: ln(p90 regret of random-k / p90 of design-k) at equal k", "",
            "Per task, p90 over seeds with a bootstrap CI over seeds. Cells: mean ln ratio over tasks; tasks whose CI is entirely above 0 (design more reliable) / entirely below 0.", ""]
    for cp in [c for c in (20, 50, 100, 200) if c in cps]:
        rws = []
        for s in suites:
            for d in DESIGNS:
                for k in KS:
                    ratios, up, down = [], 0, 0
                    for t in tin[s]:
                        x = np.array(list(reg[(t, f"random-{k}", cp)].values()))
                        y = np.array(list(reg[(t, f"{d}-{k}", cp)].values()))
                        rng = rng_for("rel", cp, t, d, k)
                        bx = np.percentile(x[rng.integers(0, len(x), (N_BOOT_SEEDS, len(x)))], 90, axis=1)
                        by = np.percentile(y[rng.integers(0, len(y), (N_BOOT_SEEDS, len(y)))], 90, axis=1)
                        lr = np.log(np.maximum(bx, FLOOR) / np.maximum(by, FLOOR))
                        ci_lo, ci_hi = np.percentile(lr, [2.5, 97.5])
                        ratios.append(np.log(max(np.percentile(x, 90), FLOOR) / max(np.percentile(y, 90), FLOOR)))
                        up += ci_lo > 0
                        down += ci_hi < 0
                    rws.append([s, d, k, f"{np.mean(ratios):+.3f}", f"{up}/{down} of {len(tin[s])}"])
        out += [f"Checkpoint {cp}", "", md_table(["suite", "design", "k", "mean ln ratio", "CI above 0 / below 0"], rws), ""]

    with open(a.summary, "w") as fh:
        fh.write("\n".join(out) + "\n")

    if prim:
        fig, axes = plt.subplots(1, len(suites), figsize=(4.3 * len(suites), 3.8), sharey=True, squeeze=False)
        for ax, s in zip(axes[0], suites):
            for j, (d, mk) in enumerate(zip(DESIGNS, ("o", "s"))):
                xs = [k * (1 + 0.04 * (j - 0.5)) for k in KS]
                m = [prim[(s, d, k)][0] for k in KS]
                err_below = [prim[(s, d, k)][0] - prim[(s, d, k)][1] for k in KS]
                err_above = [prim[(s, d, k)][2] - prim[(s, d, k)][0] for k in KS]
                ax.errorbar(xs, m, yerr=[err_below, err_above], marker=mk, capsize=3, label=d)
            ax.axhline(0, color="k", lw=0.8)
            ax.set_xscale("log", base=2)
            ax.set_xticks(KS)
            ax.set_xticklabels(KS)
            ax.set_xlabel("start size k")
            ax.set_title(f"{s}, budget 20")
        axes[0][0].set_ylabel("evenly spread vs random, same start size\n(above 0 = evenly spread better)")
        axes[0][-1].legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(a.plot, dpi=150)
    print("wrote", a.summary, a.plot)


if __name__ == "__main__":
    main()
