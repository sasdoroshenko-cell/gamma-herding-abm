# Mechanism and stability check with dealers

Created by `experiments/kappa_check.py` on 09.12.2026. Code: 28203dd. Machine: arm64, 18 cores; computation 0 min. Model: a1 = 0.6, a2 = 30, v1 = 0.1; n₀ = 1152 (provisional: n₀ was not set before calibration); 30 replications per point; debug seeds.

Check of the emulation assumption of `docs/power.md`: the dealers multiply the price channel κ of the chartist field by the Frey multiplier M = 1/(1 + λΓ_book). λ is the price shift per lot from FVS(50) in the none runs (0.00118, 0.00096), Γ_book the median gamma of the dealers' book in a run. The CI is a bootstrap of the ratio of medians. Only mechanism quantities are looked at; χ, J_c and σ (the quantities of the hypotheses) are not.

## Condition of amendment 1 at n₀

- J = 0.5: κ(short) = 0.457, κ(none) = 0.322, κ(long) = 0.352: the order does not hold
- J = 1: κ(short) = 0.213, κ(none) = 0.173, κ(long) = 0.133: the order holds

## All book sizes

| J | configuration | book | book / n₀ | failed | κ | κ / κ(none) | 95% CI | Frey M | corr(flow, Δp_{t−1}) | dealer share |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | none | 0 | 0 | 0/30 | 0.322 | 1 |  | 1 | nan | 0 |
| 0.5 | long | 288 | 0.25 | 0/30 | 0.354 | 1.1 | [0.91; 1.51] | 0.928 | -0.0701 | 0.16 |
| 0.5 | long | 576 | 0.5 | 0/30 | 0.387 | 1.2 | [0.89; 1.66] | 0.861 | -0.0931 | 0.27 |
| 0.5 | long | 1152 | 1 | 1/30 | 0.352 | 1.09 | [0.85; 1.69] | 0.73 | -0.0966 | 0.431 |
| 0.5 | long | 2304 | 2 | 2/30 | 0.421 | 1.31 | [0.85; 2.04] | 0.551 | -0.115 | 0.599 |
| 0.5 | long | 4608 | 4 | 5/30 | 0.448 | 1.39 | [0.83; 1.99] | 0.365 | -0.196 | 0.758 |
| 0.5 | short | 288 | 0.25 | 0/30 | 0.385 | 1.19 | [0.80; 1.56] | 1.08 | 0.0509 | 0.165 |
| 0.5 | short | 576 | 0.5 | 0/30 | 0.44 | 1.37 | [1.05; 1.90] | 1.14 | 0.0568 | 0.284 |
| 0.5 | short | 1152 | 1 | 0/30 | 0.457 | 1.42 | [1.11; 1.97] | 1.3 | 0.0625 | 0.449 |
| 0.5 | short | 2304 | 2 | 30/30 | nan | nan | nan | nan | nan | nan |
| 0.5 | short | 4608 | 4 | 30/30 | nan | nan | nan | nan | nan | nan |
| 1 | none | 0 | 0 | 0/30 | 0.173 | 1 |  | 1 | nan | 0 |
| 1 | long | 288 | 0.25 | 0/30 | 0.136 | 0.786 | [0.51; 1.37] | 0.903 | -0.135 | 0.13 |
| 1 | long | 576 | 0.5 | 0/30 | 0.208 | 1.2 | [0.61; 2.00] | 0.83 | -0.146 | 0.22 |
| 1 | long | 1152 | 1 | 0/30 | 0.133 | 0.767 | [0.47; 1.31] | 0.702 | -0.176 | 0.362 |
| 1 | long | 2304 | 2 | 0/30 | 0.121 | 0.699 | [0.32; 1.40] | 0.525 | -0.251 | 0.558 |
| 1 | long | 4608 | 4 | 2/30 | 0.0494 | 0.286 | [0.04; 0.77] | 0.348 | -0.338 | 0.716 |
| 1 | short | 288 | 0.25 | 0/30 | 0.141 | 0.815 | [0.60; 1.48] | 1.11 | 0.102 | 0.137 |
| 1 | short | 576 | 0.5 | 0/30 | 0.24 | 1.39 | [0.72; 2.21] | 1.22 | 0.0891 | 0.251 |
| 1 | short | 1152 | 1 | 0/30 | 0.213 | 1.23 | [0.65; 2.32] | 1.43 | 0.0671 | 0.428 |
| 1 | short | 2304 | 2 | 30/30 | nan | nan | nan | nan | nan | nan |
| 1 | short | 4608 | 4 | 30/30 | nan | nan | nan | nan | nan | nan |
