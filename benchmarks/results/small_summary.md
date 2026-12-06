# Small-budget summary

Question (pre-specified, primary): at a tiny budget, does an evenly spread startup beat a random startup of the SAME size? Primary: oracle regret at 20 trials, effect = ln(median regret of random-k / median regret of sobol-k or lhs-k), k = 4, 8, 16. Positive = evenly spread is better. Medians are over seeds and floored at 1e-12 before the log. Across tasks, per suite: mean effect, bootstrap 95% CI over tasks (seeded), Wilcoxon signed-rank p over tasks, share of tasks with effect > 0. No pooling across suites; hpolib is not used for a headline. Floored tasks (either arm's median regret at the 1e-12 floor) give effects near +/-27.6; the median effect and the floored count are shown next to each mean. Wilcoxon: zsplit zeros, exact for <= 25 tasks, normal approximation otherwise.
Verified seeds per cell (min over tasks, common to all configs): 100. Tasks used: hpolib: 4, hpobench: 8, bbob_mixint: 48.

## PRIMARY: oracle regret at 20 trials

| suite | design | k | effect vs random-k |
|---|---|---|---|
| hpolib | sobol | 4 | mean +0.173 [-0.013, +0.347], median +0.185, p=0.25, share>0=0.75, floored=0 (n=4) |
| hpolib | sobol | 8 | mean -0.079 [-0.209, +0.113], median -0.141, p=0.625, share>0=0.25, floored=0 (n=4) |
| hpolib | sobol | 16 | mean +0.021 [-0.052, +0.108], median +0.007, p=0.875, share>0=0.50, floored=0 (n=4) |
| hpolib | lhs | 4 | mean +0.029 [-0.071, +0.193], median -0.044, p=0.875, share>0=0.25, floored=0 (n=4) |
| hpolib | lhs | 8 | mean +0.167 [+0.017, +0.273], median +0.218, p=0.25, share>0=0.75, floored=0 (n=4) |
| hpolib | lhs | 16 | mean -0.068 [-0.191, +0.056], median -0.083, p=0.625, share>0=0.50, floored=0 (n=4) |
| hpobench | sobol | 4 | mean -0.000 [-0.035, +0.028], median +0.011, p=0.945, share>0=0.50, floored=0 (n=8) |
| hpobench | sobol | 8 | mean +0.040 [+0.005, +0.078], median +0.034, p=0.0781, share>0=0.75, floored=0 (n=8) |
| hpobench | sobol | 16 | mean +0.067 [+0.033, +0.102], median +0.064, p=0.0156, share>0=0.88, floored=0 (n=8) |
| hpobench | lhs | 4 | mean +0.024 [-0.045, +0.096], median +0.008, p=0.742, share>0=0.50, floored=0 (n=8) |
| hpobench | lhs | 8 | mean +0.042 [-0.002, +0.096], median +0.020, p=0.195, share>0=0.75, floored=0 (n=8) |
| hpobench | lhs | 16 | mean +0.051 [+0.010, +0.095], median +0.049, p=0.148, share>0=0.62, floored=0 (n=8) |
| bbob_mixint | sobol | 4 | mean -0.010 [-0.042, +0.024], median -0.016, p=0.114, share>0=0.42, floored=0 (n=48) |
| bbob_mixint | sobol | 8 | mean +0.013 [-0.031, +0.060], median +0.007, p=0.751, share>0=0.52, floored=0 (n=48) |
| bbob_mixint | sobol | 16 | mean -0.018 [-0.062, +0.021], median -0.007, p=0.545, share>0=0.44, floored=0 (n=48) |
| bbob_mixint | lhs | 4 | mean +0.021 [-0.012, +0.053], median +0.012, p=0.234, share>0=0.60, floored=0 (n=48) |
| bbob_mixint | lhs | 8 | mean +0.017 [-0.024, +0.055], median +0.011, p=0.179, share>0=0.58, floored=0 (n=48) |
| bbob_mixint | lhs | 16 | mean +0.037 [+0.001, +0.079], median +0.022, p=0.083, share>0=0.58, floored=0 (n=48) |

Note: hpolib: with 4 tasks the smallest possible two-sided Wilcoxon p is 0.125, so it cannot reach 0.05.

## CO-PRIMARY: regret over the whole run, AUC to trial 20

Per run, AUC = mean over trials 1..B of ln(oracle regret + 1e-12). Effect = median AUC(random-k) minus median AUC(design-k) per task; positive = evenly spread is better.

| suite | design | k | effect vs random-k |
|---|---|---|---|
| hpolib | sobol | 4 | mean +0.238 [+0.063, +0.462], median +0.152, p=0.125, share>0=1.00, floored=0 (n=4) |
| hpolib | sobol | 8 | mean +0.046 [-0.034, +0.129], median +0.021, p=0.625, share>0=0.50, floored=0 (n=4) |
| hpolib | sobol | 16 | mean +0.065 [+0.032, +0.091], median +0.072, p=0.125, share>0=1.00, floored=0 (n=4) |
| hpolib | lhs | 4 | mean +0.118 [+0.080, +0.162], median +0.110, p=0.125, share>0=1.00, floored=0 (n=4) |
| hpolib | lhs | 8 | mean +0.149 [-0.076, +0.387], median +0.136, p=0.375, share>0=0.75, floored=0 (n=4) |
| hpolib | lhs | 16 | mean -0.091 [-0.179, -0.002], median -0.099, p=0.25, share>0=0.25, floored=0 (n=4) |
| hpobench | sobol | 4 | mean +0.013 [-0.017, +0.042], median +0.010, p=0.461, share>0=0.50, floored=0 (n=8) |
| hpobench | sobol | 8 | mean +0.048 [+0.009, +0.081], median +0.062, p=0.0391, share>0=0.75, floored=0 (n=8) |
| hpobench | sobol | 16 | mean +0.088 [+0.051, +0.130], median +0.082, p=0.0156, share>0=0.88, floored=0 (n=8) |
| hpobench | lhs | 4 | mean -0.003 [-0.057, +0.051], median -0.009, p=0.945, share>0=0.50, floored=0 (n=8) |
| hpobench | lhs | 8 | mean +0.106 [+0.057, +0.161], median +0.091, p=0.0156, share>0=0.88, floored=0 (n=8) |
| hpobench | lhs | 16 | mean +0.131 [+0.097, +0.160], median +0.145, p=0.00781, share>0=1.00, floored=0 (n=8) |
| bbob_mixint | sobol | 4 | mean +0.002 [-0.027, +0.033], median -0.012, p=0.587, share>0=0.44, floored=0 (n=48) |
| bbob_mixint | sobol | 8 | mean +0.019 [-0.007, +0.047], median +0.002, p=0.169, share>0=0.52, floored=0 (n=48) |
| bbob_mixint | sobol | 16 | mean +0.023 [-0.010, +0.053], median +0.020, p=0.0282, share>0=0.67, floored=0 (n=48) |
| bbob_mixint | lhs | 4 | mean +0.014 [-0.016, +0.039], median +0.012, p=0.0591, share>0=0.62, floored=0 (n=48) |
| bbob_mixint | lhs | 8 | mean +0.034 [+0.006, +0.062], median +0.022, p=0.0247, share>0=0.60, floored=0 (n=48) |
| bbob_mixint | lhs | 16 | mean +0.028 [-0.001, +0.057], median +0.011, p=0.0433, share>0=0.62, floored=0 (n=48) |

Floored here means the median regret at trial B is at the floor for either arm.

Note: hpolib: with 4 tasks the smallest possible two-sided Wilcoxon p is 0.125, so it cannot reach 0.05.

## CO-PRIMARY: regret over the whole run, AUC to trial 50

Per run, AUC = mean over trials 1..B of ln(oracle regret + 1e-12). Effect = median AUC(random-k) minus median AUC(design-k) per task; positive = evenly spread is better.

| suite | design | k | effect vs random-k |
|---|---|---|---|
| hpolib | sobol | 4 | mean +0.134 [+0.054, +0.248], median +0.099, p=0.125, share>0=1.00, floored=0 (n=4) |
| hpolib | sobol | 8 | mean -0.012 [-0.036, +0.016], median -0.021, p=0.375, share>0=0.25, floored=0 (n=4) |
| hpolib | sobol | 16 | mean -0.013 [-0.043, +0.011], median -0.006, p=0.875, share>0=0.50, floored=0 (n=4) |
| hpolib | lhs | 4 | mean +0.087 [-0.070, +0.226], median +0.131, p=0.375, share>0=0.75, floored=0 (n=4) |
| hpolib | lhs | 8 | mean +0.108 [+0.034, +0.203], median +0.088, p=0.125, share>0=1.00, floored=0 (n=4) |
| hpolib | lhs | 16 | mean -0.047 [-0.140, +0.092], median -0.094, p=0.625, share>0=0.25, floored=0 (n=4) |
| hpobench | sobol | 4 | mean +0.034 [-0.007, +0.077], median +0.038, p=0.383, share>0=0.75, floored=0 (n=8) |
| hpobench | sobol | 8 | mean +0.052 [+0.001, +0.126], median +0.026, p=0.195, share>0=0.62, floored=0 (n=8) |
| hpobench | sobol | 16 | mean +0.047 [+0.000, +0.104], median +0.040, p=0.195, share>0=0.62, floored=0 (n=8) |
| hpobench | lhs | 4 | mean +0.034 [-0.035, +0.125], median +0.010, p=0.844, share>0=0.50, floored=0 (n=8) |
| hpobench | lhs | 8 | mean +0.057 [+0.015, +0.101], median +0.047, p=0.0547, share>0=0.88, floored=0 (n=8) |
| hpobench | lhs | 16 | mean +0.065 [+0.018, +0.105], median +0.063, p=0.0547, share>0=0.88, floored=0 (n=8) |
| bbob_mixint | sobol | 4 | mean +0.019 [-0.006, +0.047], median -0.002, p=0.712, share>0=0.48, floored=0 (n=48) |
| bbob_mixint | sobol | 8 | mean +0.016 [-0.034, +0.059], median +0.015, p=0.076, share>0=0.62, floored=0 (n=48) |
| bbob_mixint | sobol | 16 | mean +0.027 [-0.003, +0.058], median +0.017, p=0.0812, share>0=0.60, floored=0 (n=48) |
| bbob_mixint | lhs | 4 | mean +0.023 [-0.001, +0.047], median +0.028, p=0.021, share>0=0.65, floored=0 (n=48) |
| bbob_mixint | lhs | 8 | mean +0.022 [-0.021, +0.060], median +0.031, p=0.0113, share>0=0.69, floored=0 (n=48) |
| bbob_mixint | lhs | 16 | mean +0.030 [+0.004, +0.059], median +0.019, p=0.0466, share>0=0.65, floored=0 (n=48) |

Floored here means the median regret at trial B is at the floor for either arm.

Note: hpolib: with 4 tasks the smallest possible two-sided Wilcoxon p is 0.125, so it cannot reach 0.05.

## EXPLORATORY (not pre-specified)

### (a) vs default: ln(median default regret / median config regret), positive = config better

Checkpoint 20

| suite | config | effect vs default |
|---|---|---|
| hpolib | lhs-16 | mean -0.411 [-0.626, -0.203], median -0.402, p=0.125, share>0=0.00, floored=0 (n=4) |
| hpolib | lhs-4 | mean +0.051 [-0.111, +0.212], median +0.055, p=0.625, share>0=0.50, floored=0 (n=4) |
| hpolib | lhs-8 | mean +0.279 [+0.153, +0.457], median +0.227, p=0.125, share>0=1.00, floored=0 (n=4) |
| hpolib | random-16 | mean -0.343 [-0.480, -0.239], median -0.319, p=0.125, share>0=0.00, floored=0 (n=4) |
| hpolib | random-4 | mean +0.022 [-0.075, +0.170], median -0.040, p=0.875, share>0=0.25, floored=0 (n=4) |
| hpolib | random-8 | mean +0.112 [-0.070, +0.294], median +0.113, p=0.625, share>0=0.50, floored=0 (n=4) |
| hpolib | sobol-16 | mean -0.322 [-0.461, -0.182], median -0.310, p=0.125, share>0=0.00, floored=0 (n=4) |
| hpolib | sobol-4 | mean +0.195 [+0.127, +0.292], median +0.167, p=0.125, share>0=1.00, floored=0 (n=4) |
| hpolib | sobol-8 | mean +0.033 [-0.099, +0.120], median +0.086, p=0.875, share>0=0.75, floored=0 (n=4) |
| hpobench | lhs-16 | mean -0.016 [-0.041, +0.009], median -0.004, p=0.383, share>0=0.25, floored=0 (n=8) |
| hpobench | lhs-4 | mean +0.093 [+0.029, +0.162], median +0.081, p=0.0547, share>0=0.88, floored=0 (n=8) |
| hpobench | lhs-8 | mean +0.043 [+0.003, +0.086], median +0.043, p=0.148, share>0=0.75, floored=0 (n=8) |
| hpobench | random-16 | mean -0.067 [-0.106, -0.029], median -0.060, p=0.0391, share>0=0.12, floored=0 (n=8) |
| hpobench | random-4 | mean +0.069 [+0.021, +0.127], median +0.060, p=0.0781, share>0=0.62, floored=0 (n=8) |
| hpobench | random-8 | mean +0.001 [-0.041, +0.046], median -0.012, p=1, share>0=0.50, floored=0 (n=8) |
| hpobench | sobol-16 | mean +0.000 [-0.059, +0.066], median -0.019, p=0.742, share>0=0.38, floored=0 (n=8) |
| hpobench | sobol-4 | mean +0.069 [+0.010, +0.136], median +0.034, p=0.109, share>0=0.75, floored=0 (n=8) |
| hpobench | sobol-8 | mean +0.041 [+0.011, +0.077], median +0.009, p=0.0391, share>0=0.62, floored=0 (n=8) |
| bbob_mixint | lhs-16 | mean -0.195 [-0.330, -0.105], median -0.110, p=2.38e-06, share>0=0.19, floored=0 (n=48) |
| bbob_mixint | lhs-4 | mean +0.094 [+0.057, +0.132], median +0.078, p=5.8e-06, share>0=0.77, floored=0 (n=48) |
| bbob_mixint | lhs-8 | mean +0.048 [+0.016, +0.078], median +0.044, p=0.000372, share>0=0.75, floored=0 (n=48) |
| bbob_mixint | random-16 | mean -0.232 [-0.383, -0.136], median -0.154, p=5.45e-08, share>0=0.10, floored=0 (n=48) |
| bbob_mixint | random-4 | mean +0.073 [+0.036, +0.122], median +0.049, p=7.53e-05, share>0=0.79, floored=0 (n=48) |
| bbob_mixint | random-8 | mean +0.031 [-0.008, +0.071], median +0.016, p=0.0743, share>0=0.65, floored=0 (n=48) |
| bbob_mixint | sobol-16 | mean -0.250 [-0.390, -0.147], median -0.162, p=6.47e-08, share>0=0.15, floored=0 (n=48) |
| bbob_mixint | sobol-4 | mean +0.063 [+0.020, +0.108], median +0.052, p=0.00195, share>0=0.71, floored=0 (n=48) |
| bbob_mixint | sobol-8 | mean +0.044 [+0.005, +0.086], median +0.023, p=0.0444, share>0=0.56, floored=0 (n=48) |

Note: hpolib: with 4 tasks the smallest possible two-sided Wilcoxon p is 0.125, so it cannot reach 0.05.

Checkpoint 50

| suite | config | effect vs default |
|---|---|---|
| hpolib | lhs-16 | mean -0.331 [-0.566, -0.123], median -0.304, p=0.125, share>0=0.00, floored=0 (n=4) |
| hpolib | lhs-4 | mean -0.064 [-0.273, +0.160], median -0.081, p=0.875, share>0=0.25, floored=0 (n=4) |
| hpolib | lhs-8 | mean +0.001 [-0.091, +0.140], median -0.046, p=0.875, share>0=0.25, floored=0 (n=4) |
| hpolib | random-16 | mean -0.314 [-0.621, -0.098], median -0.222, p=0.125, share>0=0.00, floored=0 (n=4) |
| hpolib | random-4 | mean +0.044 [-0.121, +0.292], median -0.042, p=1, share>0=0.25, floored=0 (n=4) |
| hpolib | random-8 | mean -0.168 [-0.295, -0.042], median -0.157, p=0.125, share>0=0.00, floored=0 (n=4) |
| hpolib | sobol-16 | mean -0.288 [-0.440, -0.176], median -0.224, p=0.125, share>0=0.00, floored=0 (n=4) |
| hpolib | sobol-4 | mean -0.029 [-0.131, +0.031], median +0.014, p=0.875, share>0=0.75, floored=0 (n=4) |
| hpolib | sobol-8 | mean -0.097 [-0.242, -0.008], median -0.035, p=0.25, share>0=0.00, floored=0 (n=4) |
| hpobench | lhs-16 | mean +0.014 [-0.008, +0.036], median +0.012, p=0.383, share>0=0.62, floored=0 (n=8) |
| hpobench | lhs-4 | mean +0.009 [-0.019, +0.040], median +0.000, p=0.641, share>0=0.38, floored=0 (n=8) |
| hpobench | lhs-8 | mean -0.006 [-0.035, +0.021], median +0.004, p=1, share>0=0.50, floored=0 (n=8) |
| hpobench | random-16 | mean -0.017 [-0.050, +0.009], median +0.000, p=0.844, share>0=0.38, floored=0 (n=8) |
| hpobench | random-4 | mean -0.011 [-0.083, +0.045], median -0.005, p=1, share>0=0.38, floored=0 (n=8) |
| hpobench | random-8 | mean -0.030 [-0.054, -0.010], median -0.025, p=0.0781, share>0=0.12, floored=0 (n=8) |
| hpobench | sobol-16 | mean -0.032 [-0.084, +0.011], median +0.000, p=0.844, share>0=0.38, floored=0 (n=8) |
| hpobench | sobol-4 | mean +0.028 [+0.005, +0.055], median +0.019, p=0.109, share>0=0.62, floored=0 (n=8) |
| hpobench | sobol-8 | mean -0.026 [-0.068, +0.007], median +0.000, p=0.547, share>0=0.25, floored=0 (n=8) |
| bbob_mixint | lhs-16 | mean -0.069 [-0.146, -0.010], median -0.019, p=0.0727, share>0=0.46, floored=0 (n=48) |
| bbob_mixint | lhs-4 | mean +0.036 [-0.006, +0.074], median +0.024, p=0.0695, share>0=0.65, floored=0 (n=48) |
| bbob_mixint | lhs-8 | mean +0.019 [-0.024, +0.059], median +0.026, p=0.101, share>0=0.67, floored=0 (n=48) |
| bbob_mixint | random-16 | mean -0.100 [-0.178, -0.044], median -0.047, p=0.00012, share>0=0.31, floored=0 (n=48) |
| bbob_mixint | random-4 | mean +0.004 [-0.039, +0.044], median +0.031, p=0.145, share>0=0.65, floored=0 (n=48) |
| bbob_mixint | random-8 | mean -0.019 [-0.074, +0.029], median +0.007, p=0.637, share>0=0.54, floored=0 (n=48) |
| bbob_mixint | sobol-16 | mean -0.062 [-0.152, +0.013], median -0.011, p=0.203, share>0=0.38, floored=0 (n=48) |
| bbob_mixint | sobol-4 | mean -0.009 [-0.048, +0.025], median +0.016, p=0.351, share>0=0.65, floored=0 (n=48) |
| bbob_mixint | sobol-8 | mean -0.030 [-0.134, +0.041], median +0.030, p=0.105, share>0=0.65, floored=0 (n=48) |

Note: hpolib: with 4 tasks the smallest possible two-sided Wilcoxon p is 0.125, so it cannot reach 0.05.

### (b) average rank of all configs by median regret, checkpoints >= 16, per suite (rank 1 = best)

Checkpoint 20

| config | hpolib | hpobench | bbob_mixint |
|---|---|---|---|
| default | 5.00 | 6.44 | 5.67 |
| lhs-16 | 9.00 | 6.88 | 7.73 |
| lhs-4 | 4.75 | 3.69 | 3.31 |
| lhs-8 | 1.75 | 4.31 | 4.25 |
| random-16 | 9.00 | 8.88 | 8.33 |
| random-4 | 4.75 | 3.31 | 3.48 |
| random-8 | 3.75 | 6.81 | 4.79 |
| sobol-16 | 9.00 | 6.88 | 8.69 |
| sobol-4 | 3.00 | 3.81 | 3.88 |
| sobol-8 | 5.00 | 4.00 | 4.88 |

Checkpoint 30

| config | hpolib | hpobench | bbob_mixint |
|---|---|---|---|
| default | 3.00 | 6.75 | 6.15 |
| lhs-16 | 8.00 | 5.94 | 7.25 |
| lhs-4 | 2.75 | 4.62 | 3.71 |
| lhs-8 | 4.00 | 4.31 | 4.38 |
| random-16 | 8.25 | 7.38 | 7.92 |
| random-4 | 5.75 | 4.69 | 4.25 |
| random-8 | 5.50 | 6.25 | 5.40 |
| sobol-16 | 9.75 | 5.38 | 7.02 |
| sobol-4 | 2.50 | 5.19 | 4.54 |
| sobol-8 | 5.50 | 4.50 | 4.40 |

Checkpoint 50

| config | hpolib | hpobench | bbob_mixint |
|---|---|---|---|
| default | 2.88 | 5.69 | 5.94 |
| lhs-16 | 9.00 | 4.50 | 6.44 |
| lhs-4 | 3.75 | 4.69 | 4.65 |
| lhs-8 | 3.50 | 5.06 | 4.56 |
| random-16 | 8.25 | 6.50 | 7.35 |
| random-4 | 3.75 | 5.00 | 4.42 |
| random-8 | 6.25 | 7.69 | 5.27 |
| sobol-16 | 8.50 | 6.38 | 6.33 |
| sobol-4 | 2.75 | 2.94 | 5.33 |
| sobol-8 | 6.38 | 6.56 | 4.71 |

### (c) reliability: ln(p90 regret of random-k / p90 of design-k) at equal k

Per task, p90 over seeds with a bootstrap CI over seeds. Cells: mean ln ratio over tasks; tasks whose CI is entirely above 0 (design more reliable) / entirely below 0.

Checkpoint 20

| suite | design | k | mean ln ratio | CI above 0 / below 0 |
|---|---|---|---|---|
| hpolib | sobol | 4 | +0.136 | 0/0 of 4 |
| hpolib | sobol | 8 | +0.010 | 0/0 of 4 |
| hpolib | sobol | 16 | +0.053 | 0/0 of 4 |
| hpolib | lhs | 4 | +0.156 | 0/0 of 4 |
| hpolib | lhs | 8 | +0.159 | 1/0 of 4 |
| hpolib | lhs | 16 | +0.096 | 0/0 of 4 |
| hpobench | sobol | 4 | -0.013 | 0/0 of 8 |
| hpobench | sobol | 8 | +0.028 | 0/0 of 8 |
| hpobench | sobol | 16 | +0.043 | 1/0 of 8 |
| hpobench | lhs | 4 | +0.013 | 0/0 of 8 |
| hpobench | lhs | 8 | +0.032 | 0/0 of 8 |
| hpobench | lhs | 16 | +0.074 | 0/0 of 8 |
| bbob_mixint | sobol | 4 | +0.032 | 2/2 of 48 |
| bbob_mixint | sobol | 8 | +0.012 | 1/2 of 48 |
| bbob_mixint | sobol | 16 | +0.089 | 8/1 of 48 |
| bbob_mixint | lhs | 4 | +0.032 | 3/1 of 48 |
| bbob_mixint | lhs | 8 | +0.056 | 0/1 of 48 |
| bbob_mixint | lhs | 16 | +0.048 | 1/1 of 48 |

Checkpoint 50

| suite | design | k | mean ln ratio | CI above 0 / below 0 |
|---|---|---|---|---|
| hpolib | sobol | 4 | +0.326 | 0/0 of 4 |
| hpolib | sobol | 8 | -0.405 | 0/0 of 4 |
| hpolib | sobol | 16 | -0.056 | 0/0 of 4 |
| hpolib | lhs | 4 | +0.140 | 0/0 of 4 |
| hpolib | lhs | 8 | -0.298 | 0/0 of 4 |
| hpolib | lhs | 16 | -0.380 | 0/1 of 4 |
| hpobench | sobol | 4 | +0.011 | 0/0 of 8 |
| hpobench | sobol | 8 | +0.048 | 0/0 of 8 |
| hpobench | sobol | 16 | +0.069 | 1/0 of 8 |
| hpobench | lhs | 4 | +0.040 | 0/0 of 8 |
| hpobench | lhs | 8 | +0.042 | 1/0 of 8 |
| hpobench | lhs | 16 | +0.042 | 0/1 of 8 |
| bbob_mixint | sobol | 4 | +0.014 | 0/0 of 48 |
| bbob_mixint | sobol | 8 | +0.007 | 0/0 of 48 |
| bbob_mixint | sobol | 16 | +0.016 | 3/0 of 48 |
| bbob_mixint | lhs | 4 | +0.017 | 2/1 of 48 |
| bbob_mixint | lhs | 8 | -0.001 | 1/1 of 48 |
| bbob_mixint | lhs | 16 | -0.001 | 2/0 of 48 |

