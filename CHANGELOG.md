# Changelog

## 0.2.0 (2026-12-05)

- New `n_init` rule: `min_startup` (default 10; 8 for Sobol). Sampler default `n_init` is now 10.
- New `suggest_n_init` parameters: `startup_fraction` (opt-in) and `min_startup`.
- Deprecated: `gamma` and `min_good_trials` no longer affect `n_init`; they only set `n_kde_floor`. Passing either, even the old default, warns.
- `suggest_n_init` returns different `n_init` values than 0.1.0 for existing callers.
- Sobol now rounds `n_init` down to a power of two (was up).
- New `n_init_source` key in the result.
- `n_design` can be `None` when the joint cell count exceeds 10^5 (coverage skipped).
- `n_trials` and `max_startup_fraction` cap `n_init` by the trial budget.
- Design output fingerprint is stored; a storage mismatch warns or raises.
- Studies started with v0.1.0 can still be resumed.
- CI runs on Python 3.9.
- Added a benchmark suite (`benchmarks/`).

## 0.1.0

- First release.
