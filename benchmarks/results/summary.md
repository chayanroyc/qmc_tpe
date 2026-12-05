# Benchmark summary

Source: `benchmarks/results/raw.csv`. Tasks used: hpolib: 4, hpobench: 8, bbob_mixint: 48 (total 60 of 60 found). Seeds per cell (max): 20. Configs: 13.
Primary metric: oracle regret (best true value among all evaluated configs, distance from the optimum). Secondary: incumbent regret (true value of the best observed config). For bbob_mixint the two are identical.
Rank 1 = lowest median regret; ties get average ranks. Overall = mean of the suite averages (suites weighted equally). CI = 95% bootstrap over tasks (2000 resamples, fixed seed per suite and checkpoint). Checkpoints 10 and 25 are anytime only.

## Primary: oracle regret, average rank at checkpoint 10 (anytime only)

| config | hpolib | hpobench | bbob_mixint | overall | overall 95% CI |
|---|---|---|---|---|---|
| default | 6.25 | 9.38 | 7.23 | 7.62 | [6.04, 9.21] |
| lhs-8 | 1.00 | 7.50 | 4.83 | 4.44 | [3.72, 5.20] |
| lhs-16 | 9.25 | 7.00 | 7.79 | 8.01 | [6.80, 9.29] |
| lhs-32 | 9.25 | 6.06 | 7.42 | 7.58 | [5.78, 9.08] |
| lhs-64 | 6.50 | 4.56 | 6.21 | 5.76 | [4.47, 7.18] |
| random-10 | 5.50 | 10.50 | 7.29 | 7.76 | [6.92, 8.72] |
| random-16 | 5.50 | 10.50 | 7.29 | 7.76 | [6.92, 8.72] |
| random-32 | 5.50 | 10.50 | 7.29 | 7.76 | [6.92, 8.72] |
| random-64 | 5.50 | 10.50 | 7.29 | 7.76 | [6.92, 8.72] |
| sobol-8 | 9.75 | 3.44 | 5.76 | 6.32 | [5.19, 7.48] |
| sobol-16 | 9.00 | 3.69 | 7.53 | 6.74 | [5.87, 7.57] |
| sobol-32 | 9.00 | 3.69 | 7.53 | 6.74 | [5.87, 7.57] |
| sobol-64 | 9.00 | 3.69 | 7.53 | 6.74 | [5.87, 7.57] |

## Primary: oracle regret, average rank at checkpoint 25 (anytime only)

| config | hpolib | hpobench | bbob_mixint | overall | overall 95% CI |
|---|---|---|---|---|---|
| default | 3.75 | 8.06 | 3.60 | 5.14 | [4.21, 6.01] |
| lhs-8 | 2.25 | 4.81 | 3.06 | 3.38 | [2.59, 4.22] |
| lhs-16 | 6.00 | 4.00 | 5.02 | 5.01 | [4.31, 5.74] |
| lhs-32 | 10.75 | 10.50 | 10.65 | 10.63 | [9.52, 11.60] |
| lhs-64 | 11.25 | 9.88 | 9.98 | 10.37 | [9.80, 10.97] |
| random-10 | 3.50 | 3.62 | 4.46 | 3.86 | [3.22, 4.51] |
| random-16 | 5.00 | 5.75 | 5.35 | 5.37 | [4.41, 6.35] |
| random-32 | 9.75 | 8.38 | 10.12 | 9.42 | [8.62, 10.22] |
| random-64 | 9.75 | 8.38 | 10.12 | 9.42 | [8.62, 10.22] |
| sobol-8 | 2.25 | 3.31 | 3.15 | 2.90 | [2.19, 3.72] |
| sobol-16 | 5.25 | 4.06 | 5.19 | 4.83 | [4.17, 5.51] |
| sobol-32 | 10.75 | 10.12 | 10.15 | 10.34 | [9.53, 11.12] |
| sobol-64 | 10.75 | 10.12 | 10.15 | 10.34 | [9.53, 11.12] |

## Primary: oracle regret, average rank at checkpoint 50

| config | hpolib | hpobench | bbob_mixint | overall | overall 95% CI |
|---|---|---|---|---|---|
| default | 5.00 | 6.06 | 4.40 | 5.15 | [4.40, 5.96] |
| lhs-8 | 4.00 | 7.00 | 3.88 | 4.96 | [4.10, 5.88] |
| lhs-16 | 6.00 | 3.75 | 4.81 | 4.85 | [4.10, 5.60] |
| lhs-32 | 9.50 | 7.62 | 7.94 | 8.35 | [7.55, 9.10] |
| lhs-64 | 12.25 | 11.69 | 11.67 | 11.87 | [11.27, 12.35] |
| random-10 | 4.00 | 4.62 | 4.44 | 4.35 | [3.14, 5.76] |
| random-16 | 2.00 | 3.81 | 5.06 | 3.62 | [3.03, 4.24] |
| random-32 | 8.50 | 7.00 | 8.44 | 7.98 | [7.27, 8.68] |
| random-64 | 12.25 | 9.81 | 11.85 | 11.31 | [10.57, 11.98] |
| sobol-8 | 2.25 | 4.75 | 4.50 | 3.83 | [3.01, 4.67] |
| sobol-16 | 5.25 | 5.44 | 4.75 | 5.15 | [4.46, 5.78] |
| sobol-32 | 8.50 | 7.50 | 7.90 | 7.97 | [7.33, 8.60] |
| sobol-64 | 11.50 | 11.94 | 11.38 | 11.60 | [11.24, 12.01] |

## Primary: oracle regret, average rank at checkpoint 100

| config | hpolib | hpobench | bbob_mixint | overall | overall 95% CI |
|---|---|---|---|---|---|
| default | 5.00 | 7.56 | 5.06 | 5.88 | [4.90, 6.85] |
| lhs-8 | 3.88 | 5.12 | 4.47 | 4.49 | [3.57, 5.44] |
| lhs-16 | 5.62 | 6.62 | 4.98 | 5.74 | [5.08, 6.37] |
| lhs-32 | 8.50 | 8.25 | 7.77 | 8.17 | [7.43, 8.95] |
| lhs-64 | 10.75 | 11.56 | 11.48 | 11.26 | [10.79, 11.72] |
| random-10 | 3.38 | 4.38 | 4.78 | 4.18 | [3.00, 5.39] |
| random-16 | 4.25 | 5.81 | 5.46 | 5.17 | [4.16, 6.24] |
| random-32 | 9.25 | 5.25 | 7.40 | 7.30 | [6.64, 7.94] |
| random-64 | 12.25 | 8.75 | 11.85 | 10.95 | [9.94, 11.88] |
| sobol-8 | 2.25 | 4.38 | 5.06 | 3.90 | [2.96, 4.99] |
| sobol-16 | 3.62 | 6.94 | 5.04 | 5.20 | [4.40, 6.02] |
| sobol-32 | 9.75 | 5.12 | 6.73 | 7.20 | [6.44, 8.00] |
| sobol-64 | 12.50 | 11.25 | 10.92 | 11.56 | [11.16, 11.94] |

## Primary: oracle regret, average rank at checkpoint 200

| config | hpolib | hpobench | bbob_mixint | overall | overall 95% CI |
|---|---|---|---|---|---|
| default | 4.50 | 7.88 | 5.17 | 5.85 | [4.88, 6.94] |
| lhs-8 | 3.50 | 6.25 | 5.15 | 4.97 | [3.98, 6.03] |
| lhs-16 | 6.88 | 8.38 | 5.27 | 6.84 | [5.70, 7.97] |
| lhs-32 | 8.12 | 7.56 | 7.52 | 7.74 | [6.50, 9.07] |
| lhs-64 | 11.62 | 9.62 | 10.81 | 10.69 | [9.71, 11.49] |
| random-10 | 3.62 | 4.50 | 5.65 | 4.59 | [3.47, 5.85] |
| random-16 | 5.62 | 6.56 | 6.00 | 6.06 | [4.69, 7.37] |
| random-32 | 6.12 | 7.06 | 7.58 | 6.92 | [5.63, 8.22] |
| random-64 | 11.88 | 6.00 | 10.38 | 9.42 | [8.63, 10.15] |
| sobol-8 | 3.88 | 4.81 | 5.21 | 4.63 | [3.67, 5.65] |
| sobol-16 | 4.88 | 7.31 | 5.48 | 5.89 | [4.85, 7.01] |
| sobol-32 | 9.25 | 7.19 | 6.17 | 7.53 | [6.47, 8.65] |
| sobol-64 | 11.12 | 7.88 | 10.62 | 9.88 | [9.36, 10.39] |

## Secondary: incumbent regret, average rank at checkpoint 10 (anytime only)

| config | hpolib | hpobench | bbob_mixint | overall |
|---|---|---|---|---|
| default | 6.25 | 7.75 | 7.23 | 7.08 |
| lhs-8 | 1.00 | 7.88 | 4.83 | 4.57 |
| lhs-16 | 9.25 | 6.62 | 7.79 | 7.89 |
| lhs-32 | 9.25 | 8.12 | 7.42 | 8.26 |
| lhs-64 | 6.50 | 6.00 | 6.21 | 6.24 |
| random-10 | 5.50 | 9.25 | 7.29 | 7.35 |
| random-16 | 5.50 | 9.25 | 7.29 | 7.35 |
| random-32 | 5.50 | 9.25 | 7.29 | 7.35 |
| random-64 | 5.50 | 9.25 | 7.29 | 7.35 |
| sobol-8 | 9.75 | 2.62 | 5.76 | 6.05 |
| sobol-16 | 9.00 | 5.00 | 7.53 | 7.18 |
| sobol-32 | 9.00 | 5.00 | 7.53 | 7.18 |
| sobol-64 | 9.00 | 5.00 | 7.53 | 7.18 |

## Secondary: incumbent regret, average rank at checkpoint 25 (anytime only)

| config | hpolib | hpobench | bbob_mixint | overall |
|---|---|---|---|---|
| default | 4.00 | 6.81 | 3.60 | 4.81 |
| lhs-8 | 2.75 | 5.75 | 3.06 | 3.85 |
| lhs-16 | 5.50 | 3.31 | 5.02 | 4.61 |
| lhs-32 | 10.75 | 9.50 | 10.65 | 10.30 |
| lhs-64 | 11.75 | 6.38 | 9.98 | 9.37 |
| random-10 | 4.00 | 8.00 | 4.46 | 5.49 |
| random-16 | 4.50 | 7.00 | 5.35 | 5.62 |
| random-32 | 9.75 | 7.44 | 10.12 | 9.10 |
| random-64 | 9.75 | 7.44 | 10.12 | 9.10 |
| sobol-8 | 2.50 | 4.62 | 3.15 | 3.42 |
| sobol-16 | 4.75 | 5.00 | 5.19 | 4.98 |
| sobol-32 | 10.50 | 9.88 | 10.15 | 10.17 |
| sobol-64 | 10.50 | 9.88 | 10.15 | 10.17 |

## Secondary: incumbent regret, average rank at checkpoint 50

| config | hpolib | hpobench | bbob_mixint | overall |
|---|---|---|---|---|
| default | 4.50 | 7.38 | 4.40 | 5.42 |
| lhs-8 | 4.50 | 6.12 | 3.88 | 4.83 |
| lhs-16 | 5.75 | 2.62 | 4.81 | 4.40 |
| lhs-32 | 9.50 | 7.19 | 7.94 | 8.21 |
| lhs-64 | 11.75 | 9.50 | 11.67 | 10.97 |
| random-10 | 4.25 | 7.81 | 4.44 | 5.50 |
| random-16 | 3.00 | 6.50 | 5.06 | 4.85 |
| random-32 | 8.50 | 7.94 | 8.44 | 8.29 |
| random-64 | 12.00 | 11.19 | 11.85 | 11.68 |
| sobol-8 | 2.00 | 6.12 | 4.50 | 4.21 |
| sobol-16 | 5.00 | 5.75 | 4.75 | 5.17 |
| sobol-32 | 8.25 | 4.19 | 7.90 | 6.78 |
| sobol-64 | 12.00 | 8.69 | 11.38 | 10.69 |

## Secondary: incumbent regret, average rank at checkpoint 100

| config | hpolib | hpobench | bbob_mixint | overall |
|---|---|---|---|---|
| default | 5.38 | 7.00 | 5.06 | 5.81 |
| lhs-8 | 5.00 | 8.00 | 4.47 | 5.82 |
| lhs-16 | 5.12 | 5.38 | 4.98 | 5.16 |
| lhs-32 | 8.25 | 6.81 | 7.77 | 7.61 |
| lhs-64 | 11.00 | 8.62 | 11.48 | 10.37 |
| random-10 | 3.75 | 5.50 | 4.78 | 4.68 |
| random-16 | 3.88 | 9.44 | 5.46 | 6.26 |
| random-32 | 8.50 | 8.25 | 7.40 | 8.05 |
| random-64 | 12.50 | 7.44 | 11.85 | 10.60 |
| sobol-8 | 2.00 | 7.50 | 5.06 | 4.85 |
| sobol-16 | 3.88 | 7.00 | 5.04 | 5.31 |
| sobol-32 | 9.75 | 2.75 | 6.73 | 6.41 |
| sobol-64 | 12.00 | 7.31 | 10.92 | 10.08 |

## Secondary: incumbent regret, average rank at checkpoint 200

| config | hpolib | hpobench | bbob_mixint | overall |
|---|---|---|---|---|
| default | 3.38 | 5.69 | 5.17 | 4.74 |
| lhs-8 | 5.25 | 5.31 | 5.15 | 5.24 |
| lhs-16 | 6.38 | 5.88 | 5.27 | 5.84 |
| lhs-32 | 6.88 | 8.12 | 7.52 | 7.51 |
| lhs-64 | 10.75 | 9.00 | 10.81 | 10.19 |
| random-10 | 6.00 | 5.38 | 5.65 | 5.67 |
| random-16 | 6.00 | 9.75 | 6.00 | 7.25 |
| random-32 | 8.38 | 6.81 | 7.58 | 7.59 |
| random-64 | 10.50 | 9.94 | 10.38 | 10.27 |
| sobol-8 | 3.50 | 6.25 | 5.21 | 4.99 |
| sobol-16 | 3.62 | 5.31 | 5.48 | 4.81 |
| sobol-32 | 9.88 | 7.00 | 6.17 | 7.68 |
| sobol-64 | 10.50 | 6.56 | 10.62 | 9.23 |

## Friedman test per suite at checkpoint 200 (primary metric)

| suite | tasks | statistic | p |
|---|---|---|---|
| hpolib | 4 | too few tasks for Friedman | - |
| hpobench | 8 | 13.10 | 0.3619 |
| bbob_mixint | 48 | 185.20 | 3.647e-33 |

## Win / tie / loss vs default (primary metric)

Per task: two-sided Mann-Whitney U on seed regrets, Holm correction within each checkpoint across tasks x configs, alpha 0.05. Checkpoints 10 and 25 are excluded. Win = significantly lower regret than default; loss = significantly higher; else tie. Cells are win/tie/loss counted over tasks. With few seeds the test has little power, so ties dominate.

### Checkpoint 50 (720 tests)

| config | hpolib | hpobench | bbob_mixint | total |
|---|---|---|---|---|
| lhs-8 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| lhs-16 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| lhs-32 | 0/4/0 | 0/8/0 | 0/46/2 | 0/58/2 |
| lhs-64 | 0/2/2 | 0/7/1 | 0/19/29 | 0/28/32 |
| random-10 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| random-16 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| random-32 | 0/4/0 | 0/8/0 | 0/47/1 | 0/59/1 |
| random-64 | 0/2/2 | 0/7/1 | 0/16/32 | 0/25/35 |
| sobol-8 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| sobol-16 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| sobol-32 | 0/3/1 | 0/8/0 | 0/48/0 | 0/59/1 |
| sobol-64 | 0/3/1 | 0/7/1 | 0/19/29 | 0/29/31 |

### Checkpoint 100 (720 tests)

| config | hpolib | hpobench | bbob_mixint | total |
|---|---|---|---|---|
| lhs-8 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| lhs-16 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| lhs-32 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| lhs-64 | 0/4/0 | 0/7/1 | 0/31/17 | 0/42/18 |
| random-10 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| random-16 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| random-32 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| random-64 | 0/3/1 | 0/8/0 | 0/31/17 | 0/42/18 |
| sobol-8 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| sobol-16 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| sobol-32 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| sobol-64 | 0/3/1 | 0/8/0 | 0/35/13 | 0/46/14 |

### Checkpoint 200 (720 tests)

| config | hpolib | hpobench | bbob_mixint | total |
|---|---|---|---|---|
| lhs-8 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| lhs-16 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| lhs-32 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| lhs-64 | 0/4/0 | 0/8/0 | 0/45/3 | 0/57/3 |
| random-10 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| random-16 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| random-32 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| random-64 | 0/4/0 | 0/8/0 | 0/46/2 | 0/58/2 |
| sobol-8 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| sobol-16 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| sobol-32 | 0/4/0 | 0/8/0 | 0/48/0 | 0/60/0 |
| sobol-64 | 0/4/0 | 0/8/0 | 0/45/3 | 0/57/3 |

