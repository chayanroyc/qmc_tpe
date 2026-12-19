# Small-budget summary

Question (pre-specified, primary): at a tiny budget, does an evenly spread startup beat a random startup of the SAME size? Primary: oracle regret at 20 trials, effect = ln(median regret of random-k / median regret of sobol-k or lhs-k), k = 4, 8, 16. Positive = evenly spread is better. Medians are over seeds and floored at 1e-12 before the log. Across tasks, per suite: mean effect, bootstrap 95% CI over tasks (seeded), Wilcoxon signed-rank p over tasks, share of tasks with effect > 0. No pooling across suites; hpolib is not used for a headline. Floored tasks (either arm's median regret at the 1e-12 floor) give effects near +/-27.6; the median effect and the floored count are shown next to each mean. Wilcoxon: zsplit zeros, exact for <= 25 tasks, normal approximation otherwise.
Verified seeds per cell (min over tasks, common to all configs): 100. Tasks used: jahs: 3.

## PRIMARY: oracle regret at 20 trials

| suite | design | k | effect vs random-k | p_holm |
|---|---|---|---|---|
| jahs | sobol | 4 | mean +0.023 [-0.076, +0.144], median +0.001, p=0.75, share>0=0.67, floored=0 (n=3) | - |
| jahs | sobol | 8 | mean +0.014 [-0.007, +0.044], median +0.004, p=0.75, share>0=0.67, floored=0 (n=3) | - |
| jahs | sobol | 16 | mean -0.059 [-0.134, -0.018], median -0.024, p=0.25, share>0=0.00, floored=0 (n=3) | - |
| jahs | lhs | 4 | mean +0.023 [+0.011, +0.045], median +0.013, p=0.25, share>0=1.00, floored=0 (n=3) | - |
| jahs | lhs | 8 | mean -0.033 [-0.053, -0.004], median -0.043, p=0.25, share>0=0.00, floored=0 (n=3) | - |
| jahs | lhs | 16 | mean -0.077 [-0.132, +0.022], median -0.121, p=0.5, share>0=0.33, floored=0 (n=3) | - |

p_holm: Holm adjustment across suites with more than 5 tasks, per (design, k); '-' for suites with 5 or fewer tasks.

Note: jahs: with 3 tasks the smallest possible two-sided Wilcoxon p is 0.250, so it cannot reach 0.05.

Final-reference rule (yahpo_lcbench, jahs): per task, optimum = max(stored reference, best oracle_best_true over all rows); amount raised: jahs/cifar10: 0, jahs/colorectal_histology: 0, jahs/fashion_mnist: 0.05347.

## ROBUSTNESS (rank-based, no optimum needed): P(design-k regret < random-k regret) at 20 trials

Mann-Whitney AUC over all seed pairs per task, ties count 0.5. 0.5 = no difference; above 0.5 = evenly spread better. Cells: mean AUC over tasks; tasks with AUC > 0.5.

| suite | design | k | mean AUC | tasks AUC>0.5 |
|---|---|---|---|---|
| jahs | sobol | 4 | 0.510 | 2/3 |
| jahs | sobol | 8 | 0.503 | 2/3 |
| jahs | sobol | 16 | 0.460 | 1/3 |
| jahs | lhs | 4 | 0.510 | 1/3 |
| jahs | lhs | 8 | 0.495 | 2/3 |
| jahs | lhs | 16 | 0.452 | 0/3 |

## PER TASK (suites with 5 or fewer tasks)

Too few tasks for a test across tasks, so each task is tested on its own seeds. AUC = P(row config regret < compared config regret) over all seed pairs, ties 0.5; above 0.5 = row config better. p: two-sided Mann-Whitney U over seeds. p_holm: Holm across all rows of the same table.

### (a) evenly spread vs random start of the same size, at 20 trials

| task | config | compared with | AUC | p | p_holm |
|---|---|---|---|---|---|
| jahs/cifar10 | sobol-4 | random-4 | 0.512 | 0.763 | 1 |
| jahs/cifar10 | sobol-8 | random-8 | 0.515 | 0.72 | 1 |
| jahs/cifar10 | sobol-16 | random-16 | 0.428 | 0.0804 | 1 |
| jahs/cifar10 | lhs-4 | random-4 | 0.495 | 0.906 | 1 |
| jahs/cifar10 | lhs-8 | random-8 | 0.473 | 0.506 | 1 |
| jahs/cifar10 | lhs-16 | random-16 | 0.439 | 0.138 | 1 |
| jahs/colorectal_histology | sobol-4 | random-4 | 0.561 | 0.135 | 1 |
| jahs/colorectal_histology | sobol-8 | random-8 | 0.516 | 0.691 | 1 |
| jahs/colorectal_histology | sobol-16 | random-16 | 0.503 | 0.943 | 1 |
| jahs/colorectal_histology | lhs-4 | random-4 | 0.536 | 0.385 | 1 |
| jahs/colorectal_histology | lhs-8 | random-8 | 0.506 | 0.877 | 1 |
| jahs/colorectal_histology | lhs-16 | random-16 | 0.463 | 0.365 | 1 |
| jahs/fashion_mnist | sobol-4 | random-4 | 0.455 | 0.272 | 1 |
| jahs/fashion_mnist | sobol-8 | random-8 | 0.477 | 0.574 | 1 |
| jahs/fashion_mnist | sobol-16 | random-16 | 0.448 | 0.208 | 1 |
| jahs/fashion_mnist | lhs-4 | random-4 | 0.499 | 0.991 | 1 |
| jahs/fashion_mnist | lhs-8 | random-8 | 0.505 | 0.894 | 1 |
| jahs/fashion_mnist | lhs-16 | random-16 | 0.454 | 0.259 | 1 |

### (b) each config vs default TPE, at 20 trials

| task | config | compared with | AUC | p | p_holm |
|---|---|---|---|---|---|
| jahs/cifar10 | lhs-16 | default | 0.380 | 0.00325 | 0.0845 |
| jahs/cifar10 | lhs-4 | default | 0.496 | 0.923 | 1 |
| jahs/cifar10 | lhs-8 | default | 0.481 | 0.645 | 1 |
| jahs/cifar10 | random-16 | default | 0.445 | 0.18 | 1 |
| jahs/cifar10 | random-4 | default | 0.504 | 0.925 | 1 |
| jahs/cifar10 | random-8 | default | 0.515 | 0.72 | 1 |
| jahs/cifar10 | sobol-16 | default | 0.369 | 0.00135 | 0.0365 |
| jahs/cifar10 | sobol-4 | default | 0.518 | 0.665 | 1 |
| jahs/cifar10 | sobol-8 | default | 0.529 | 0.481 | 1 |
| jahs/colorectal_histology | lhs-16 | default | 0.433 | 0.101 | 1 |
| jahs/colorectal_histology | lhs-4 | default | 0.554 | 0.19 | 1 |
| jahs/colorectal_histology | lhs-8 | default | 0.545 | 0.275 | 1 |
| jahs/colorectal_histology | random-16 | default | 0.471 | 0.478 | 1 |
| jahs/colorectal_histology | random-4 | default | 0.524 | 0.557 | 1 |
| jahs/colorectal_histology | random-8 | default | 0.548 | 0.245 | 1 |
| jahs/colorectal_histology | sobol-16 | default | 0.472 | 0.488 | 1 |
| jahs/colorectal_histology | sobol-4 | default | 0.588 | 0.0326 | 0.75 |
| jahs/colorectal_histology | sobol-8 | default | 0.551 | 0.214 | 1 |
| jahs/fashion_mnist | lhs-16 | default | 0.389 | 0.00666 | 0.16 |
| jahs/fashion_mnist | lhs-4 | default | 0.456 | 0.285 | 1 |
| jahs/fashion_mnist | lhs-8 | default | 0.499 | 0.991 | 1 |
| jahs/fashion_mnist | random-16 | default | 0.434 | 0.106 | 1 |
| jahs/fashion_mnist | random-4 | default | 0.459 | 0.318 | 1 |
| jahs/fashion_mnist | random-8 | default | 0.495 | 0.902 | 1 |
| jahs/fashion_mnist | sobol-16 | default | 0.381 | 0.00354 | 0.0886 |
| jahs/fashion_mnist | sobol-4 | default | 0.416 | 0.0395 | 0.87 |
| jahs/fashion_mnist | sobol-8 | default | 0.471 | 0.485 | 1 |

### (b) each config vs default TPE, at 50 trials

| task | config | compared with | AUC | p | p_holm |
|---|---|---|---|---|---|
| jahs/cifar10 | lhs-16 | default | 0.409 | 0.0266 | 0.718 |
| jahs/cifar10 | lhs-4 | default | 0.515 | 0.713 | 1 |
| jahs/cifar10 | lhs-8 | default | 0.450 | 0.226 | 1 |
| jahs/cifar10 | random-16 | default | 0.477 | 0.578 | 1 |
| jahs/cifar10 | random-4 | default | 0.477 | 0.575 | 1 |
| jahs/cifar10 | random-8 | default | 0.441 | 0.148 | 1 |
| jahs/cifar10 | sobol-16 | default | 0.467 | 0.42 | 1 |
| jahs/cifar10 | sobol-4 | default | 0.479 | 0.602 | 1 |
| jahs/cifar10 | sobol-8 | default | 0.476 | 0.552 | 1 |
| jahs/colorectal_histology | lhs-16 | default | 0.476 | 0.557 | 1 |
| jahs/colorectal_histology | lhs-4 | default | 0.536 | 0.382 | 1 |
| jahs/colorectal_histology | lhs-8 | default | 0.534 | 0.407 | 1 |
| jahs/colorectal_histology | random-16 | default | 0.455 | 0.268 | 1 |
| jahs/colorectal_histology | random-4 | default | 0.502 | 0.964 | 1 |
| jahs/colorectal_histology | random-8 | default | 0.487 | 0.746 | 1 |
| jahs/colorectal_histology | sobol-16 | default | 0.479 | 0.604 | 1 |
| jahs/colorectal_histology | sobol-4 | default | 0.541 | 0.313 | 1 |
| jahs/colorectal_histology | sobol-8 | default | 0.512 | 0.778 | 1 |
| jahs/fashion_mnist | lhs-16 | default | 0.419 | 0.0468 | 1 |
| jahs/fashion_mnist | lhs-4 | default | 0.456 | 0.282 | 1 |
| jahs/fashion_mnist | lhs-8 | default | 0.456 | 0.284 | 1 |
| jahs/fashion_mnist | random-16 | default | 0.457 | 0.298 | 1 |
| jahs/fashion_mnist | random-4 | default | 0.423 | 0.0604 | 1 |
| jahs/fashion_mnist | random-8 | default | 0.487 | 0.754 | 1 |
| jahs/fashion_mnist | sobol-16 | default | 0.416 | 0.0411 | 1 |
| jahs/fashion_mnist | sobol-4 | default | 0.471 | 0.485 | 1 |
| jahs/fashion_mnist | sobol-8 | default | 0.446 | 0.188 | 1 |

## START-ONLY: regret at trial k (design alone, before TPE)

Effect = ln(median regret random-k / median regret design-k) at checkpoint k. Positive = evenly spread better.

Checkpoint 4

| suite | design | effect vs random-4 |
|---|---|---|
| jahs | sobol | mean +0.020 [-0.058, +0.101], median +0.017, p=0.75, share>0=0.67, floored=0 (n=3) |
| jahs | lhs | mean +0.009 [-0.057, +0.062], median +0.022, p=0.75, share>0=0.67, floored=0 (n=3) |

Checkpoint 8

| suite | design | effect vs random-8 |
|---|---|---|
| jahs | sobol | mean -0.032 [-0.076, +0.050], median -0.069, p=0.5, share>0=0.33, floored=0 (n=3) |
| jahs | lhs | mean -0.043 [-0.127, +0.018], median -0.020, p=0.5, share>0=0.33, floored=0 (n=3) |

Checkpoint 16

| suite | design | effect vs random-16 |
|---|---|---|
| jahs | sobol | mean -0.101 [-0.144, -0.045], median -0.114, p=0.25, share>0=0.00, floored=0 (n=3) |
| jahs | lhs | mean -0.100 [-0.198, -0.034], median -0.067, p=0.25, share>0=0.00, floored=0 (n=3) |

## CO-PRIMARY: regret over the whole run, AUC to trial 20

Per run, AUC = mean over trials 1..B of ln(oracle regret + 1e-12). Effect = median AUC(random-k) minus median AUC(design-k) per task; positive = evenly spread is better.

| suite | design | k | effect vs random-k |
|---|---|---|---|
| jahs | sobol | 4 | mean +0.060 [-0.088, +0.148], median +0.120, p=0.5, share>0=0.67, floored=0 (n=3) |
| jahs | sobol | 8 | mean -0.031 [-0.086, +0.075], median -0.081, p=0.5, share>0=0.33, floored=0 (n=3) |
| jahs | sobol | 16 | mean -0.039 [-0.059, -0.011], median -0.047, p=0.25, share>0=0.00, floored=0 (n=3) |
| jahs | lhs | 4 | mean +0.042 [-0.056, +0.126], median +0.058, p=0.5, share>0=0.67, floored=0 (n=3) |
| jahs | lhs | 8 | mean -0.011 [-0.043, +0.010], median -0.001, p=0.75, share>0=0.33, floored=0 (n=3) |
| jahs | lhs | 16 | mean -0.024 [-0.076, +0.004], median +0.001, p=1, share>0=0.67, floored=0 (n=3) |

Floored here means the median regret at trial B is at the floor for either arm.

Note: jahs: with 3 tasks the smallest possible two-sided Wilcoxon p is 0.250, so it cannot reach 0.05.

## CO-PRIMARY: regret over the whole run, AUC to trial 50

Per run, AUC = mean over trials 1..B of ln(oracle regret + 1e-12). Effect = median AUC(random-k) minus median AUC(design-k) per task; positive = evenly spread is better.

| suite | design | k | effect vs random-k |
|---|---|---|---|
| jahs | sobol | 4 | mean +0.064 [+0.004, +0.182], median +0.006, p=0.25, share>0=1.00, floored=0 (n=3) |
| jahs | sobol | 8 | mean +0.049 [-0.009, +0.090], median +0.067, p=0.5, share>0=0.67, floored=0 (n=3) |
| jahs | sobol | 16 | mean -0.068 [-0.133, -0.024], median -0.047, p=0.25, share>0=0.00, floored=0 (n=3) |
| jahs | lhs | 4 | mean +0.052 [-0.003, +0.104], median +0.055, p=0.5, share>0=0.67, floored=0 (n=3) |
| jahs | lhs | 8 | mean +0.012 [-0.019, +0.037], median +0.018, p=0.75, share>0=0.67, floored=0 (n=3) |
| jahs | lhs | 16 | mean -0.076 [-0.184, -0.017], median -0.027, p=0.25, share>0=0.00, floored=0 (n=3) |

Floored here means the median regret at trial B is at the floor for either arm.

Note: jahs: with 3 tasks the smallest possible two-sided Wilcoxon p is 0.250, so it cannot reach 0.05.

## EXPLORATORY (not pre-specified)

### (a) vs default: ln(median default regret / median config regret), positive = config better

Checkpoint 20

| suite | config | effect vs default |
|---|---|---|
| jahs | lhs-16 | mean -0.196 [-0.260, -0.159], median -0.168, p=0.25, share>0=0.00, floored=0 (n=3) |
| jahs | lhs-4 | mean +0.023 [-0.065, +0.093], median +0.041, p=0.75, share>0=0.67, floored=0 (n=3) |
| jahs | lhs-8 | mean +0.020 [-0.023, +0.095], median -0.011, p=1, share>0=0.33, floored=0 (n=3) |
| jahs | random-16 | mean -0.119 [-0.190, -0.038], median -0.128, p=0.25, share>0=0.00, floored=0 (n=3) |
| jahs | random-4 | mean +0.000 [-0.076, +0.048], median +0.028, p=1, share>0=0.67, floored=0 (n=3) |
| jahs | random-8 | mean +0.053 [-0.008, +0.138], median +0.029, p=0.5, share>0=0.67, floored=0 (n=3) |
| jahs | sobol-16 | mean -0.178 [-0.263, -0.057], median -0.215, p=0.25, share>0=0.00, floored=0 (n=3) |
| jahs | sobol-4 | mean +0.023 [-0.152, +0.192], median +0.030, p=0.75, share>0=0.67, floored=0 (n=3) |
| jahs | sobol-8 | mean +0.067 [-0.015, +0.183], median +0.033, p=0.5, share>0=0.67, floored=0 (n=3) |

Note: jahs: with 3 tasks the smallest possible two-sided Wilcoxon p is 0.250, so it cannot reach 0.05.

Checkpoint 50

| suite | config | effect vs default |
|---|---|---|
| jahs | lhs-16 | mean -0.121 [-0.211, -0.075], median -0.078, p=0.25, share>0=0.00, floored=0 (n=3) |
| jahs | lhs-4 | mean -0.028 [-0.074, +0.057], median -0.066, p=0.5, share>0=0.33, floored=0 (n=3) |
| jahs | lhs-8 | mean -0.045 [-0.119, +0.028], median -0.045, p=0.5, share>0=0.33, floored=0 (n=3) |
| jahs | random-16 | mean -0.105 [-0.127, -0.066], median -0.123, p=0.25, share>0=0.00, floored=0 (n=3) |
| jahs | random-4 | mean -0.064 [-0.087, -0.040], median -0.064, p=0.25, share>0=0.00, floored=0 (n=3) |
| jahs | random-8 | mean -0.099 [-0.173, +0.002], median -0.125, p=0.5, share>0=0.33, floored=0 (n=3) |
| jahs | sobol-16 | mean -0.117 [-0.187, -0.049], median -0.114, p=0.25, share>0=0.00, floored=0 (n=3) |
| jahs | sobol-4 | mean -0.020 [-0.101, +0.083], median -0.043, p=0.75, share>0=0.33, floored=0 (n=3) |
| jahs | sobol-8 | mean -0.026 [-0.136, +0.152], median -0.095, p=1, share>0=0.33, floored=0 (n=3) |

Note: jahs: with 3 tasks the smallest possible two-sided Wilcoxon p is 0.250, so it cannot reach 0.05.

### (b) average rank of all configs by median regret, checkpoints >= 16, per suite (rank 1 = best)

Checkpoint 20

| config | jahs |
|---|---|
| default | 4.67 |
| lhs-16 | 9.00 |
| lhs-4 | 3.67 |
| lhs-8 | 4.67 |
| random-16 | 8.33 |
| random-4 | 5.67 |
| random-8 | 3.00 |
| sobol-16 | 9.67 |
| sobol-4 | 3.67 |
| sobol-8 | 2.67 |

Checkpoint 30

| config | jahs |
|---|---|
| default | 3.67 |
| lhs-16 | 8.33 |
| lhs-4 | 4.33 |
| lhs-8 | 5.00 |
| random-16 | 6.00 |
| random-4 | 5.67 |
| random-8 | 5.67 |
| sobol-16 | 8.00 |
| sobol-4 | 5.00 |
| sobol-8 | 3.33 |

Checkpoint 50

| config | jahs |
|---|---|
| default | 2.67 |
| lhs-16 | 8.33 |
| lhs-4 | 4.00 |
| lhs-8 | 4.67 |
| random-16 | 7.33 |
| random-4 | 5.33 |
| random-8 | 6.33 |
| sobol-16 | 7.33 |
| sobol-4 | 3.00 |
| sobol-8 | 6.00 |

### (c) reliability: ln(p90 regret of random-k / p90 of design-k) at equal k

Per task, p90 over seeds with a bootstrap CI over seeds. Cells: mean ln ratio over tasks; tasks whose CI is entirely above 0 (design more reliable) / entirely below 0.

Checkpoint 20

| suite | design | k | mean ln ratio | CI above 0 / below 0 |
|---|---|---|---|---|
| jahs | sobol | 4 | +0.086 | 0/0 of 3 |
| jahs | sobol | 8 | +0.049 | 0/0 of 3 |
| jahs | sobol | 16 | -0.024 | 0/0 of 3 |
| jahs | lhs | 4 | +0.127 | 0/0 of 3 |
| jahs | lhs | 8 | +0.025 | 0/0 of 3 |
| jahs | lhs | 16 | -0.093 | 0/0 of 3 |

Checkpoint 50

| suite | design | k | mean ln ratio | CI above 0 / below 0 |
|---|---|---|---|---|
| jahs | sobol | 4 | +0.072 | 0/0 of 3 |
| jahs | sobol | 8 | +0.019 | 0/0 of 3 |
| jahs | sobol | 16 | -0.027 | 0/0 of 3 |
| jahs | lhs | 4 | +0.046 | 0/0 of 3 |
| jahs | lhs | 8 | +0.128 | 1/0 of 3 |
| jahs | lhs | 16 | -0.118 | 0/1 of 3 |

