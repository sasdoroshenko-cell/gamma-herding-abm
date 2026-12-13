# Sections by member B for the joint report

Updated on 13 December 2026. Calibration numbers come from the reproducible computations in the
[calibration notes](../docs/calibration.md); F10 uses the full experiment summary under `config-v1`.
The text refers to Amendment 1: a1 = 0.6, a2 = 30,
v1 = 0.1. The values of J_ref, J_fix and n₀ were confirmed in the prereg change log on 2 December 2026.
The [Hypotheses section](hypotheses.md) is ready for insertion into the common report.

## Empirical motivation

To assess the model we use two properties of returns: the dependence of their absolute values over
time and positive excess kurtosis. Both belong to the stylized facts surveyed by Cont (2001); they test
whether the model reproduces volatility clustering and the departure of the return distribution from
normality. Source:
[Cont, 2001](https://rama.cont.perso.math.cnrs.fr/pdf/empirical.pdf).

Moment matching is also used to estimate heterogeneous-agent models. Franke and Westerhoff (2012)
estimate a model with structural stochastic volatility by simulated moments. Our project uses a simpler
criterion with two moments and fixed relative weights; we do not reproduce their full estimation
procedure. Source: [Franke & Westerhoff, 2012](https://www.sciencedirect.com/science/article/pii/S0165188912000802).

The hypotheses about dealers are motivated by the feedback of dynamic hedging on the market of the
underlying asset. Its theoretical foundations are developed by Frey and Stremme (1997) and Frey (1998).
Ni et al. (2021) give empirical motivation for this non-informational channel: the hedge rebalancing of
option market makers is related to volatility and to the probability of large price moves. This
motivates the mechanism; it is not a source of numerical parameters for our artificial market.
Sources: [Frey & Stremme, 1997](https://doi.org/10.1111/1467-9965.00036),
[Frey, 1998](https://research.wu.ac.at/de/publications/perfect-option-hedging-for-a-large-trader-3/),
[Ni et al., 2021](https://academic.oup.com/rfs/article-abstract/34/4/1952/5873587).

## Data and estimation

The data are daily closing prices of the S&P 500 (^GSPC) from Yahoo Finance for 2015–2024: 2516 prices
and 2515 log returns. The mean ACF of absolute returns over lags 1–20 is 0.285486 and the excess kurtosis is
15.721439. Excess kurtosis is the fourth central moment divided by the squared variance, minus three,
without bias correction, identically for the data
and the simulations. Missing trading observations are not interpolated.

Two permitted market-maker parameters were estimated: the soft inventory limit and the minimum quote.
The 5×5 grid contains 25 combinations, each with 10 independent debug runs without dealers at the
preliminary J_ref = 0. All other parameters, including a1 = 0.6, a2 = 30 and v1 = 0.1, are fixed. Each
run has 1500 steps, the first 500 of which are discarded. The criterion is the sum of squared relative
deviations of the two mean simulated moments from the empirical ones.

The selected values are `mm_softlimit = 100, mm_min_quote = 1`. An additional constraint checks that the
peak of the mean χ without dealers stays inside the J grid and not below 0.3. With three debug seeds per
point the peak lies at J = 0.3; after the selection, a check with ten seeds put it at J = 0.5. The
constraint is therefore satisfied, although the exact position of the peak depends on the sample of
simulations. The parameters were not changed after this additional check.

## Calibration result

On 30 new seeds the mean ACF(|r|) is 0.213149 and the kurtosis is 11.495865; before calibration they were
0.212214 and 0.432154. The criterion fell from 1.011652 to 0.136444, i.e. by 86.51%. This gain comes
almost entirely from kurtosis. Volatility clustering is reproduced qualitatively, but its average
strength remains below the target. Figure F1 compares the ACFs and Figure F2 the distributions on the
original and standardized scales. The band in F1 shows the spread across runs, not a confidence interval.

The minimum quote of one lot is the lower grid boundary. The search establishes the best tested
combination only. The selected_recheck stage reuses grid seeds 0–9. The separate validation uses
replications 30–59. The empirical target also depends heavily on March 2020. Excluding returns dated
in that month after computing daily log returns reduces excess kurtosis from 15.72 to 3.82.
We retained the full period for calibration.

Simulated excess kurtosis varies substantially: its median is 4.484757, the standard deviation across runs 16.044089 and the range
0.439292–64.698504. Matching the means therefore does not mean that a typical run reproduces the tails of
real returns. The check on new seeds measures robustness to the model's randomness; it is not an
out-of-sample check on a new market period. Files F1/F2 and the table of moments are in `docs/`.

## Liquidity and the size of the option book

From 10 runs without dealers at the preliminary J_ref = 0, the estimate `λ = mean((FVS(Q) − spread)/Q)`,
Q ∈ {10, 20, 50}, equals 0.001801277 price units per lot. For an at-the-money straddle with S = K = 100
and T = 32.5 steps, the dealer's actual volatility floor applies: max(σ_model, 0.003) = 0.003. With
r = q = 0.0005 the gamma of one straddle is 0.458991 lots per price unit. Hence
`n₀ = 0.2/(λ Γ_straddle) = 241.9054`, which rounds to the nearest multiple of 12 as **240**. The resulting
λ|Γ| = 0.198425 is close to the target 0.2. Had the team changed the final J_ref, the calculation would
have been repeated at it without re-optimising the parameters.

The frozen estimate subtracts the full-run mean spread from sampled FVS values. Using spreads
at the same observation times gives λ ≈ 0.001863 and still rounds to 240 straddles. FVS measures
the cost of walking both sides of the book. In a separate diagnostic, the immediate midpoint
response per lot to a buy order was about 41%, 30% and 21% of the corresponding FVS slope for
10, 20 and 50 lots. At the F10 base short gamma of −77.23, varying λ from 0.0010 to 0.0024
moves M from 1.084 to 1.228. This range illustrates sensitivity to the impact measure.

At the preliminary J_fix = 1.1, 30 debug runs were made for each of short, none and long. No run failed.
The median κ values were 0.174268, 0.168298 and 0.118545; the correlation of the hedge flow with the
previous price move is positive for short and negative for long. Dealers account on average for 9.89%
and 9.43% of the executed volume, counted before buy and sell flows within a step net out. These checks
are not the main hypothesis tests.

An extended sweep without dealers (10 seeds per J) kept J_ref = 0 and refined the preliminary J_fix to
1.0. At this value an additional check with 30 seeds per configuration again gave 0/90 failed runs and
the correct order of κ: 0.139149 > 0.121144 > 0.100690. Dealers' mean shares of volume were 10.17%
(short) and 9.96% (long). The final J_fix = 1.0 was confirmed by the team (prereg change log,
2 December 2026).

## Local Frey approximation

Let ε be the external signed order flow, λ the local price impact of one lot, and Γ the signed gamma of
the whole book. In the local approximation the additional delta-hedging flow equals `−Γ ΔS`, and the
price move is `ΔS = λ(ε − Γ ΔS)`. Hence

`ΔS = [1/(1 + λΓ)] λ ε`, i.e. `M = 1/(1 + λΓ)`.

With short gamma (Γ < 0) the feedback amplifies the move; with long gamma (Γ > 0) it dampens it, as long
as the denominator stays positive. λ and Γ have reciprocal units, so M is dimensionless. This is a
discrete local approximation, not a solution of the nonlinear equation for a large hedger in Frey (1998).

The module `frey/feedback.py` computes λ, Γ and M from the journal of every step. The predictive
comparison uses λ from the independent 'none' configuration. The mean of M is a heuristic for the ratio
of volatilities; the root mean square of M additionally requires the external shock and the multiplier
to be independent. If the denominator is not positive, the whole prediction is declared invalid.
Synthetic checks confirm the correct signs, the analytical multipliers and that no unstable steps are
silently dropped.

### F10: comparison with the full experiment

Figure F10 uses `results/summary/sweep.csv` (11 340 runs, model `783cf8ded8`) and the frozen
`experiments/config.py::LAMBDA = 0.0018012766666666812`, displayed as **0.0018**. We do not refit λ
to the observed volatility. At each of the five book sizes we take the first **30 valid runs per
configuration at J_fix=1.0**, including the first 30 at n₀, as required for sensitivity analysis by
Amendment 1. This gives 450 selected runs for short, none and long. None of the three failed runs
in the full sweep occurred at J_fix; all three remain in the failure audit.

The observed quantity is a **ratio of medians**, `R = median(σ_side)/median(σ_none)`, using the one-step
σ column. Its pointwise 95% percentile bootstrap interval uses 10 000 resamples of the runs in each
configuration independently. Equal replication numbers across configurations do not create pairs:
their seed streams are disjoint. We do not resample time steps or treat the 999 returns within a run
as independent observations.

For the prediction we use `M = 1/(1 + λ·median(dealer_gamma))`. The gamma column is the signed total
gamma of all 12 dealers, already averaged within a run. We take its median over the **same selected
J_fix runs** used for the corresponding σ numerator. This is a summary-level plug-in approximation,
not an average of the per-step multipliers, which cannot be recovered from this column. The bootstrap
intervals describe uncertainty in R conditional on the fitted model; they do not propagate uncertainty
in λ or the plug-in gamma and are not simultaneous intervals over the five sizes.

![F10: Frey multiplier and observed volatility ratios](figures/F10_frey.png)

| Book / n₀ | Straddles | Frey M, short | Observed short / none [95% CI] | Frey M, long | Observed long / none [95% CI] |
|---|---:|---:|---|---:|---|
| 0.25 | 60 | 1.043 | 1.332 [0.841; 1.622] | 0.961 | 1.122 [0.714; 1.564] |
| 0.5 | 120 | 1.089 | 0.991 [0.835; 1.258] | 0.923 | 0.893 [0.747; 1.220] |
| 1 | 240 | 1.162 | 1.180 [0.924; 1.703] | 0.860 | 1.045 [0.850; 1.222] |
| 2 | 480 | 1.446 | 0.752 [0.638; 0.988] | 0.761 | 0.901 [0.691; 1.163] |
| 4 | 960 | 2.015 | 1.562 [1.163; 2.141] | 0.599 | 1.040 [0.811; 1.296] |

**Sensitivity to the control sample.** F10 uses 30 separate control runs at each size.
With empty books the control mechanism is identical across sizes. As a post hoc check we keep
each group of 30 dealer runs and pool the 150 controls. We independently resample runs within
each dealer group and the common pool, using the same resampled denominator across comparisons.
The table reports median ratios and pointwise 95% percentile intervals from 10,000 draws
(seed 20261213, run `python -m frey.sensitivity`).

| Straddles | Short / pooled none | Long / pooled none |
|---|---|---|
| 60 | 1.149 [0.965, 1.350] | 0.968 [0.841, 1.295] |
| 120 | 0.991 [0.891, 1.207] | 0.893 [0.792, 1.149] |
| 240 | 1.048 [0.845, 1.522] | 0.928 [0.769, 1.105] |
| 480 | 0.830 [0.757, 1.034] | 0.994 [0.815, 1.217] |
| 960 | 1.668 [1.258, 2.217] | 1.111 [0.885, 1.347] |

**Conclusion.** At 240 straddles the original short ratio of 1.180 is close to M = 1.162.
Pooling moves it to 1.048. Both intervals include one. At 480 straddles the model predicts
1.446, while the original estimate is 0.752 [0.638, 0.988]. With pooled controls the estimate
is 0.830 [0.757, 1.034]. The evidence for a reduction therefore depends on the control sample.
At 960 straddles both short intervals lie above one. Every long interval includes one under
both specifications. The short response is non-monotone across sizes.

The local formula assumes that all hedge adjustments occur within the same price move.
Dealers in the simulation respond to past moves. Feedback can accumulate over successive steps,
so M may better describe a cumulative response over several steps. A one-step volatility ratio
alone cannot establish that longer-horizon prediction.

F10 is exploratory (prereg section 6), outside the MH/A1/A2 Holm family. The intervals above are
descriptive pointwise comparisons, not new corrected hypothesis tests or a formal goodness-of-fit test
for the Frey model. A fixed price-impact coefficient, within-run averaging of gamma, and endogenous
changes in the order book are possible limitations of the approximation; this comparison does not
identify which of them causes the discrepancies. No denominator based on a selected run's mean gamma
is nonpositive, but summary data alone cannot rule out brief per-step instabilities.

Two differences from other report figures are intentional. F9 uses gamma pooled over the full J grid,
so its short-gamma multipliers (about 1.17 at n₀ and 1.94 at 4n₀) differ from F10's matched-J_fix values
(1.16 and 2.02). The main A1 test uses 60 runs per group at n₀ and gives a ratio of 1.192
[0.935; 1.436], whereas F10 uses 30 at every size and gives 1.180 [0.924; 1.703]. These are different
samples, not changes to λ or the registered hypothesis.

Reproduce with `python -m frey.summary`. The figure is `report/figures/F10_frey.png`; the numerical
table is `results/summary/frey.csv`, the selected rows are `frey_runs.csv`, and all failed full-sweep
rows are `frey_failed_runs.csv`. `frey_manifest.json` records the input SHA-256, exact λ, sample rule,
bootstrap seed, resample count and software versions. The existing journal-based `frey/compare.py`
remains a separate per-step diagnostic and is not the generator of this F10.

## Limitations of interpretation

The model's volatility per step is about 0.001386, against 0.011270 in the daily data. Its level was not
calibrated: a discrete price grid, small orders and 52% zero returns set a different scale. A step is
interpreted as a short intraday interval, but its length in minutes is not identified. Comparing ACFs
across different time scales is therefore a check of stylized facts.

Moreover, the lag-1 ACF of raw model returns is about 0.355, against −0.135 in the data. A good kurtosis
does not remove this mismatch. The real series is longer and contains regime changes; the model does not
reproduce the S&P 500 exactly. Conclusions about dealers are conditional on the strengthened reaction of
chartists, a2 = 30, adopted before the main runs on the basis of the power check. In the full sweep,
one long run at n₀ and two short runs at 4n₀ failed, all away from J_fix. They remain reported in
[the full-run results](../docs/results.md). Successful J_fix runs do not establish stability over the
whole grid, and the negative main tests do not establish an absence of small effects.
