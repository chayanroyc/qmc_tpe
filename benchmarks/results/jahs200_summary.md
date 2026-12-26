# Small-budget summary

Question (pre-specified, primary): at a tiny budget, does an evenly spread startup beat a random startup of the SAME size? Primary: oracle regret at 20 trials, effect = ln(median regret of random-k / median regret of sobol-k or lhs-k), k = 4, 8, 16. Positive = evenly spread is better. Medians are over seeds and floored at 1e-12 before the log. Across tasks, per suite: mean effect, bootstrap 95% CI over tasks (seeded), Wilcoxon signed-rank p over tasks, share of tasks with effect > 0. No pooling across suites; hpolib is not used for a headline. Floored tasks (either arm's median regret at the 1e-12 floor) give effects near +/-27.6; the median effect and the floored count are shown next to each mean. Wilcoxon: zsplit zeros, exact for <= 25 tasks, normal approximation otherwise.
Verified seeds per cell (min over tasks, common to all configs): 100. Tasks used: jahs: 3.

## PRIMARY: oracle regret at 20 trials

| suite | design | k | effect vs random-k | p_holm |
|---|---|---|---|---|
| jahs | sobol | 4 | mean +0.020 [-0.074, +0.133], median +0.001, p=0.75, share>0=0.67, floored=0 (n=3) | - |
| jahs | sobol | 8 | mean +0.013 [-0.007, +0.041], median +0.004, p=0.75, share>0=0.67, floored=0 (n=3) | - |
| jahs | sobol | 16 | mean -0.055 [-0.126, -0.017], median -0.024, p=0.25, share>0=0.00, floored=0 (n=3) | - |
| jahs | lhs | 4 | mean +0.021 [+0.011, +0.042], median +0.012, p=0.25, share>0=1.00, floored=0 (n=3) | - |
| jahs | lhs | 8 | mean -0.031 [-0.049, -0.003], median -0.040, p=0.25, share>0=0.00, floored=0 (n=3) | - |
| jahs | lhs | 16 | mean -0.071 [-0.123, +0.022], median -0.113, p=0.5, share>0=0.33, floored=0 (n=3) | - |

p_holm: Holm adjustment across suites with more than 5 tasks, per (design, k); '-' for suites with 5 or fewer tasks.

Note: jahs: with 3 tasks the smallest possible two-sided Wilcoxon p is 0.250, so it cannot reach 0.05.

Final-reference rule (yahpo_lcbench, jahs): per task, optimum = max(stored reference, best oracle_best_true over all rows); amount raised: jahs/cifar10: 0.268, jahs/colorectal_histology: 0.1519, jahs/fashion_mnist: 0.07872.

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
| jahs | sobol | mean +0.020 [-0.057, +0.099], median +0.017, p=0.75, share>0=0.67, floored=0 (n=3) |
| jahs | lhs | mean +0.008 [-0.056, +0.060], median +0.021, p=0.75, share>0=0.67, floored=0 (n=3) |

Checkpoint 8

| suite | design | effect vs random-8 |
|---|---|---|
| jahs | sobol | mean -0.031 [-0.075, +0.049], median -0.066, p=0.5, share>0=0.33, floored=0 (n=3) |
| jahs | lhs | mean -0.042 [-0.125, +0.017], median -0.020, p=0.5, share>0=0.33, floored=0 (n=3) |

Checkpoint 16

| suite | design | effect vs random-16 |
|---|---|---|
| jahs | sobol | mean -0.097 [-0.137, -0.043], median -0.112, p=0.25, share>0=0.00, floored=0 (n=3) |
| jahs | lhs | mean -0.095 [-0.188, -0.034], median -0.064, p=0.25, share>0=0.00, floored=0 (n=3) |

## CO-PRIMARY: regret over the whole run, AUC to trial 20

Per run, AUC = mean over trials 1..B of ln(oracle regret + 1e-12). Effect = median AUC(random-k) minus median AUC(design-k) per task; positive = evenly spread is better.

| suite | design | k | effect vs random-k |
|---|---|---|---|
| jahs | sobol | 4 | mean +0.057 [-0.086, +0.131], median +0.125, p=0.5, share>0=0.67, floored=0 (n=3) |
| jahs | sobol | 8 | mean -0.027 [-0.080, +0.070], median -0.072, p=0.5, share>0=0.33, floored=0 (n=3) |
| jahs | sobol | 16 | mean -0.034 [-0.051, -0.007], median -0.044, p=0.25, share>0=0.00, floored=0 (n=3) |
| jahs | lhs | 4 | mean +0.041 [-0.056, +0.116], median +0.061, p=0.5, share>0=0.67, floored=0 (n=3) |
| jahs | lhs | 8 | mean -0.009 [-0.043, +0.014], median +0.001, p=1, share>0=0.67, floored=0 (n=3) |
| jahs | lhs | 16 | mean -0.019 [-0.069, +0.006], median +0.005, p=1, share>0=0.67, floored=0 (n=3) |

Floored here means the median regret at trial B is at the floor for either arm.

Note: jahs: with 3 tasks the smallest possible two-sided Wilcoxon p is 0.250, so it cannot reach 0.05.

## CO-PRIMARY: regret over the whole run, AUC to trial 50

Per run, AUC = mean over trials 1..B of ln(oracle regret + 1e-12). Effect = median AUC(random-k) minus median AUC(design-k) per task; positive = evenly spread is better.

| suite | design | k | effect vs random-k |
|---|---|---|---|
| jahs | sobol | 4 | mean +0.055 [+0.009, +0.145], median +0.010, p=0.25, share>0=1.00, floored=0 (n=3) |
| jahs | sobol | 8 | mean +0.042 [-0.011, +0.089], median +0.049, p=0.5, share>0=0.67, floored=0 (n=3) |
| jahs | sobol | 16 | mean -0.062 [-0.120, -0.018], median -0.050, p=0.25, share>0=0.00, floored=0 (n=3) |
| jahs | lhs | 4 | mean +0.050 [-0.003, +0.098], median +0.054, p=0.5, share>0=0.67, floored=0 (n=3) |
| jahs | lhs | 8 | mean +0.005 [-0.023, +0.026], median +0.011, p=0.75, share>0=0.67, floored=0 (n=3) |
| jahs | lhs | 16 | mean -0.073 [-0.165, -0.024], median -0.029, p=0.25, share>0=0.00, floored=0 (n=3) |

Floored here means the median regret at trial B is at the floor for either arm.

Note: jahs: with 3 tasks the smallest possible two-sided Wilcoxon p is 0.250, so it cannot reach 0.05.

## LONGER RUNS (rules fixed before the results were seen)

Two questions, judged at 200 trials; earlier budgets show the trend. (a) Does a start of 4, 8 or 16 differ from default TPE? (b) Does an evenly spread start beat a random start of the same size? Clear = p_holm < 0.05, with Holm over all rows of one table. Suites with more than 5 tasks: effect = ln(median regret of the compared config / median regret of the row config), Wilcoxon over tasks, and mean AUC over tasks. Suites with 5 or fewer tasks: each task on its own seeds, Mann-Whitney U. Positive effect or AUC above 0.5 = row config better. Rule for the default: change 10 to 4 only if lhs-4 is clearly better than default TPE on LCBench and not clearly worse on any JAHS task, both at 200 trials.

### (a) each config vs default TPE, jahs, at 50 trials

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

### (a) each config vs default TPE, jahs, at 100 trials

| task | config | compared with | AUC | p | p_holm |
|---|---|---|---|---|---|
| jahs/cifar10 | lhs-16 | default | 0.471 | 0.478 | 1 |
| jahs/cifar10 | lhs-4 | default | 0.503 | 0.935 | 1 |
| jahs/cifar10 | lhs-8 | default | 0.461 | 0.335 | 1 |
| jahs/cifar10 | random-16 | default | 0.504 | 0.927 | 1 |
| jahs/cifar10 | random-4 | default | 0.487 | 0.755 | 1 |
| jahs/cifar10 | random-8 | default | 0.430 | 0.0856 | 1 |
| jahs/cifar10 | sobol-16 | default | 0.510 | 0.798 | 1 |
| jahs/cifar10 | sobol-4 | default | 0.482 | 0.656 | 1 |
| jahs/cifar10 | sobol-8 | default | 0.476 | 0.557 | 1 |
| jahs/colorectal_histology | lhs-16 | default | 0.486 | 0.742 | 1 |
| jahs/colorectal_histology | lhs-4 | default | 0.549 | 0.228 | 1 |
| jahs/colorectal_histology | lhs-8 | default | 0.550 | 0.224 | 1 |
| jahs/colorectal_histology | random-16 | default | 0.465 | 0.392 | 1 |
| jahs/colorectal_histology | random-4 | default | 0.515 | 0.722 | 1 |
| jahs/colorectal_histology | random-8 | default | 0.505 | 0.896 | 1 |
| jahs/colorectal_histology | sobol-16 | default | 0.510 | 0.802 | 1 |
| jahs/colorectal_histology | sobol-4 | default | 0.543 | 0.29 | 1 |
| jahs/colorectal_histology | sobol-8 | default | 0.500 | 0.999 | 1 |
| jahs/fashion_mnist | lhs-16 | default | 0.455 | 0.269 | 1 |
| jahs/fashion_mnist | lhs-4 | default | 0.476 | 0.562 | 1 |
| jahs/fashion_mnist | lhs-8 | default | 0.501 | 0.983 | 1 |
| jahs/fashion_mnist | random-16 | default | 0.473 | 0.508 | 1 |
| jahs/fashion_mnist | random-4 | default | 0.414 | 0.0363 | 0.979 |
| jahs/fashion_mnist | random-8 | default | 0.532 | 0.434 | 1 |
| jahs/fashion_mnist | sobol-16 | default | 0.469 | 0.447 | 1 |
| jahs/fashion_mnist | sobol-4 | default | 0.479 | 0.609 | 1 |
| jahs/fashion_mnist | sobol-8 | default | 0.471 | 0.473 | 1 |

### (a) each config vs default TPE, jahs, at 200 trials

| task | config | compared with | AUC | p | p_holm |
|---|---|---|---|---|---|
| jahs/cifar10 | lhs-16 | default | 0.548 | 0.236 | 1 |
| jahs/cifar10 | lhs-4 | default | 0.520 | 0.631 | 1 |
| jahs/cifar10 | lhs-8 | default | 0.540 | 0.324 | 1 |
| jahs/cifar10 | random-16 | default | 0.513 | 0.75 | 1 |
| jahs/cifar10 | random-4 | default | 0.529 | 0.476 | 1 |
| jahs/cifar10 | random-8 | default | 0.466 | 0.412 | 1 |
| jahs/cifar10 | sobol-16 | default | 0.481 | 0.638 | 1 |
| jahs/cifar10 | sobol-4 | default | 0.512 | 0.769 | 1 |
| jahs/cifar10 | sobol-8 | default | 0.535 | 0.389 | 1 |
| jahs/colorectal_histology | lhs-16 | default | 0.508 | 0.855 | 1 |
| jahs/colorectal_histology | lhs-4 | default | 0.577 | 0.0596 | 1 |
| jahs/colorectal_histology | lhs-8 | default | 0.593 | 0.023 | 0.621 |
| jahs/colorectal_histology | random-16 | default | 0.490 | 0.812 | 1 |
| jahs/colorectal_histology | random-4 | default | 0.574 | 0.0723 | 1 |
| jahs/colorectal_histology | random-8 | default | 0.561 | 0.133 | 1 |
| jahs/colorectal_histology | sobol-16 | default | 0.534 | 0.406 | 1 |
| jahs/colorectal_histology | sobol-4 | default | 0.555 | 0.18 | 1 |
| jahs/colorectal_histology | sobol-8 | default | 0.526 | 0.532 | 1 |
| jahs/fashion_mnist | lhs-16 | default | 0.453 | 0.247 | 1 |
| jahs/fashion_mnist | lhs-4 | default | 0.480 | 0.624 | 1 |
| jahs/fashion_mnist | lhs-8 | default | 0.518 | 0.656 | 1 |
| jahs/fashion_mnist | random-16 | default | 0.491 | 0.823 | 1 |
| jahs/fashion_mnist | random-4 | default | 0.462 | 0.354 | 1 |
| jahs/fashion_mnist | random-8 | default | 0.527 | 0.515 | 1 |
| jahs/fashion_mnist | sobol-16 | default | 0.552 | 0.207 | 1 |
| jahs/fashion_mnist | sobol-4 | default | 0.495 | 0.9 | 1 |
| jahs/fashion_mnist | sobol-8 | default | 0.494 | 0.892 | 1 |

### (b) evenly spread vs random start of the same size, jahs, at 50 trials

| task | config | compared with | AUC | p | p_holm |
|---|---|---|---|---|---|
| jahs/cifar10 | sobol-4 | random-4 | 0.495 | 0.9 | 1 |
| jahs/cifar10 | sobol-8 | random-8 | 0.538 | 0.359 | 1 |
| jahs/cifar10 | sobol-16 | random-16 | 0.488 | 0.772 | 1 |
| jahs/cifar10 | lhs-4 | random-4 | 0.527 | 0.516 | 1 |
| jahs/cifar10 | lhs-8 | random-8 | 0.522 | 0.588 | 1 |
| jahs/cifar10 | lhs-16 | random-16 | 0.426 | 0.0727 | 1 |
| jahs/colorectal_histology | sobol-4 | random-4 | 0.540 | 0.329 | 1 |
| jahs/colorectal_histology | sobol-8 | random-8 | 0.511 | 0.783 | 1 |
| jahs/colorectal_histology | sobol-16 | random-16 | 0.523 | 0.568 | 1 |
| jahs/colorectal_histology | lhs-4 | random-4 | 0.536 | 0.381 | 1 |
| jahs/colorectal_histology | lhs-8 | random-8 | 0.554 | 0.188 | 1 |
| jahs/colorectal_histology | lhs-16 | random-16 | 0.512 | 0.772 | 1 |
| jahs/fashion_mnist | sobol-4 | random-4 | 0.546 | 0.261 | 1 |
| jahs/fashion_mnist | sobol-8 | random-8 | 0.458 | 0.302 | 1 |
| jahs/fashion_mnist | sobol-16 | random-16 | 0.458 | 0.307 | 1 |
| jahs/fashion_mnist | lhs-4 | random-4 | 0.536 | 0.376 | 1 |
| jahs/fashion_mnist | lhs-8 | random-8 | 0.463 | 0.372 | 1 |
| jahs/fashion_mnist | lhs-16 | random-16 | 0.461 | 0.34 | 1 |

### (b) evenly spread vs random start of the same size, jahs, at 100 trials

| task | config | compared with | AUC | p | p_holm |
|---|---|---|---|---|---|
| jahs/cifar10 | sobol-4 | random-4 | 0.490 | 0.814 | 1 |
| jahs/cifar10 | sobol-8 | random-8 | 0.556 | 0.168 | 1 |
| jahs/cifar10 | sobol-16 | random-16 | 0.508 | 0.838 | 1 |
| jahs/cifar10 | lhs-4 | random-4 | 0.517 | 0.681 | 1 |
| jahs/cifar10 | lhs-8 | random-8 | 0.532 | 0.431 | 1 |
| jahs/cifar10 | lhs-16 | random-16 | 0.473 | 0.515 | 1 |
| jahs/colorectal_histology | sobol-4 | random-4 | 0.527 | 0.517 | 1 |
| jahs/colorectal_histology | sobol-8 | random-8 | 0.496 | 0.927 | 1 |
| jahs/colorectal_histology | sobol-16 | random-16 | 0.556 | 0.175 | 1 |
| jahs/colorectal_histology | lhs-4 | random-4 | 0.532 | 0.434 | 1 |
| jahs/colorectal_histology | lhs-8 | random-8 | 0.545 | 0.268 | 1 |
| jahs/colorectal_histology | lhs-16 | random-16 | 0.523 | 0.568 | 1 |
| jahs/fashion_mnist | sobol-4 | random-4 | 0.563 | 0.122 | 1 |
| jahs/fashion_mnist | sobol-8 | random-8 | 0.437 | 0.122 | 1 |
| jahs/fashion_mnist | sobol-16 | random-16 | 0.499 | 0.974 | 1 |
| jahs/fashion_mnist | lhs-4 | random-4 | 0.563 | 0.124 | 1 |
| jahs/fashion_mnist | lhs-8 | random-8 | 0.464 | 0.378 | 1 |
| jahs/fashion_mnist | lhs-16 | random-16 | 0.481 | 0.643 | 1 |

### (b) evenly spread vs random start of the same size, jahs, at 200 trials

| task | config | compared with | AUC | p | p_holm |
|---|---|---|---|---|---|
| jahs/cifar10 | sobol-4 | random-4 | 0.482 | 0.67 | 1 |
| jahs/cifar10 | sobol-8 | random-8 | 0.565 | 0.114 | 1 |
| jahs/cifar10 | sobol-16 | random-16 | 0.469 | 0.45 | 1 |
| jahs/cifar10 | lhs-4 | random-4 | 0.495 | 0.906 | 1 |
| jahs/cifar10 | lhs-8 | random-8 | 0.570 | 0.0861 | 1 |
| jahs/cifar10 | lhs-16 | random-16 | 0.532 | 0.434 | 1 |
| jahs/colorectal_histology | sobol-4 | random-4 | 0.491 | 0.82 | 1 |
| jahs/colorectal_histology | sobol-8 | random-8 | 0.473 | 0.504 | 1 |
| jahs/colorectal_histology | sobol-16 | random-16 | 0.538 | 0.358 | 1 |
| jahs/colorectal_histology | lhs-4 | random-4 | 0.506 | 0.877 | 1 |
| jahs/colorectal_histology | lhs-8 | random-8 | 0.528 | 0.488 | 1 |
| jahs/colorectal_histology | lhs-16 | random-16 | 0.518 | 0.669 | 1 |
| jahs/fashion_mnist | sobol-4 | random-4 | 0.530 | 0.464 | 1 |
| jahs/fashion_mnist | sobol-8 | random-8 | 0.472 | 0.496 | 1 |
| jahs/fashion_mnist | sobol-16 | random-16 | 0.562 | 0.128 | 1 |
| jahs/fashion_mnist | lhs-4 | random-4 | 0.520 | 0.617 | 1 |
| jahs/fashion_mnist | lhs-8 | random-8 | 0.497 | 0.935 | 1 |
| jahs/fashion_mnist | lhs-16 | random-16 | 0.462 | 0.358 | 1 |

## EXPLORATORY (not pre-specified)

### (a) vs default: ln(median default regret / median config regret), positive = config better

Checkpoint 20

| suite | config | effect vs default |
|---|---|---|
| jahs | lhs-16 | mean -0.185 [-0.242, -0.149], median -0.163, p=0.25, share>0=0.00, floored=0 (n=3) |
| jahs | lhs-4 | mean +0.020 [-0.063, +0.086], median +0.038, p=0.75, share>0=0.67, floored=0 (n=3) |
| jahs | lhs-8 | mean +0.019 [-0.022, +0.088], median -0.011, p=1, share>0=0.33, floored=0 (n=3) |
| jahs | random-16 | mean -0.113 [-0.185, -0.036], median -0.119, p=0.25, share>0=0.00, floored=0 (n=3) |
| jahs | random-4 | mean -0.001 [-0.074, +0.045], median +0.026, p=1, share>0=0.67, floored=0 (n=3) |
| jahs | random-8 | mean +0.049 [-0.007, +0.128], median +0.027, p=0.5, share>0=0.67, floored=0 (n=3) |
| jahs | sobol-16 | mean -0.169 [-0.244, -0.053], median -0.209, p=0.25, share>0=0.00, floored=0 (n=3) |
| jahs | sobol-4 | mean +0.019 [-0.148, +0.178], median +0.027, p=0.75, share>0=0.67, floored=0 (n=3) |
| jahs | sobol-8 | mean +0.062 [-0.014, +0.169], median +0.031, p=0.5, share>0=0.67, floored=0 (n=3) |

Note: jahs: with 3 tasks the smallest possible two-sided Wilcoxon p is 0.250, so it cannot reach 0.05.

Checkpoint 50

| suite | config | effect vs default |
|---|---|---|
| jahs | lhs-16 | mean -0.104 [-0.175, -0.063], median -0.074, p=0.25, share>0=0.00, floored=0 (n=3) |
| jahs | lhs-4 | mean -0.026 [-0.071, +0.047], median -0.054, p=0.5, share>0=0.33, floored=0 (n=3) |
| jahs | lhs-8 | mean -0.039 [-0.098, +0.024], median -0.042, p=0.5, share>0=0.33, floored=0 (n=3) |
| jahs | random-16 | mean -0.090 [-0.107, -0.063], median -0.101, p=0.25, share>0=0.00, floored=0 (n=3) |
| jahs | random-4 | mean -0.056 [-0.083, -0.033], median -0.053, p=0.25, share>0=0.00, floored=0 (n=3) |
| jahs | random-8 | mean -0.082 [-0.143, +0.002], median -0.105, p=0.5, share>0=0.33, floored=0 (n=3) |
| jahs | sobol-16 | mean -0.104 [-0.179, -0.041], median -0.094, p=0.25, share>0=0.00, floored=0 (n=3) |
| jahs | sobol-4 | mean -0.018 [-0.083, +0.069], median -0.041, p=0.75, share>0=0.33, floored=0 (n=3) |
| jahs | sobol-8 | mean -0.026 [-0.112, +0.125], median -0.091, p=1, share>0=0.33, floored=0 (n=3) |

Note: jahs: with 3 tasks the smallest possible two-sided Wilcoxon p is 0.250, so it cannot reach 0.05.

Checkpoint 100

| suite | config | effect vs default |
|---|---|---|
| jahs | lhs-16 | mean -0.032 [-0.090, +0.007], median -0.012, p=0.5, share>0=0.33, floored=0 (n=3) |
| jahs | lhs-4 | mean +0.009 [-0.085, +0.081], median +0.030, p=1, share>0=0.67, floored=0 (n=3) |
| jahs | lhs-8 | mean +0.002 [-0.065, +0.078], median -0.006, p=1, share>0=0.33, floored=0 (n=3) |
| jahs | random-16 | mean -0.004 [-0.041, +0.019], median +0.010, p=1, share>0=0.67, floored=0 (n=3) |
| jahs | random-4 | mean -0.020 [-0.147, +0.054], median +0.032, p=1, share>0=0.67, floored=0 (n=3) |
| jahs | random-8 | mean +0.005 [-0.057, +0.043], median +0.029, p=1, share>0=0.67, floored=0 (n=3) |
| jahs | sobol-16 | mean -0.017 [-0.073, +0.033], median -0.011, p=0.75, share>0=0.33, floored=0 (n=3) |
| jahs | sobol-4 | mean +0.013 [-0.025, +0.066], median -0.003, p=1, share>0=0.33, floored=0 (n=3) |
| jahs | sobol-8 | mean +0.023 [-0.013, +0.088], median -0.006, p=1, share>0=0.33, floored=0 (n=3) |

Note: jahs: with 3 tasks the smallest possible two-sided Wilcoxon p is 0.250, so it cannot reach 0.05.

Checkpoint 200

| suite | config | effect vs default |
|---|---|---|
| jahs | lhs-16 | mean +0.024 [-0.049, +0.109], median +0.012, p=0.75, share>0=0.67, floored=0 (n=3) |
| jahs | lhs-4 | mean +0.046 [-0.032, +0.089], median +0.081, p=0.5, share>0=0.67, floored=0 (n=3) |
| jahs | lhs-8 | mean +0.080 [+0.048, +0.109], median +0.081, p=0.25, share>0=1.00, floored=0 (n=3) |
| jahs | random-16 | mean -0.019 [-0.033, -0.011], median -0.012, p=0.25, share>0=0.00, floored=0 (n=3) |
| jahs | random-4 | mean +0.043 [-0.047, +0.101], median +0.075, p=0.5, share>0=0.67, floored=0 (n=3) |
| jahs | random-8 | mean -0.012 [-0.130, +0.084], median +0.009, p=1, share>0=0.67, floored=0 (n=3) |
| jahs | sobol-16 | mean +0.017 [-0.098, +0.107], median +0.042, p=0.75, share>0=0.67, floored=0 (n=3) |
| jahs | sobol-4 | mean +0.039 [+0.014, +0.059], median +0.044, p=0.25, share>0=1.00, floored=0 (n=3) |
| jahs | sobol-8 | mean +0.083 [+0.046, +0.155], median +0.048, p=0.25, share>0=1.00, floored=0 (n=3) |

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

Checkpoint 100

| config | jahs |
|---|---|
| default | 5.33 |
| lhs-16 | 7.67 |
| lhs-4 | 4.33 |
| lhs-8 | 6.00 |
| random-16 | 5.33 |
| random-4 | 5.67 |
| random-8 | 5.33 |
| sobol-16 | 5.33 |
| sobol-4 | 5.33 |
| sobol-8 | 4.67 |

Checkpoint 200

| config | jahs |
|---|---|
| default | 7.33 |
| lhs-16 | 6.67 |
| lhs-4 | 5.00 |
| lhs-8 | 2.67 |
| random-16 | 8.33 |
| random-4 | 5.33 |
| random-8 | 6.00 |
| sobol-16 | 5.67 |
| sobol-4 | 5.00 |
| sobol-8 | 3.00 |

### (c) reliability: ln(p90 regret of random-k / p90 of design-k) at equal k

Per task, p90 over seeds with a bootstrap CI over seeds. Cells: mean ln ratio over tasks; tasks whose CI is entirely above 0 (design more reliable) / entirely below 0.

Checkpoint 20

| suite | design | k | mean ln ratio | CI above 0 / below 0 |
|---|---|---|---|---|
| jahs | sobol | 4 | +0.082 | 0/0 of 3 |
| jahs | sobol | 8 | +0.047 | 0/0 of 3 |
| jahs | sobol | 16 | -0.024 | 0/0 of 3 |
| jahs | lhs | 4 | +0.122 | 0/0 of 3 |
| jahs | lhs | 8 | +0.025 | 0/0 of 3 |
| jahs | lhs | 16 | -0.092 | 0/0 of 3 |

Checkpoint 50

| suite | design | k | mean ln ratio | CI above 0 / below 0 |
|---|---|---|---|---|
| jahs | sobol | 4 | +0.067 | 0/0 of 3 |
| jahs | sobol | 8 | +0.014 | 0/0 of 3 |
| jahs | sobol | 16 | -0.026 | 0/0 of 3 |
| jahs | lhs | 4 | +0.044 | 0/0 of 3 |
| jahs | lhs | 8 | +0.115 | 1/0 of 3 |
| jahs | lhs | 16 | -0.110 | 0/1 of 3 |

Checkpoint 100

| suite | design | k | mean ln ratio | CI above 0 / below 0 |
|---|---|---|---|---|
| jahs | sobol | 4 | +0.003 | 0/0 of 3 |
| jahs | sobol | 8 | +0.061 | 0/0 of 3 |
| jahs | sobol | 16 | +0.058 | 0/0 of 3 |
| jahs | lhs | 4 | +0.133 | 0/0 of 3 |
| jahs | lhs | 8 | +0.226 | 0/0 of 3 |
| jahs | lhs | 16 | -0.117 | 0/0 of 3 |

Checkpoint 200

| suite | design | k | mean ln ratio | CI above 0 / below 0 |
|---|---|---|---|---|
| jahs | sobol | 4 | -0.033 | 0/0 of 3 |
| jahs | sobol | 8 | -0.019 | 0/1 of 3 |
| jahs | sobol | 16 | +0.089 | 0/0 of 3 |
| jahs | lhs | 4 | -0.014 | 0/0 of 3 |
| jahs | lhs | 8 | +0.001 | 0/0 of 3 |
| jahs | lhs | 16 | +0.028 | 0/0 of 3 |

