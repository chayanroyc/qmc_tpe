# Speed to target

1. Per task, the target for k is the upper median of default TPE's best-so-far oracle regret after k trials over seeds (the sorted value at index n_seeds // 2, the 11th smallest of 20). At least half of default's runs reach it by trial k.
2. For each run, tries to target is the first trial (1-based) whose best-so-far oracle regret is at most the target plus max(1e-12, 1e-9 * target).
3. A run that never reaches the target within 200 trials is censored and counts as 201. Success rate is the share of runs that reach the target at any trial within 200 (not only within k).
4. Median tries is taken over seeds per task, then averaged over tasks per suite; overall is the mean of the suite values (suites weighted equally).
5. Speed-up per task is default median tries divided by config median tries; summaries are geometric means. random-10 uses the same kind of start as default, so its speed-up (about 1.13 overall at k=100, and 0.86 on bbob_mixint at k=25) shows the size of seed noise.

Tasks used: hpolib: 4, hpobench: 8, bbob_mixint: 48

## Target: default's upper-median result after 25 trials

### Success rate and median tries to target

| config | success (overall) | success hpolib | success hpobench | success bbob_mixint | tries (overall) | tries hpolib | tries hpobench | tries bbob_mixint |
|---|---|---|---|---|---|---|---|---|
| default | 0.99 | 1.00 | 1.00 | 0.97 | 22.2 | 22.8 | 20.9 | 23.1 |
| lhs-8 | 0.99 | 1.00 | 0.99 | 0.96 | 22.2 | 20.1 | 21.9 | 24.6 |
| lhs-16 | 0.98 | 0.97 | 1.00 | 0.97 | 26.0 | 28.5 | 20.9 | 28.5 |
| lhs-32 | 0.98 | 0.99 | 1.00 | 0.96 | 39.4 | 45.9 | 28.0 | 44.4 |
| lhs-64 | 0.97 | 0.97 | 0.99 | 0.94 | 56.6 | 63.2 | 36.4 | 70.2 |
| random-10 | 0.99 | 1.00 | 0.99 | 0.97 | 24.4 | 24.6 | 18.5 | 30.1 |
| random-16 | 0.99 | 1.00 | 0.99 | 0.97 | 26.1 | 24.6 | 23.4 | 30.3 |
| random-32 | 0.98 | 0.99 | 0.98 | 0.96 | 41.4 | 48.8 | 29.2 | 46.3 |
| random-64 | 0.96 | 0.94 | 0.99 | 0.95 | 60.6 | 70.8 | 36.8 | 74.2 |
| sobol-8 | 0.99 | 1.00 | 0.99 | 0.97 | 22.1 | 20.9 | 16.3 | 29.2 |
| sobol-16 | 0.98 | 0.99 | 0.99 | 0.97 | 24.8 | 25.5 | 19.7 | 29.3 |
| sobol-32 | 0.99 | 1.00 | 0.99 | 0.97 | 39.3 | 49.8 | 26.9 | 41.1 |
| sobol-64 | 0.98 | 1.00 | 1.00 | 0.94 | 57.5 | 66.5 | 34.3 | 71.5 |

### Speed-up vs default (geometric mean of default/config median tries)

| config | speed-up (overall) | speed-up hpolib | speed-up hpobench | speed-up bbob_mixint | share tasks > 1 (overall) | share > 1 hpolib | share > 1 hpobench | share > 1 bbob_mixint |
|---|---|---|---|---|---|---|---|---|
| default | 1.00 | 1.00 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| lhs-8 | 1.03 | 1.15 | 1.00 | 0.96 | 0.53 | 0.75 | 0.38 | 0.46 |
| lhs-16 | 0.88 | 0.81 | 1.01 | 0.83 | 0.22 | 0.00 | 0.50 | 0.17 |
| lhs-32 | 0.60 | 0.51 | 0.80 | 0.54 | 0.08 | 0.00 | 0.25 | 0.00 |
| lhs-64 | 0.44 | 0.37 | 0.65 | 0.36 | 0.10 | 0.00 | 0.25 | 0.06 |
| random-10 | 0.97 | 0.94 | 1.14 | 0.86 | 0.49 | 0.50 | 0.75 | 0.23 |
| random-16 | 0.88 | 0.94 | 0.91 | 0.81 | 0.22 | 0.25 | 0.25 | 0.15 |
| random-32 | 0.58 | 0.50 | 0.74 | 0.54 | 0.05 | 0.00 | 0.12 | 0.02 |
| random-64 | 0.42 | 0.35 | 0.62 | 0.34 | 0.05 | 0.00 | 0.12 | 0.02 |
| sobol-8 | 1.10 | 1.11 | 1.32 | 0.90 | 0.67 | 0.75 | 0.88 | 0.38 |
| sobol-16 | 0.92 | 0.89 | 1.08 | 0.81 | 0.21 | 0.00 | 0.50 | 0.12 |
| sobol-32 | 0.61 | 0.48 | 0.83 | 0.57 | 0.12 | 0.00 | 0.38 | 0.00 |
| sobol-64 | 0.45 | 0.36 | 0.70 | 0.35 | 0.12 | 0.00 | 0.38 | 0.00 |

## Target: default's upper-median result after 50 trials

### Success rate and median tries to target

| config | success (overall) | success hpolib | success hpobench | success bbob_mixint | tries (overall) | tries hpolib | tries hpobench | tries bbob_mixint |
|---|---|---|---|---|---|---|---|---|
| default | 0.93 | 0.96 | 0.93 | 0.92 | 45.8 | 45.1 | 46.1 | 46.2 |
| lhs-8 | 0.92 | 0.97 | 0.89 | 0.90 | 48.7 | 45.6 | 48.4 | 51.9 |
| lhs-16 | 0.94 | 0.97 | 0.95 | 0.90 | 49.8 | 53.8 | 39.0 | 56.5 |
| lhs-32 | 0.89 | 0.94 | 0.89 | 0.84 | 76.2 | 99.2 | 51.6 | 77.7 |
| lhs-64 | 0.84 | 0.86 | 0.89 | 0.76 | 106.7 | 117.0 | 78.1 | 125.0 |
| random-10 | 0.95 | 0.99 | 0.95 | 0.90 | 47.2 | 45.0 | 42.2 | 54.4 |
| random-16 | 0.93 | 0.97 | 0.92 | 0.89 | 46.6 | 41.9 | 41.5 | 56.3 |
| random-32 | 0.90 | 0.93 | 0.92 | 0.86 | 71.5 | 91.9 | 47.0 | 75.5 |
| random-64 | 0.83 | 0.81 | 0.93 | 0.75 | 108.4 | 132.4 | 67.2 | 125.5 |
| sobol-8 | 0.93 | 0.95 | 0.92 | 0.91 | 44.3 | 36.4 | 43.8 | 52.9 |
| sobol-16 | 0.93 | 0.97 | 0.93 | 0.89 | 49.2 | 48.6 | 43.3 | 55.8 |
| sobol-32 | 0.90 | 0.95 | 0.91 | 0.85 | 75.3 | 100.8 | 50.0 | 75.0 |
| sobol-64 | 0.85 | 0.89 | 0.91 | 0.75 | 108.9 | 136.4 | 68.8 | 121.7 |

### Speed-up vs default (geometric mean of default/config median tries)

| config | speed-up (overall) | speed-up hpolib | speed-up hpobench | speed-up bbob_mixint | share tasks > 1 (overall) | share > 1 hpolib | share > 1 hpobench | share > 1 bbob_mixint |
|---|---|---|---|---|---|---|---|---|
| default | 1.00 | 1.00 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| lhs-8 | 0.99 | 1.05 | 0.97 | 0.95 | 0.45 | 0.50 | 0.38 | 0.48 |
| lhs-16 | 0.96 | 0.85 | 1.20 | 0.87 | 0.57 | 0.50 | 0.88 | 0.33 |
| lhs-32 | 0.64 | 0.46 | 0.92 | 0.64 | 0.14 | 0.00 | 0.38 | 0.04 |
| lhs-64 | 0.46 | 0.39 | 0.62 | 0.39 | 0.04 | 0.00 | 0.12 | 0.00 |
| random-10 | 1.02 | 1.01 | 1.15 | 0.91 | 0.55 | 0.75 | 0.50 | 0.40 |
| random-16 | 1.03 | 1.08 | 1.16 | 0.88 | 0.58 | 0.75 | 0.62 | 0.35 |
| random-32 | 0.69 | 0.51 | 0.99 | 0.66 | 0.19 | 0.00 | 0.50 | 0.08 |
| random-64 | 0.46 | 0.35 | 0.71 | 0.39 | 0.08 | 0.00 | 0.25 | 0.00 |
| sobol-8 | 1.10 | 1.27 | 1.11 | 0.94 | 0.63 | 0.75 | 0.62 | 0.52 |
| sobol-16 | 0.97 | 0.93 | 1.09 | 0.90 | 0.46 | 0.25 | 0.75 | 0.38 |
| sobol-32 | 0.67 | 0.49 | 0.93 | 0.67 | 0.24 | 0.25 | 0.38 | 0.10 |
| sobol-64 | 0.46 | 0.33 | 0.69 | 0.41 | 0.06 | 0.00 | 0.12 | 0.04 |

## Target: default's upper-median result after 100 trials

### Success rate and median tries to target

| config | success (overall) | success hpolib | success hpobench | success bbob_mixint | tries (overall) | tries hpolib | tries hpobench | tries bbob_mixint |
|---|---|---|---|---|---|---|---|---|
| default | 0.81 | 0.85 | 0.79 | 0.78 | 85.4 | 84.6 | 82.1 | 89.6 |
| lhs-8 | 0.80 | 0.86 | 0.79 | 0.76 | 88.7 | 78.9 | 84.0 | 103.1 |
| lhs-16 | 0.79 | 0.84 | 0.78 | 0.74 | 97.4 | 98.5 | 88.2 | 105.5 |
| lhs-32 | 0.73 | 0.78 | 0.74 | 0.66 | 128.5 | 139.8 | 111.0 | 134.8 |
| lhs-64 | 0.63 | 0.68 | 0.67 | 0.54 | 153.3 | 162.9 | 130.4 | 166.7 |
| random-10 | 0.80 | 0.84 | 0.81 | 0.76 | 80.7 | 70.1 | 70.9 | 101.1 |
| random-16 | 0.81 | 0.93 | 0.78 | 0.73 | 89.0 | 69.0 | 87.6 | 110.5 |
| random-32 | 0.73 | 0.78 | 0.73 | 0.68 | 116.3 | 123.8 | 92.8 | 132.2 |
| random-64 | 0.62 | 0.61 | 0.72 | 0.53 | 151.7 | 175.8 | 112.4 | 166.9 |
| sobol-8 | 0.82 | 0.89 | 0.81 | 0.77 | 83.3 | 64.8 | 78.9 | 106.2 |
| sobol-16 | 0.81 | 0.90 | 0.81 | 0.73 | 87.6 | 69.6 | 84.0 | 109.1 |
| sobol-32 | 0.72 | 0.75 | 0.74 | 0.67 | 118.4 | 140.9 | 82.1 | 132.1 |
| sobol-64 | 0.63 | 0.61 | 0.72 | 0.54 | 154.1 | 174.8 | 122.2 | 165.3 |

### Speed-up vs default (geometric mean of default/config median tries)

| config | speed-up (overall) | speed-up hpolib | speed-up hpobench | speed-up bbob_mixint | share tasks > 1 (overall) | share > 1 hpolib | share > 1 hpobench | share > 1 bbob_mixint |
|---|---|---|---|---|---|---|---|---|
| default | 1.00 | 1.00 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| lhs-8 | 1.01 | 1.11 | 1.01 | 0.92 | 0.49 | 0.50 | 0.50 | 0.46 |
| lhs-16 | 0.91 | 0.89 | 0.94 | 0.90 | 0.34 | 0.25 | 0.38 | 0.40 |
| lhs-32 | 0.69 | 0.61 | 0.78 | 0.71 | 0.15 | 0.00 | 0.25 | 0.21 |
| lhs-64 | 0.57 | 0.52 | 0.65 | 0.55 | 0.00 | 0.00 | 0.00 | 0.00 |
| random-10 | 1.13 | 1.21 | 1.27 | 0.93 | 0.68 | 1.00 | 0.62 | 0.42 |
| random-16 | 1.03 | 1.28 | 1.00 | 0.87 | 0.60 | 0.75 | 0.62 | 0.42 |
| random-32 | 0.78 | 0.69 | 0.97 | 0.72 | 0.26 | 0.00 | 0.62 | 0.17 |
| random-64 | 0.59 | 0.48 | 0.77 | 0.55 | 0.05 | 0.00 | 0.12 | 0.02 |
| sobol-8 | 1.10 | 1.43 | 1.05 | 0.89 | 0.54 | 0.75 | 0.50 | 0.38 |
| sobol-16 | 1.03 | 1.22 | 1.00 | 0.88 | 0.69 | 1.00 | 0.62 | 0.44 |
| sobol-32 | 0.76 | 0.61 | 1.02 | 0.72 | 0.20 | 0.00 | 0.38 | 0.23 |
| sobol-64 | 0.57 | 0.49 | 0.69 | 0.56 | 0.07 | 0.00 | 0.12 | 0.08 |

## Target: default's upper-median result after 200 trials

### Success rate and median tries to target

| config | success (overall) | success hpolib | success hpobench | success bbob_mixint | tries (overall) | tries hpolib | tries hpobench | tries bbob_mixint |
|---|---|---|---|---|---|---|---|---|
| default | 0.57 | 0.59 | 0.58 | 0.55 | 159.0 | 165.0 | 142.9 | 169.2 |
| lhs-8 | 0.57 | 0.59 | 0.61 | 0.51 | 157.9 | 158.0 | 150.3 | 165.5 |
| lhs-16 | 0.53 | 0.53 | 0.54 | 0.52 | 166.4 | 177.0 | 156.5 | 165.6 |
| lhs-32 | 0.49 | 0.45 | 0.57 | 0.43 | 174.5 | 188.0 | 154.5 | 181.0 |
| lhs-64 | 0.34 | 0.23 | 0.51 | 0.28 | 188.3 | 201.0 | 168.2 | 195.7 |
| random-10 | 0.60 | 0.64 | 0.66 | 0.51 | 140.3 | 135.9 | 116.2 | 168.8 |
| random-16 | 0.56 | 0.60 | 0.59 | 0.49 | 160.4 | 159.5 | 147.0 | 174.7 |
| random-32 | 0.50 | 0.47 | 0.57 | 0.45 | 171.0 | 195.2 | 135.7 | 182.2 |
| random-64 | 0.41 | 0.31 | 0.60 | 0.33 | 181.3 | 201.0 | 148.2 | 194.7 |
| sobol-8 | 0.63 | 0.70 | 0.68 | 0.51 | 142.4 | 127.9 | 126.1 | 173.2 |
| sobol-16 | 0.58 | 0.64 | 0.61 | 0.50 | 150.9 | 144.2 | 138.9 | 169.4 |
| sobol-32 | 0.49 | 0.45 | 0.57 | 0.45 | 169.5 | 190.1 | 140.3 | 178.0 |
| sobol-64 | 0.38 | 0.26 | 0.57 | 0.30 | 186.8 | 201.0 | 163.5 | 195.8 |

### Speed-up vs default (geometric mean of default/config median tries)

| config | speed-up (overall) | speed-up hpolib | speed-up hpobench | speed-up bbob_mixint | share tasks > 1 (overall) | share > 1 hpolib | share > 1 hpobench | share > 1 bbob_mixint |
|---|---|---|---|---|---|---|---|---|
| default | 1.00 | 1.00 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| lhs-8 | 1.03 | 1.07 | 0.97 | 1.07 | 0.45 | 0.50 | 0.38 | 0.48 |
| lhs-16 | 0.98 | 0.96 | 0.93 | 1.06 | 0.44 | 0.25 | 0.62 | 0.44 |
| lhs-32 | 0.93 | 0.88 | 0.95 | 0.96 | 0.30 | 0.25 | 0.38 | 0.27 |
| lhs-64 | 0.84 | 0.82 | 0.85 | 0.86 | 0.10 | 0.00 | 0.25 | 0.04 |
| random-10 | 1.21 | 1.28 | 1.34 | 1.03 | 0.63 | 0.75 | 0.75 | 0.40 |
| random-16 | 1.04 | 1.10 | 1.03 | 1.00 | 0.42 | 0.50 | 0.50 | 0.27 |
| random-32 | 0.96 | 0.84 | 1.10 | 0.94 | 0.25 | 0.00 | 0.50 | 0.25 |
| random-64 | 0.89 | 0.82 | 1.01 | 0.87 | 0.15 | 0.00 | 0.38 | 0.08 |
| sobol-8 | 1.17 | 1.35 | 1.18 | 1.00 | 0.57 | 0.75 | 0.62 | 0.33 |
| sobol-16 | 1.08 | 1.16 | 1.04 | 1.04 | 0.56 | 0.75 | 0.50 | 0.44 |
| sobol-32 | 0.96 | 0.87 | 1.05 | 0.98 | 0.31 | 0.00 | 0.62 | 0.29 |
| sobol-64 | 0.85 | 0.82 | 0.88 | 0.86 | 0.15 | 0.00 | 0.38 | 0.08 |

