# Pipeline pilot (task C-8, milestone M4)

Created by `experiments/pilot.py` on 26.11.2026. Code: 2f651e6. Machine: arm64, 18 cores, Python 3.13.15.

**This is not a result.** The model is not calibrated yet, the book size is provisional (n₀ = 288), there are few replications, the grid is coarse and the seeds come from the debug stream (they coincide with no run of the full experiment). The aim is to check that the pipeline runs end to end and to learn how long the full computation will take. These numbers do not go into the report.

*The pilot ran on 26 November, before calibration and amendment 1. The English test summaries and `docs/pilot.png` use the saved pilot tables in `results/pilot/`. The simulations and numerical results are those of the original run. The timing forecast below uses the original plan of 30 replications. The historical J_ref value uses the rule in force at the time (mean |m| ≤ 0.3). A new run of the pilot uses the amended rule.*

## What was run

1. J sweep: 3 configurations × 11 grid points (step 0.2) × 6 replications, 1500 steps, burn-in 500; summaries written with resume.
2. Hysteresis by the protocol of the prereg: 3 configurations × 3 replications, 21 levels up and 21 down of 200 steps each, burn-in 500.
3. Book-size probe: short and long, n ∈ {0.25; 0.5; 1; 2; 4}·n₀, J ∈ {0.5; 1.0; 1.5}, 2 replications.
4. Analysis: χ(J) and J_c (parabola through three points, edge flag), the rules for replacing failed runs, J_fix and J_ref by the rules of the prereg, three tests with effect sizes, bootstrap CIs and the Holm correction.
5. Figures: F4_chi.png, F5_m.png, F6_jc.png, F7_sigma.png, F8_hysteresis.png in `results/pilot/`, overview in `docs/pilot.png`.

## Time

| stage | runs | s per run (1 process) | total, s |
|---|---|---|---|
| J sweep | 198 | 2.59 | 32 |
| hysteresis (8900 steps) | 9 | 23.4 | 27 |
| book-size probe | 60 | 2.92 | 13 |
| analysis: J_c, tests (10 000 permutations and bootstrap resamples) | — | — | 1 |

| configuration | s per run of 1500 steps |
|---|---|
| long | 2.88 |
| none | 2.57 |
| short | 2.33 |

Parallel speed-up of the sweep: 16.2× with 18 processes (sum of run times / wall-clock time).

## Plan of the full computation

Main experiment: 3 × 21 × 30 = 1890 runs (A1 takes σ from the same runs at J_fix). Sensitivity: 4 more book sizes × 1890 (the base size coincides with the main experiment). Hysteresis: 3 × 30 long runs. A reserve of 5% for replacing failed runs.

| experiment | runs | CPU, h | on this machine, h (18 processes) |
|---|---|---|---|
| main (MH and A1) | 1890 | 1.43 | 0.09 |
| sensitivity, 4 extra sizes | 7560 | 6.21 | 0.38 |
| hysteresis (A2) | 90 | 0.61 | 0.04 |

In total about 0.5 h on this machine. Order: the main experiment and hysteresis right after `config-v1`, then the sensitivity analysis; if time is short, `--configs` splits the computation between laptops (the seeds are deterministic, the CSV files are merged).

## Failed runs

| config | size_index | runs | failed_runs | replaced_reps | used_reps | edge_peaks |
|---|---|---|---|---|---|---|
| long | 2 | 66 | 0 | 0 | 6 | 0 |
| none | 2 | 66 | 0 | 0 | 6 | 0 |
| short | 2 | 66 | 0 | 0 | 6 | 0 |

Book-size probe (does the market survive a large dealers' book):

| config | size_index | book | runs | failed | time_s | dealer_share | book_gamma |
|---|---|---|---|---|---|---|---|
| long | 0 | 72 | 6 | 0 | 3.12 | 0.0415 | 27 |
| long | 1 | 144 | 6 | 0 | 3.24 | 0.0816 | 59.3 |
| long | 2 | 288 | 6 | 0 | 2.99 | 0.145 | 119 |
| long | 3 | 576 | 6 | 0 | 3.04 | 0.226 | 223 |
| long | 4 | 1.15e+03 | 6 | 0 | 2.78 | 0.392 | 480 |
| short | 0 | 72 | 6 | 0 | 2.8 | 0.0399 | -28.7 |
| short | 1 | 144 | 6 | 0 | 2.75 | 0.0777 | -50.8 |
| short | 2 | 288 | 6 | 0 | 2.68 | 0.152 | -112 |
| short | 3 | 576 | 6 | 0 | 2.96 | 0.266 | -220 |
| short | 4 | 1.15e+03 | 6 | 0 | 2.81 | 0.441 | -323 |

## The pipeline on the pilot data

J_fix by the rule of the prereg (the smallest grid point where mean |m| without dealers ≥ 0.8): 1; J_ref (the largest point where it is ≤ 0.3): 0.2. Computed on the uncalibrated model and a coarse grid; the final values come after calibration.

**MH. critical coupling J_c = argmax_J χ(J)**

- H₀: the distributions of J_c in the three configurations are identical
- H₁: J_c(short) ≤ J_c(none) ≤ J_c(long), with at least one inequality strict
- Test: Jonckheere–Terpstra, one-sided; α = 0.05
- Observations (replications): short: 6, none: 6, long: 6
- Statistic: J = 53
- p-value: 0.554 (permutation, 10000 permutations)
- Holm-adjusted p: 1
- z (normal approximation): -0.08085
- p (normal approximation): 0.5322
- med J_c(none) − med J_c(short): -0.01063, 95% CI [-0.1964; 0.2954]
- med J_c(long) − med J_c(none): 0.01777, 95% CI [-0.1265; 0.1352]
- Kendall's τ between the configuration order (short = 1, none = 2, long = 3) and J_c: -0.01556, 95% CI [-0.446; 0.433]
- Conclusion: H₀ is not rejected: Holm-adjusted p = 1 > α = 0.05. The data do not support the claim that J_c(short) < J_c(none) < J_c(long).

**A1. σ of log returns at J = J_fix**

- H₀: the distributions of σ in the three configurations are identical
- H₁: σ(long) ≤ σ(none) ≤ σ(short), with at least one inequality strict
- Test: Jonckheere–Terpstra, one-sided; α = 0.05
- Observations (replications): short: 6, none: 6, long: 6
- Statistic: J = 56
- p-value: 0.4461 (permutation, 10000 permutations)
- Holm-adjusted p: 1
- z (normal approximation): 0.1617
- p (normal approximation): 0.4358
- med σ(short) / med σ(none): 0.9516, 95% CI [0.7453; 1.298]
- med σ(none) / med σ(long): 1.018, 95% CI [0.806; 1.341]
- Conclusion: H₀ is not rejected: Holm-adjusted p = 1 > α = 0.05. The data do not support the claim that σ(long) < σ(none) < σ(short).

**A2. area of the hysteresis loop A**

- H₀: the distributions of A in the short and none configurations are identical
- H₁: A(short) is stochastically larger than A(none)
- Test: Mann–Whitney, one-sided; α = 0.05
- Observations (replications): short: 3, none: 3
- Statistic: U = 2
- p-value: 0.9 (exact)
- Holm-adjusted p: 1
- P(A_short > A_none) = U/(n₁n₂): 0.2222, 95% CI [0; 0.6667]
- med A(short) − med A(none): -0.02712, 95% CI [-0.1173; 0.04773]
- Conclusion: H₀ is not rejected: Holm-adjusted p = 1 > α = 0.05. The data do not support the claim that A(short) is stochastically larger than A(none).

With such a small sample the conclusions of the tests mean nothing: this only checks that every step of the pipeline works and produces a report in the required form.

![Pilot](pilot.png)
