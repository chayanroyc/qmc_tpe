# Small-budget summary

Question (pre-specified, primary): at a tiny budget, does an evenly spread startup beat a random startup of the SAME size? Primary: oracle regret at 20 trials, effect = ln(median regret of random-k / median regret of sobol-k or lhs-k), k = 4, 8, 16. Positive = evenly spread is better. Medians are over seeds and floored at 1e-12 before the log. Across tasks, per suite: mean effect, bootstrap 95% CI over tasks (seeded), Wilcoxon signed-rank p over tasks, share of tasks with effect > 0. No pooling across suites; hpolib is not used for a headline. Floored tasks (either arm's median regret at the 1e-12 floor) give effects near +/-27.6; the median effect and the floored count are shown next to each mean. Wilcoxon: zsplit zeros, exact for <= 25 tasks, normal approximation otherwise.
Verified seeds per cell (min over tasks, common to all configs): 100. Tasks used: yahpo_lcbench: 34.

## PRIMARY: oracle regret at 20 trials

| suite | design | k | effect vs random-k | p_holm |
|---|---|---|---|---|
| yahpo_lcbench | sobol | 4 | mean -0.002 [-0.023, +0.018], median +0.006, p=0.925, share>0=0.56, floored=0 (n=34) | 0.925 |
| yahpo_lcbench | sobol | 8 | mean +0.023 [+0.004, +0.044], median +0.009, p=0.0347, share>0=0.62, floored=0 (n=34) | 0.0347 |
| yahpo_lcbench | sobol | 16 | mean -0.025 [-0.060, +0.005], median -0.013, p=0.13, share>0=0.38, floored=0 (n=34) | 0.13 |
| yahpo_lcbench | lhs | 4 | mean +0.022 [+0.003, +0.041], median +0.024, p=0.0768, share>0=0.65, floored=0 (n=34) | 0.0768 |
| yahpo_lcbench | lhs | 8 | mean +0.039 [+0.015, +0.065], median +0.024, p=0.00607, share>0=0.74, floored=0 (n=34) | 0.00607 |
| yahpo_lcbench | lhs | 16 | mean +0.016 [-0.001, +0.032], median +0.013, p=0.0797, share>0=0.68, floored=0 (n=34) | 0.0797 |

p_holm: Holm adjustment across suites with more than 5 tasks, per (design, k); '-' for suites with 5 or fewer tasks.


Final-reference rule (yahpo_lcbench, jahs): per task, optimum = max(stored reference, best oracle_best_true over all rows); amount raised: yahpo_lcbench/126025: 0, yahpo_lcbench/126026: 0.173, yahpo_lcbench/126029: 1.987, yahpo_lcbench/146212: 0.0106, yahpo_lcbench/167104: 1.096, yahpo_lcbench/167149: 0.1167, yahpo_lcbench/167152: 0.2686, yahpo_lcbench/167161: 2.714, yahpo_lcbench/167168: 0.03273, yahpo_lcbench/167181: 0.02229, yahpo_lcbench/167184: 2.21, yahpo_lcbench/167185: 0.164, yahpo_lcbench/167190: 3.474, yahpo_lcbench/167200: 0, yahpo_lcbench/167201: 0.3583, yahpo_lcbench/168329: 0.2689, yahpo_lcbench/168330: 0.2822, yahpo_lcbench/168331: 3.368, yahpo_lcbench/168335: 0.0133, yahpo_lcbench/168868: 0.03234, yahpo_lcbench/168908: 3.671, yahpo_lcbench/168910: 2.039, yahpo_lcbench/189354: 0.9559, yahpo_lcbench/189862: 2.333, yahpo_lcbench/189865: 0.6819, yahpo_lcbench/189866: 0.967, yahpo_lcbench/189873: 1.393, yahpo_lcbench/189905: 0.01552, yahpo_lcbench/189906: 0.9063, yahpo_lcbench/189908: 2.844, yahpo_lcbench/189909: 0.1251, yahpo_lcbench/34539: 0.01022, yahpo_lcbench/3945: 0.0019, yahpo_lcbench/7593: 1.349.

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
| yahpo_lcbench | sobol | mean +0.071 [+0.041, +0.105], median +0.035, p=1.58e-05, share>0=0.82, floored=0 (n=34) |
| yahpo_lcbench | lhs | mean +0.060 [+0.042, +0.078], median +0.050, p=1.15e-06, share>0=0.91, floored=0 (n=34) |

Checkpoint 8

| suite | design | effect vs random-8 |
|---|---|---|
| yahpo_lcbench | sobol | mean +0.001 [-0.027, +0.030], median +0.015, p=0.739, share>0=0.65, floored=0 (n=34) |
| yahpo_lcbench | lhs | mean +0.029 [+0.004, +0.056], median +0.023, p=0.0394, share>0=0.71, floored=0 (n=34) |

Checkpoint 16

| suite | design | effect vs random-16 |
|---|---|---|
| yahpo_lcbench | sobol | mean -0.019 [-0.057, +0.012], median +0.010, p=0.651, share>0=0.59, floored=0 (n=34) |
| yahpo_lcbench | lhs | mean +0.023 [+0.001, +0.044], median +0.016, p=0.0123, share>0=0.71, floored=0 (n=34) |

## CO-PRIMARY: regret over the whole run, AUC to trial 20

Per run, AUC = mean over trials 1..B of ln(oracle regret + 1e-12). Effect = median AUC(random-k) minus median AUC(design-k) per task; positive = evenly spread is better.

| suite | design | k | effect vs random-k |
|---|---|---|---|
| yahpo_lcbench | sobol | 4 | mean +0.002 [-0.013, +0.020], median -0.003, p=0.98, share>0=0.41, floored=0 (n=34) |
| yahpo_lcbench | sobol | 8 | mean +0.009 [-0.010, +0.029], median +0.017, p=0.174, share>0=0.56, floored=0 (n=34) |
| yahpo_lcbench | sobol | 16 | mean -0.007 [-0.031, +0.015], median +0.004, p=0.898, share>0=0.59, floored=0 (n=34) |
| yahpo_lcbench | lhs | 4 | mean +0.032 [+0.015, +0.051], median +0.021, p=0.00106, share>0=0.76, floored=0 (n=34) |
| yahpo_lcbench | lhs | 8 | mean +0.025 [+0.007, +0.042], median +0.021, p=0.0205, share>0=0.59, floored=0 (n=34) |
| yahpo_lcbench | lhs | 16 | mean -0.010 [-0.027, +0.006], median -0.009, p=0.278, share>0=0.44, floored=0 (n=34) |

Floored here means the median regret at trial B is at the floor for either arm.


## CO-PRIMARY: regret over the whole run, AUC to trial 50

Per run, AUC = mean over trials 1..B of ln(oracle regret + 1e-12). Effect = median AUC(random-k) minus median AUC(design-k) per task; positive = evenly spread is better.

| suite | design | k | effect vs random-k |
|---|---|---|---|
| yahpo_lcbench | sobol | 4 | mean +0.008 [-0.011, +0.027], median +0.004, p=0.521, share>0=0.53, floored=0 (n=34) |
| yahpo_lcbench | sobol | 8 | mean +0.018 [+0.002, +0.035], median +0.008, p=0.0827, share>0=0.62, floored=0 (n=34) |
| yahpo_lcbench | sobol | 16 | mean -0.011 [-0.033, +0.010], median -0.000, p=0.351, share>0=0.50, floored=0 (n=34) |
| yahpo_lcbench | lhs | 4 | mean +0.018 [-0.004, +0.038], median +0.015, p=0.0797, share>0=0.62, floored=0 (n=34) |
| yahpo_lcbench | lhs | 8 | mean +0.017 [-0.004, +0.037], median +0.011, p=0.106, share>0=0.59, floored=0 (n=34) |
| yahpo_lcbench | lhs | 16 | mean +0.015 [+0.002, +0.029], median +0.005, p=0.0768, share>0=0.59, floored=0 (n=34) |

Floored here means the median regret at trial B is at the floor for either arm.


## LONGER RUNS (rules fixed before the results were seen)

Two questions, judged at 200 trials; earlier budgets show the trend. (a) Does a start of 4, 8 or 16 differ from default TPE? (b) Does an evenly spread start beat a random start of the same size? Clear = p_holm < 0.05, with Holm over all rows of one table. Suites with more than 5 tasks: effect = ln(median regret of the compared config / median regret of the row config), Wilcoxon over tasks, and mean AUC over tasks. Suites with 5 or fewer tasks: each task on its own seeds, Mann-Whitney U. Positive effect or AUC above 0.5 = row config better. Rule for the default: change 10 to 4 only if lhs-4 is clearly better than default TPE on LCBench and not clearly worse on any JAHS task, both at 200 trials.

### (a) each config vs default TPE, yahpo_lcbench, at 50 trials

| config | compared with | effect | mean AUC | p_holm |
|---|---|---|---|---|
| lhs-16 | default | mean -0.053 [-0.087, -0.015], median -0.039, p=0.000648, share>0=0.21, floored=0 (n=34) | 0.468 | 0.00453 |
| lhs-4 | default | mean +0.055 [+0.023, +0.091], median +0.026, p=0.00959, share>0=0.65, floored=0 (n=34) | 0.532 | 0.048 |
| lhs-8 | default | mean +0.031 [+0.000, +0.064], median +0.021, p=0.0306, share>0=0.71, floored=0 (n=34) | 0.519 | 0.0611 |
| random-16 | default | mean -0.066 [-0.090, -0.043], median -0.048, p=7.2e-06, share>0=0.12, floored=0 (n=34) | 0.455 | 6.48e-05 |
| random-4 | default | mean +0.049 [+0.016, +0.089], median +0.017, p=0.0156, share>0=0.74, floored=0 (n=34) | 0.528 | 0.0566 |
| random-8 | default | mean +0.017 [-0.009, +0.046], median +0.009, p=0.489, share>0=0.56, floored=0 (n=34) | 0.509 | 0.489 |
| sobol-16 | default | mean -0.083 [-0.117, -0.051], median -0.068, p=5.67e-05, share>0=0.18, floored=0 (n=34) | 0.442 | 0.000453 |
| sobol-4 | default | mean +0.051 [+0.020, +0.089], median +0.026, p=0.00709, share>0=0.68, floored=0 (n=34) | 0.527 | 0.0425 |
| sobol-8 | default | mean +0.034 [+0.008, +0.061], median +0.019, p=0.0142, share>0=0.68, floored=0 (n=34) | 0.526 | 0.0566 |

### (a) each config vs default TPE, yahpo_lcbench, at 100 trials

| config | compared with | effect | mean AUC | p_holm |
|---|---|---|---|---|
| lhs-16 | default | mean -0.038 [-0.081, +0.009], median -0.028, p=0.0171, share>0=0.24, floored=0 (n=34) | 0.482 | 0.0978 |
| lhs-4 | default | mean +0.061 [+0.003, +0.123], median +0.018, p=0.028, share>0=0.65, floored=0 (n=34) | 0.530 | 0.112 |
| lhs-8 | default | mean +0.040 [-0.002, +0.091], median +0.013, p=0.13, share>0=0.62, floored=0 (n=34) | 0.524 | 0.261 |
| random-16 | default | mean -0.049 [-0.095, -0.000], median -0.034, p=0.00785, share>0=0.29, floored=0 (n=34) | 0.474 | 0.0628 |
| random-4 | default | mean +0.047 [-0.004, +0.097], median +0.036, p=0.00356, share>0=0.79, floored=0 (n=34) | 0.531 | 0.032 |
| random-8 | default | mean +0.024 [-0.020, +0.071], median +0.008, p=0.27, share>0=0.59, floored=0 (n=34) | 0.509 | 0.27 |
| sobol-16 | default | mean -0.068 [-0.125, -0.014], median -0.038, p=0.0163, share>0=0.29, floored=0 (n=34) | 0.467 | 0.0978 |
| sobol-4 | default | mean +0.063 [+0.022, +0.116], median +0.014, p=0.0123, share>0=0.71, floored=0 (n=34) | 0.529 | 0.0858 |
| sobol-8 | default | mean +0.036 [-0.005, +0.078], median +0.034, p=0.0523, share>0=0.68, floored=0 (n=34) | 0.530 | 0.157 |

### (a) each config vs default TPE, yahpo_lcbench, at 200 trials

| config | compared with | effect | mean AUC | p_holm |
|---|---|---|---|---|
| lhs-16 | default | mean -0.055 [-0.125, +0.010], median -0.015, p=0.135, share>0=0.35, floored=0 (n=34) | 0.488 | 0.461 |
| lhs-4 | default | mean +0.070 [-0.008, +0.146], median +0.020, p=0.0362, share>0=0.65, floored=0 (n=34) | 0.529 | 0.255 |
| lhs-8 | default | mean +0.038 [-0.025, +0.098], median +0.017, p=0.139, share>0=0.62, floored=0 (n=34) | 0.523 | 0.461 |
| random-16 | default | mean -0.077 [-0.165, -0.002], median -0.012, p=0.099, share>0=0.38, floored=0 (n=34) | 0.481 | 0.461 |
| random-4 | default | mean +0.061 [-0.027, +0.146], median +0.029, p=0.00419, share>0=0.74, floored=0 (n=34) | 0.526 | 0.0377 |
| random-8 | default | mean +0.029 [-0.056, +0.108], median +0.017, p=0.156, share>0=0.59, floored=0 (n=34) | 0.510 | 0.461 |
| sobol-16 | default | mean -0.085 [-0.170, -0.008], median -0.016, p=0.0493, share>0=0.32, floored=0 (n=34) | 0.476 | 0.296 |
| sobol-4 | default | mean +0.085 [+0.021, +0.162], median +0.008, p=0.0922, share>0=0.56, floored=0 (n=34) | 0.524 | 0.461 |
| sobol-8 | default | mean +0.041 [-0.051, +0.130], median +0.030, p=0.0319, share>0=0.71, floored=0 (n=34) | 0.530 | 0.255 |

### (b) evenly spread vs random start of the same size, yahpo_lcbench, at 50 trials

| config | compared with | effect | mean AUC | p_holm |
|---|---|---|---|---|
| sobol-4 | random-4 | mean +0.002 [-0.025, +0.030], median +0.005, p=0.858, share>0=0.53, floored=0 (n=34) | 0.498 | 1 |
| sobol-8 | random-8 | mean +0.017 [-0.006, +0.041], median +0.006, p=0.235, share>0=0.59, floored=0 (n=34) | 0.518 | 1 |
| sobol-16 | random-16 | mean -0.017 [-0.042, +0.007], median -0.020, p=0.235, share>0=0.41, floored=0 (n=34) | 0.487 | 1 |
| lhs-4 | random-4 | mean +0.006 [-0.016, +0.028], median +0.015, p=0.301, share>0=0.62, floored=0 (n=34) | 0.503 | 1 |
| lhs-8 | random-8 | mean +0.014 [-0.010, +0.039], median +0.006, p=0.301, share>0=0.59, floored=0 (n=34) | 0.509 | 1 |
| lhs-16 | random-16 | mean +0.013 [-0.014, +0.041], median +0.006, p=0.417, share>0=0.56, floored=0 (n=34) | 0.514 | 1 |

### (b) evenly spread vs random start of the same size, yahpo_lcbench, at 100 trials

| config | compared with | effect | mean AUC | p_holm |
|---|---|---|---|---|
| sobol-4 | random-4 | mean +0.016 [-0.020, +0.059], median +0.003, p=0.798, share>0=0.53, floored=0 (n=34) | 0.496 | 1 |
| sobol-8 | random-8 | mean +0.012 [-0.019, +0.043], median +0.003, p=0.533, share>0=0.56, floored=0 (n=34) | 0.522 | 1 |
| sobol-16 | random-16 | mean -0.019 [-0.047, +0.009], median -0.010, p=0.169, share>0=0.38, floored=0 (n=34) | 0.493 | 1 |
| lhs-4 | random-4 | mean +0.014 [-0.017, +0.048], median +0.003, p=0.688, share>0=0.53, floored=0 (n=34) | 0.499 | 1 |
| lhs-8 | random-8 | mean +0.015 [-0.015, +0.050], median +0.011, p=0.7, share>0=0.53, floored=0 (n=34) | 0.515 | 1 |
| lhs-16 | random-16 | mean +0.010 [-0.016, +0.038], median +0.009, p=0.457, share>0=0.56, floored=0 (n=34) | 0.509 | 1 |

### (b) evenly spread vs random start of the same size, yahpo_lcbench, at 200 trials

| config | compared with | effect | mean AUC | p_holm |
|---|---|---|---|---|
| sobol-4 | random-4 | mean +0.024 [-0.033, +0.089], median -0.012, p=0.626, share>0=0.41, floored=0 (n=34) | 0.496 | 1 |
| sobol-8 | random-8 | mean +0.013 [-0.046, +0.069], median +0.004, p=0.51, share>0=0.62, floored=0 (n=34) | 0.521 | 1 |
| sobol-16 | random-16 | mean -0.008 [-0.063, +0.055], median -0.002, p=0.489, share>0=0.50, floored=0 (n=34) | 0.495 | 1 |
| lhs-4 | random-4 | mean +0.009 [-0.041, +0.062], median +0.004, p=0.952, share>0=0.53, floored=0 (n=34) | 0.503 | 1 |
| lhs-8 | random-8 | mean +0.009 [-0.041, +0.062], median +0.004, p=0.966, share>0=0.53, floored=0 (n=34) | 0.511 | 1 |
| lhs-16 | random-16 | mean +0.022 [-0.013, +0.058], median +0.010, p=0.278, share>0=0.56, floored=0 (n=34) | 0.508 | 1 |

## EXPLORATORY (not pre-specified)

### (a) vs default: ln(median default regret / median config regret), positive = config better

Checkpoint 20

| suite | config | effect vs default |
|---|---|---|
| yahpo_lcbench | lhs-16 | mean -0.152 [-0.203, -0.111], median -0.116, p=4.37e-07, share>0=0.03, floored=0 (n=34) |
| yahpo_lcbench | lhs-4 | mean +0.076 [+0.057, +0.095], median +0.074, p=1.43e-06, share>0=0.88, floored=0 (n=34) |
| yahpo_lcbench | lhs-8 | mean +0.050 [+0.034, +0.067], median +0.053, p=2.51e-05, share>0=0.82, floored=0 (n=34) |
| yahpo_lcbench | random-16 | mean -0.167 [-0.213, -0.128], median -0.122, p=3.65e-07, share>0=0.00, floored=0 (n=34) |
| yahpo_lcbench | random-4 | mean +0.055 [+0.032, +0.079], median +0.048, p=0.000142, share>0=0.82, floored=0 (n=34) |
| yahpo_lcbench | random-8 | mean +0.012 [-0.016, +0.040], median +0.017, p=0.13, share>0=0.68, floored=0 (n=34) |
| yahpo_lcbench | sobol-16 | mean -0.193 [-0.270, -0.133], median -0.138, p=4.78e-07, share>0=0.03, floored=0 (n=34) |
| yahpo_lcbench | sobol-4 | mean +0.053 [+0.031, +0.077], median +0.035, p=0.000163, share>0=0.82, floored=0 (n=34) |
| yahpo_lcbench | sobol-8 | mean +0.035 [+0.008, +0.061], median +0.031, p=0.0246, share>0=0.71, floored=0 (n=34) |


Checkpoint 50

| suite | config | effect vs default |
|---|---|---|
| yahpo_lcbench | lhs-16 | mean -0.053 [-0.086, -0.016], median -0.039, p=0.000648, share>0=0.21, floored=0 (n=34) |
| yahpo_lcbench | lhs-4 | mean +0.055 [+0.023, +0.095], median +0.026, p=0.00959, share>0=0.65, floored=0 (n=34) |
| yahpo_lcbench | lhs-8 | mean +0.031 [+0.001, +0.062], median +0.021, p=0.0306, share>0=0.71, floored=0 (n=34) |
| yahpo_lcbench | random-16 | mean -0.066 [-0.089, -0.043], median -0.048, p=7.2e-06, share>0=0.12, floored=0 (n=34) |
| yahpo_lcbench | random-4 | mean +0.049 [+0.016, +0.088], median +0.017, p=0.0156, share>0=0.74, floored=0 (n=34) |
| yahpo_lcbench | random-8 | mean +0.017 [-0.008, +0.045], median +0.009, p=0.489, share>0=0.56, floored=0 (n=34) |
| yahpo_lcbench | sobol-16 | mean -0.083 [-0.116, -0.049], median -0.068, p=5.67e-05, share>0=0.18, floored=0 (n=34) |
| yahpo_lcbench | sobol-4 | mean +0.051 [+0.020, +0.087], median +0.026, p=0.00709, share>0=0.68, floored=0 (n=34) |
| yahpo_lcbench | sobol-8 | mean +0.034 [+0.008, +0.060], median +0.019, p=0.0142, share>0=0.68, floored=0 (n=34) |


Checkpoint 100

| suite | config | effect vs default |
|---|---|---|
| yahpo_lcbench | lhs-16 | mean -0.038 [-0.084, +0.008], median -0.028, p=0.0171, share>0=0.24, floored=0 (n=34) |
| yahpo_lcbench | lhs-4 | mean +0.061 [+0.005, +0.122], median +0.018, p=0.028, share>0=0.65, floored=0 (n=34) |
| yahpo_lcbench | lhs-8 | mean +0.040 [-0.004, +0.085], median +0.013, p=0.13, share>0=0.62, floored=0 (n=34) |
| yahpo_lcbench | random-16 | mean -0.049 [-0.093, -0.005], median -0.034, p=0.00785, share>0=0.29, floored=0 (n=34) |
| yahpo_lcbench | random-4 | mean +0.047 [-0.003, +0.095], median +0.036, p=0.00356, share>0=0.79, floored=0 (n=34) |
| yahpo_lcbench | random-8 | mean +0.024 [-0.019, +0.070], median +0.008, p=0.27, share>0=0.59, floored=0 (n=34) |
| yahpo_lcbench | sobol-16 | mean -0.068 [-0.122, -0.012], median -0.038, p=0.0163, share>0=0.29, floored=0 (n=34) |
| yahpo_lcbench | sobol-4 | mean +0.063 [+0.019, +0.112], median +0.014, p=0.0123, share>0=0.71, floored=0 (n=34) |
| yahpo_lcbench | sobol-8 | mean +0.036 [-0.006, +0.079], median +0.034, p=0.0523, share>0=0.68, floored=0 (n=34) |


Checkpoint 200

| suite | config | effect vs default |
|---|---|---|
| yahpo_lcbench | lhs-16 | mean -0.055 [-0.127, +0.013], median -0.015, p=0.135, share>0=0.35, floored=0 (n=34) |
| yahpo_lcbench | lhs-4 | mean +0.070 [-0.009, +0.144], median +0.020, p=0.0362, share>0=0.65, floored=0 (n=34) |
| yahpo_lcbench | lhs-8 | mean +0.038 [-0.019, +0.098], median +0.017, p=0.139, share>0=0.62, floored=0 (n=34) |
| yahpo_lcbench | random-16 | mean -0.077 [-0.162, -0.005], median -0.012, p=0.099, share>0=0.38, floored=0 (n=34) |
| yahpo_lcbench | random-4 | mean +0.061 [-0.030, +0.148], median +0.029, p=0.00419, share>0=0.74, floored=0 (n=34) |
| yahpo_lcbench | random-8 | mean +0.029 [-0.056, +0.105], median +0.017, p=0.156, share>0=0.59, floored=0 (n=34) |
| yahpo_lcbench | sobol-16 | mean -0.085 [-0.178, -0.007], median -0.016, p=0.0493, share>0=0.32, floored=0 (n=34) |
| yahpo_lcbench | sobol-4 | mean +0.085 [+0.020, +0.158], median +0.008, p=0.0922, share>0=0.56, floored=0 (n=34) |
| yahpo_lcbench | sobol-8 | mean +0.041 [-0.045, +0.128], median +0.030, p=0.0319, share>0=0.71, floored=0 (n=34) |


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

Checkpoint 100

| config | yahpo_lcbench |
|---|---|
| default | 5.85 |
| lhs-16 | 7.56 |
| lhs-4 | 4.56 |
| lhs-8 | 4.53 |
| random-16 | 7.72 |
| random-4 | 3.93 |
| random-8 | 5.01 |
| sobol-16 | 7.76 |
| sobol-4 | 3.96 |
| sobol-8 | 4.12 |

Checkpoint 200

| config | yahpo_lcbench |
|---|---|
| default | 5.94 |
| lhs-16 | 6.94 |
| lhs-4 | 4.47 |
| lhs-8 | 4.68 |
| random-16 | 7.34 |
| random-4 | 4.03 |
| random-8 | 5.09 |
| sobol-16 | 7.43 |
| sobol-4 | 4.81 |
| sobol-8 | 4.28 |

### (c) reliability: ln(p90 regret of random-k / p90 of design-k) at equal k

Per task, p90 over seeds with a bootstrap CI over seeds. Cells: mean ln ratio over tasks; tasks whose CI is entirely above 0 (design more reliable) / entirely below 0.

Checkpoint 20

| suite | design | k | mean ln ratio | CI above 0 / below 0 |
|---|---|---|---|---|
| yahpo_lcbench | sobol | 4 | +0.022 | 1/0 of 34 |
| yahpo_lcbench | sobol | 8 | +0.029 | 3/0 of 34 |
| yahpo_lcbench | sobol | 16 | +0.012 | 2/3 of 34 |
| yahpo_lcbench | lhs | 4 | +0.041 | 2/0 of 34 |
| yahpo_lcbench | lhs | 8 | +0.073 | 2/0 of 34 |
| yahpo_lcbench | lhs | 16 | +0.083 | 5/0 of 34 |

Checkpoint 50

| suite | design | k | mean ln ratio | CI above 0 / below 0 |
|---|---|---|---|---|
| yahpo_lcbench | sobol | 4 | +0.045 | 1/0 of 34 |
| yahpo_lcbench | sobol | 8 | +0.020 | 1/0 of 34 |
| yahpo_lcbench | sobol | 16 | -0.023 | 1/2 of 34 |
| yahpo_lcbench | lhs | 4 | +0.054 | 3/0 of 34 |
| yahpo_lcbench | lhs | 8 | +0.069 | 2/0 of 34 |
| yahpo_lcbench | lhs | 16 | +0.056 | 1/0 of 34 |

Checkpoint 100

| suite | design | k | mean ln ratio | CI above 0 / below 0 |
|---|---|---|---|---|
| yahpo_lcbench | sobol | 4 | +0.080 | 1/0 of 34 |
| yahpo_lcbench | sobol | 8 | +0.030 | 3/0 of 34 |
| yahpo_lcbench | sobol | 16 | -0.001 | 0/0 of 34 |
| yahpo_lcbench | lhs | 4 | +0.066 | 2/3 of 34 |
| yahpo_lcbench | lhs | 8 | +0.057 | 2/0 of 34 |
| yahpo_lcbench | lhs | 16 | +0.019 | 1/0 of 34 |

Checkpoint 200

| suite | design | k | mean ln ratio | CI above 0 / below 0 |
|---|---|---|---|---|
| yahpo_lcbench | sobol | 4 | +0.089 | 1/0 of 34 |
| yahpo_lcbench | sobol | 8 | +0.071 | 4/0 of 34 |
| yahpo_lcbench | sobol | 16 | +0.006 | 0/1 of 34 |
| yahpo_lcbench | lhs | 4 | +0.074 | 3/2 of 34 |
| yahpo_lcbench | lhs | 8 | +0.070 | 2/0 of 34 |
| yahpo_lcbench | lhs | 16 | +0.026 | 1/0 of 34 |

