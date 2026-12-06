# Small-budget summary

Question (pre-specified, primary): at a tiny budget, does an evenly spread startup beat a random startup of the SAME size? Primary: oracle regret at 20 trials, effect = ln(median regret of random-k / median regret of sobol-k or lhs-k), k = 4, 8, 16. Positive = evenly spread is better. Medians are over seeds and floored at 1e-12 before the log. Across tasks, per suite: mean effect, bootstrap 95% CI over tasks (seeded), Wilcoxon signed-rank p over tasks, share of tasks with effect > 0. No pooling across suites; hpolib is not used for a headline. Floored tasks (either arm's median regret at the 1e-12 floor) give effects near +/-27.6; the median effect and the floored count are shown next to each mean. Wilcoxon: zsplit zeros, exact for <= 25 tasks, normal approximation otherwise.
Verified seeds per cell (min over tasks, common to all configs): 100. Tasks used: yahpo_lcbench: 34.

## PRIMARY: oracle regret at 20 trials

| suite | design | k | effect vs random-k | p_holm |
|---|---|---|---|---|
| yahpo_lcbench | sobol | 4 | mean -0.003 [-0.025, +0.018], median +0.006, p=0.939, share>0=0.56, floored=0 (n=34) | 0.939 |
| yahpo_lcbench | sobol | 8 | mean +0.024 [+0.004, +0.046], median +0.009, p=0.0378, share>0=0.62, floored=0 (n=34) | 0.0378 |
| yahpo_lcbench | sobol | 16 | mean -0.027 [-0.062, +0.005], median -0.013, p=0.122, share>0=0.38, floored=0 (n=34) | 0.122 |
| yahpo_lcbench | lhs | 4 | mean +0.025 [+0.005, +0.045], median +0.024, p=0.0523, share>0=0.65, floored=0 (n=34) | 0.0523 |
| yahpo_lcbench | lhs | 8 | mean +0.041 [+0.016, +0.068], median +0.028, p=0.00419, share>0=0.74, floored=0 (n=34) | 0.00419 |
| yahpo_lcbench | lhs | 16 | mean +0.017 [-0.000, +0.034], median +0.013, p=0.0686, share>0=0.68, floored=0 (n=34) | 0.0686 |

p_holm: Holm adjustment across suites with more than 5 tasks, per (design, k); '-' for suites with 5 or fewer tasks.


Final-reference rule (yahpo): per task, optimum = max(stored reference, best oracle_best_true over all rows); amount raised: yahpo_lcbench/126025: 0, yahpo_lcbench/126026: 0.1372, yahpo_lcbench/126029: 0.3654, yahpo_lcbench/146212: 0, yahpo_lcbench/167104: 0.4447, yahpo_lcbench/167149: 0, yahpo_lcbench/167152: 0, yahpo_lcbench/167161: 1.456, yahpo_lcbench/167168: 0, yahpo_lcbench/167181: 0, yahpo_lcbench/167184: 0.6879, yahpo_lcbench/167185: 0.1084, yahpo_lcbench/167190: 1.667, yahpo_lcbench/167200: 0, yahpo_lcbench/167201: 0, yahpo_lcbench/168329: 0, yahpo_lcbench/168330: 0, yahpo_lcbench/168331: 1.014, yahpo_lcbench/168335: 0, yahpo_lcbench/168868: 0.02968, yahpo_lcbench/168908: 0.8284, yahpo_lcbench/168910: 0.8225, yahpo_lcbench/189354: 0, yahpo_lcbench/189862: 1.335, yahpo_lcbench/189865: 0.4312, yahpo_lcbench/189866: 0, yahpo_lcbench/189873: 0.6098, yahpo_lcbench/189905: 0, yahpo_lcbench/189906: 0.2782, yahpo_lcbench/189908: 1.945, yahpo_lcbench/189909: 0, yahpo_lcbench/34539: 0, yahpo_lcbench/3945: 0, yahpo_lcbench/7593: 0.

## ROBUSTNESS (rank-based, no optimum needed): P(design-k regret < random-k regret) at 20 trials

Mann-Whitney AUC over all seed pairs per task, ties count 0.5. 0.5 = no difference; above 0.5 = evenly spread better. Cells: mean AUC over tasks; tasks with AUC > 0.5.

| suite | design | k | mean AUC | tasks AUC>0.5 |
|---|---|---|---|---|
| yahpo_lcbench | sobol | 4 | 0.497 | 18/34 |
| yahpo_lcbench | sobol | 8 | 0.516 | 25/34 |
| yahpo_lcbench | sobol | 16 | 0.497 | 17/34 |
| yahpo_lcbench | lhs | 4 | 0.517 | 21/34 |
| yahpo_lcbench | lhs | 8 | 0.523 | 25/34 |
| yahpo_lcbench | lhs | 16 | 0.530 | 29/34 |

## START-ONLY: regret at trial k (design alone, before TPE)

Effect = ln(median regret random-k / median regret design-k) at checkpoint k. Positive = evenly spread better.

Checkpoint 4

| suite | design | effect vs random-4 |
|---|---|---|
| yahpo_lcbench | sobol | mean +0.073 [+0.043, +0.108], median +0.036, p=1.16e-05, share>0=0.82, floored=0 (n=34) |
| yahpo_lcbench | lhs | mean +0.063 [+0.044, +0.082], median +0.051, p=1.15e-06, share>0=0.91, floored=0 (n=34) |

Checkpoint 8

| suite | design | effect vs random-8 |
|---|---|---|
| yahpo_lcbench | sobol | mean +0.000 [-0.028, +0.030], median +0.016, p=0.765, share>0=0.65, floored=0 (n=34) |
| yahpo_lcbench | lhs | mean +0.029 [+0.003, +0.057], median +0.024, p=0.0464, share>0=0.71, floored=0 (n=34) |

Checkpoint 16

| suite | design | effect vs random-16 |
|---|---|---|
| yahpo_lcbench | sobol | mean -0.019 [-0.059, +0.013], median +0.010, p=0.614, share>0=0.59, floored=0 (n=34) |
| yahpo_lcbench | lhs | mean +0.025 [+0.002, +0.046], median +0.016, p=0.0117, share>0=0.71, floored=0 (n=34) |

## CO-PRIMARY: regret over the whole run, AUC to trial 20

Per run, AUC = mean over trials 1..B of ln(oracle regret + 1e-12). Effect = median AUC(random-k) minus median AUC(design-k) per task; positive = evenly spread is better.

| suite | design | k | effect vs random-k |
|---|---|---|---|
| yahpo_lcbench | sobol | 4 | mean +0.003 [-0.013, +0.021], median -0.006, p=0.993, share>0=0.41, floored=0 (n=34) |
| yahpo_lcbench | sobol | 8 | mean +0.009 [-0.011, +0.030], median +0.019, p=0.222, share>0=0.56, floored=0 (n=34) |
| yahpo_lcbench | sobol | 16 | mean -0.007 [-0.033, +0.015], median +0.005, p=0.939, share>0=0.59, floored=0 (n=34) |
| yahpo_lcbench | lhs | 4 | mean +0.034 [+0.017, +0.054], median +0.029, p=0.00106, share>0=0.76, floored=0 (n=34) |
| yahpo_lcbench | lhs | 8 | mean +0.025 [+0.006, +0.044], median +0.020, p=0.0117, share>0=0.68, floored=0 (n=34) |
| yahpo_lcbench | lhs | 16 | mean -0.010 [-0.028, +0.006], median -0.009, p=0.369, share>0=0.41, floored=0 (n=34) |

Floored here means the median regret at trial B is at the floor for either arm.


## CO-PRIMARY: regret over the whole run, AUC to trial 50

Per run, AUC = mean over trials 1..B of ln(oracle regret + 1e-12). Effect = median AUC(random-k) minus median AUC(design-k) per task; positive = evenly spread is better.

| suite | design | k | effect vs random-k |
|---|---|---|---|
| yahpo_lcbench | sobol | 4 | mean +0.010 [-0.010, +0.030], median +0.002, p=0.407, share>0=0.53, floored=0 (n=34) |
| yahpo_lcbench | sobol | 8 | mean +0.019 [+0.002, +0.038], median +0.009, p=0.103, share>0=0.59, floored=0 (n=34) |
| yahpo_lcbench | sobol | 16 | mean -0.012 [-0.035, +0.009], median -0.001, p=0.351, share>0=0.50, floored=0 (n=34) |
| yahpo_lcbench | lhs | 4 | mean +0.021 [-0.003, +0.042], median +0.015, p=0.0661, share>0=0.62, floored=0 (n=34) |
| yahpo_lcbench | lhs | 8 | mean +0.018 [-0.004, +0.038], median +0.015, p=0.0661, share>0=0.56, floored=0 (n=34) |
| yahpo_lcbench | lhs | 16 | mean +0.016 [+0.002, +0.031], median +0.011, p=0.0636, share>0=0.65, floored=0 (n=34) |

Floored here means the median regret at trial B is at the floor for either arm.


## EXPLORATORY (not pre-specified)

### (a) vs default: ln(median default regret / median config regret), positive = config better

Checkpoint 20

| suite | config | effect vs default |
|---|---|---|
| yahpo_lcbench | lhs-16 | mean -0.161 [-0.212, -0.119], median -0.135, p=4.37e-07, share>0=0.03, floored=0 (n=34) |
| yahpo_lcbench | lhs-4 | mean +0.083 [+0.062, +0.104], median +0.079, p=1.31e-06, share>0=0.88, floored=0 (n=34) |
| yahpo_lcbench | lhs-8 | mean +0.054 [+0.036, +0.071], median +0.057, p=2.32e-05, share>0=0.82, floored=0 (n=34) |
| yahpo_lcbench | random-16 | mean -0.178 [-0.223, -0.139], median -0.140, p=3.65e-07, share>0=0.00, floored=0 (n=34) |
| yahpo_lcbench | random-4 | mean +0.058 [+0.034, +0.085], median +0.049, p=0.000163, share>0=0.82, floored=0 (n=34) |
| yahpo_lcbench | random-8 | mean +0.014 [-0.015, +0.043], median +0.018, p=0.114, share>0=0.68, floored=0 (n=34) |
| yahpo_lcbench | sobol-16 | mean -0.204 [-0.282, -0.144], median -0.151, p=4.78e-07, share>0=0.03, floored=0 (n=34) |
| yahpo_lcbench | sobol-4 | mean +0.056 [+0.032, +0.081], median +0.045, p=0.000187, share>0=0.82, floored=0 (n=34) |
| yahpo_lcbench | sobol-8 | mean +0.038 [+0.010, +0.066], median +0.033, p=0.0215, share>0=0.71, floored=0 (n=34) |


Checkpoint 50

| suite | config | effect vs default |
|---|---|---|
| yahpo_lcbench | lhs-16 | mean -0.059 [-0.094, -0.020], median -0.045, p=0.000648, share>0=0.21, floored=0 (n=34) |
| yahpo_lcbench | lhs-4 | mean +0.058 [+0.024, +0.099], median +0.035, p=0.00959, share>0=0.65, floored=0 (n=34) |
| yahpo_lcbench | lhs-8 | mean +0.032 [+0.000, +0.064], median +0.026, p=0.0347, share>0=0.71, floored=0 (n=34) |
| yahpo_lcbench | random-16 | mean -0.074 [-0.099, -0.050], median -0.061, p=6.12e-06, share>0=0.12, floored=0 (n=34) |
| yahpo_lcbench | random-4 | mean +0.051 [+0.015, +0.093], median +0.019, p=0.0171, share>0=0.74, floored=0 (n=34) |
| yahpo_lcbench | random-8 | mean +0.018 [-0.010, +0.048], median +0.009, p=0.457, share>0=0.56, floored=0 (n=34) |
| yahpo_lcbench | sobol-16 | mean -0.091 [-0.126, -0.056], median -0.078, p=5.67e-05, share>0=0.18, floored=0 (n=34) |
| yahpo_lcbench | sobol-4 | mean +0.054 [+0.021, +0.091], median +0.028, p=0.00746, share>0=0.68, floored=0 (n=34) |
| yahpo_lcbench | sobol-8 | mean +0.037 [+0.008, +0.065], median +0.024, p=0.0187, share>0=0.68, floored=0 (n=34) |


### (b) average rank of all configs by median regret, checkpoints >= 16, per suite (rank 1 = best)

Checkpoint 20

| config | yahpo_lcbench |
|---|---|
| default | 5.81 |
| lhs-16 | 8.50 |
| lhs-4 | 2.63 |
| lhs-8 | 3.59 |
| random-16 | 9.06 |
| random-4 | 3.50 |
| random-8 | 5.06 |
| sobol-16 | 9.26 |
| sobol-4 | 3.68 |
| sobol-8 | 3.91 |

Checkpoint 30

| config | yahpo_lcbench |
|---|---|
| default | 5.65 |
| lhs-16 | 8.21 |
| lhs-4 | 2.94 |
| lhs-8 | 4.35 |
| random-16 | 9.12 |
| random-4 | 3.85 |
| random-8 | 4.47 |
| sobol-16 | 8.97 |
| sobol-4 | 3.50 |
| sobol-8 | 3.94 |

Checkpoint 50

| config | yahpo_lcbench |
|---|---|
| default | 5.50 |
| lhs-16 | 7.91 |
| lhs-4 | 3.56 |
| lhs-8 | 4.24 |
| random-16 | 8.53 |
| random-4 | 4.00 |
| random-8 | 5.06 |
| sobol-16 | 8.56 |
| sobol-4 | 3.68 |
| sobol-8 | 3.97 |

### (c) reliability: ln(p90 regret of random-k / p90 of design-k) at equal k

Per task, p90 over seeds with a bootstrap CI over seeds. Cells: mean ln ratio over tasks; tasks whose CI is entirely above 0 (design more reliable) / entirely below 0.

Checkpoint 20

| suite | design | k | mean ln ratio | CI above 0 / below 0 |
|---|---|---|---|---|
| yahpo_lcbench | sobol | 4 | +0.023 | 1/0 of 34 |
| yahpo_lcbench | sobol | 8 | +0.033 | 3/0 of 34 |
| yahpo_lcbench | sobol | 16 | +0.014 | 2/3 of 34 |
| yahpo_lcbench | lhs | 4 | +0.046 | 2/0 of 34 |
| yahpo_lcbench | lhs | 8 | +0.078 | 2/0 of 34 |
| yahpo_lcbench | lhs | 16 | +0.087 | 5/0 of 34 |

Checkpoint 50

| suite | design | k | mean ln ratio | CI above 0 / below 0 |
|---|---|---|---|---|
| yahpo_lcbench | sobol | 4 | +0.043 | 1/0 of 34 |
| yahpo_lcbench | sobol | 8 | +0.030 | 1/0 of 34 |
| yahpo_lcbench | sobol | 16 | -0.022 | 1/2 of 34 |
| yahpo_lcbench | lhs | 4 | +0.064 | 3/0 of 34 |
| yahpo_lcbench | lhs | 8 | +0.082 | 2/0 of 34 |
| yahpo_lcbench | lhs | 16 | +0.062 | 1/0 of 34 |

