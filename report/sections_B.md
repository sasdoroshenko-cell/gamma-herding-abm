# Sections by member B for the joint report

Prepared on 2 December 2026. All numbers come from reproducible computations documented in the
[calibration notes](../docs/calibration.md). The text refers to Amendment 1: a1 = 0.6, a2 = 30,
v1 = 0.1. The values of J_ref, J_fix and n₀ were confirmed in the prereg change log on 2 December 2026.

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
and 2515 log returns. The mean ACF of absolute returns over lags 1–20 is 0.285486 and the kurtosis is
15.721439. Kurtosis is computed from central moments without bias correction, identically for the data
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

Kurtosis is unstable: its median is 4.484757, the standard deviation across runs 16.044089 and the range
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

After the full runs, F10 will compare the local prediction with the ratios of median σ and their 95%
bootstrap intervals. **No numerical conclusion from F10 is available yet**; debug checks are not used in
place of the full results.

## Limitations of interpretation

The model's volatility per step is about 0.001386, against 0.011270 in the daily data. Its level was not
calibrated: a discrete price grid, small orders and 52% zero returns set a different scale. A step is
interpreted as a short intraday interval, but its length in minutes is not identified. Comparing ACFs
across different time scales is therefore a check of stylized facts.

Moreover, the lag-1 ACF of raw model returns is about 0.355, against −0.135 in the data. A good kurtosis
does not remove this mismatch. The real series is longer and contains regime changes; the model does not
reproduce the S&P 500 exactly. Conclusions about dealers are conditional on the strengthened reaction of
chartists, a2 = 30, adopted before the main runs on the basis of the power check. The stability of the
large books 2n₀ and 4n₀ has to be checked separately, keeping all failed runs.
