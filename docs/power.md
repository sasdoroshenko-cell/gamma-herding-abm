# Power of the main hypothesis: a check without dealers

Created by `experiments/power_check.py` on 09.12.2026. Analysis code: ee2907d; runs code: 0c38650 (30 replications) and 8b49203 (up to 60); the simulation is the same in these commits. Machine: arm64, 18 cores; computation 0 min.

## Method

Dealers affect herding only through the price. By the Frey model they multiply the price response to the flow of the other agents by M = 1/(1 + λΓ_book), so the chartists see the trend M times stronger. This is emulated without dealers: the weight a2 of the price term in the chartist field is multiplied by M: 1.25 for short (λ|Γ| = 0.2, the book-size rule of the prereg), 1 for none, 1/1.2 for long.

For every pair (a1, a2): the full J grid of the prereg (0–2, step 0.1), 60 replications per "configuration", 1500 steps, burn-in 500; J_c and the Jonckheere–Terpstra test with the same code as the main analysis (`analysis/`). Seeds come from a separate stream, the same for all pairs (a1, a2).

Power is estimated by resampling the observed J_c (1000 samples of n per configuration, asymptotic p). This estimate is optimistic: it takes the observed effect as the true one. The two values separated by "/" are the shares of rejections at α = 0.05 and at α/3 = 0.0167 (the worst case of the Holm correction for three hypotheses). Power at n = 30 comes from resamples of 30 out of all computed replications. An estimate from a single sample is noisy: with 30 replications on another set of seeds it differed several-fold, so it is computed from 60 replications.

κ is the strength of the price channel: (a2/v1) × the slope of the regression of the log return on the chartist magnetisation, the median over the none runs within ±0.2 of the median J_c. The price term of the field contains κ·m, so it acts as an addition to the global coupling a1.

No run here has a dealer, so this is not a look at the outcome of the experiment. The emulation assumes that the dealers' effect on the chartists is fully described by M; on runs with dealers this is checked by the mechanism check: κ(short) > κ(none) > κ(long).

The column "short only" is the scenario in which short gamma acts as the Frey model predicts and long gamma leaves the price channel unchanged: the long sample is taken from none. This is how the dealers behave in the debug runs with dealers (mechanism check, `experiments/kappa_check.py`); this column is the realistic estimate, the columns "n = …" the optimistic one.

## Results

| a1 | a2 | κ (none, near the transition) | σ per step (none) | med J_c short | med J_c none | med J_c long | SD J_c none | edge peaks | failed runs | p (JT) | power, n=30 | power, n=60 | power, short only, n=60 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.6 | 1 | 0.00408 | 0.000832 | 0.68 | 0.693 | 0.679 | 0.206 | 0/0/0 | 0 | 0.447 | 0.06 / 0.02 | 0.05 / 0.03 | 0.19 / 0.09 |
| 0.6 | 10 | 0.0668 | 0.000867 | 0.611 | 0.655 | 0.658 | 0.228 | 0/0/0 | 0 | 0.143 | 0.17 / 0.08 | 0.31 / 0.17 | 0.29 / 0.16 |
| 0.6 | 30 | 0.356 | 0.000941 | 0.393 | 0.415 | 0.498 | 0.221 | 5/0/0 | 0 | 0.002 | 0.69 / 0.50 | 0.92 / 0.80 | 0.53 / 0.34 |
| 0.5 | 30 | 0.365 | 0.000996 | 0.495 | 0.591 | 0.668 | 0.24 | 3/1/1 | 0 | 0.0033 | 0.59 / 0.43 | 0.84 / 0.69 | 0.38 / 0.20 |

### a1 = 0.6, a2 = 1

**MH. critical coupling J_c = argmax_J χ(J)**

- H₀: the distributions of J_c in the three configurations are identical
- H₁: J_c(short) ≤ J_c(none) ≤ J_c(long), with at least one inequality strict
- Test: Jonckheere–Terpstra, one-sided; α = 0.05
- Observations (replications): short: 60, none: 60, long: 60
- Statistic: J = 5452
- p-value: 0.4466 (permutation, 10000 permutations)
- z (normal approximation): 0.1366
- p (normal approximation): 0.4457
- med J_c(none) − med J_c(short): 0.01257, 95% CI [-0.06293; 0.0917]
- med J_c(long) − med J_c(none): -0.01351, 95% CI [-0.1049; 0.0716]
- Kendall's τ between the configuration order (short = 1, none = 2, long = 3) and J_c: 0.007884, 95% CI [-0.09837; 0.1142]
- Conclusion: H₀ is not rejected: unadjusted p = 0.4466 > α = 0.05. The data do not support the claim that J_c(short) < J_c(none) < J_c(long).

### a1 = 0.6, a2 = 10

**MH. critical coupling J_c = argmax_J χ(J)**

- H₀: the distributions of J_c in the three configurations are identical
- H₁: J_c(short) ≤ J_c(none) ≤ J_c(long), with at least one inequality strict
- Test: Jonckheere–Terpstra, one-sided; α = 0.05
- Observations (replications): short: 60, none: 60, long: 60
- Statistic: J = 5808
- p-value: 0.143 (permutation, 10000 permutations)
- z (normal approximation): 1.072
- p (normal approximation): 0.1419
- med J_c(none) − med J_c(short): 0.04408, 95% CI [-0.07555; 0.1051]
- med J_c(long) − med J_c(none): 0.003594, 95% CI [-0.07368; 0.08123]
- Kendall's τ between the configuration order (short = 1, none = 2, long = 3) and J_c: 0.06186, 95% CI [-0.05503; 0.1779]
- Conclusion: H₀ is not rejected: unadjusted p = 0.143 > α = 0.05. The data do not support the claim that J_c(short) < J_c(none) < J_c(long).

### a1 = 0.6, a2 = 30

**MH. critical coupling J_c = argmax_J χ(J)**

- H₀: the distributions of J_c in the three configurations are identical
- H₁: J_c(short) ≤ J_c(none) ≤ J_c(long), with at least one inequality strict
- Test: Jonckheere–Terpstra, one-sided; α = 0.05
- Observations (replications): short: 60, none: 60, long: 60
- Statistic: J = 6516
- p-value: 0.002 (permutation, 10000 permutations)
- z (normal approximation): 2.932
- p (normal approximation): 0.001685
- med J_c(none) − med J_c(short): 0.02134, 95% CI [-0.06717; 0.1798]
- med J_c(long) − med J_c(none): 0.0834, 95% CI [-0.07663; 0.1516]
- Kendall's τ between the configuration order (short = 1, none = 2, long = 3) and J_c: 0.1693, 95% CI [0.05764; 0.2778]
- Conclusion: H₀ is rejected: unadjusted p = 0.002 ≤ α = 0.05. The data agree with H₁: J_c(short) < J_c(none) < J_c(long). The test supports the ordered shift as a whole; which of the two inequalities are strict is shown by the confidence intervals of the differences (ratios) of medians.

### a1 = 0.5, a2 = 30

**MH. critical coupling J_c = argmax_J χ(J)**

- H₀: the distributions of J_c in the three configurations are identical
- H₁: J_c(short) ≤ J_c(none) ≤ J_c(long), with at least one inequality strict
- Test: Jonckheere–Terpstra, one-sided; α = 0.05
- Observations (replications): short: 60, none: 60, long: 60
- Statistic: J = 6412
- p-value: 0.0033 (permutation, 10000 permutations)
- z (normal approximation): 2.657
- p (normal approximation): 0.003939
- med J_c(none) − med J_c(short): 0.09589, 95% CI [-0.05555; 0.1999]
- med J_c(long) − med J_c(none): 0.07694, 95% CI [-0.0342; 0.1992]
- Kendall's τ between the configuration order (short = 1, none = 2, long = 3) and J_c: 0.1534, 95% CI [0.03382; 0.269]
- Conclusion: H₀ is rejected: unadjusted p = 0.0033 ≤ α = 0.05. The data agree with H₁: J_c(short) < J_c(none) < J_c(long). The test supports the ordered shift as a whole; which of the two inequalities are strict is shown by the confidence intervals of the differences (ratios) of medians.
