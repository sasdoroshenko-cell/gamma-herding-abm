# Defence: answers to the expected questions on part B

[Slides 5–7 and speaking notes](slides_B.md) · [Calibration and F10](sections_B.md)

## Three points to remember

- **Slide 5.** The loss fell by 86.5% because the tails improved. Clustering barely changed.
- **Slide 6.** The target gives 241.9 straddles. Twelve dealers hold 20 each.
- **Slide 7.** At 480, changing the controls changes the conclusion. At 960, both intervals exceed one.

## 1. Why use daily S&P 500 data for a market with no daily clock?

The index provides two dimensionless reference moments. We compare the persistence of absolute
returns and the weight of the tails. A step has no fixed daily equivalent. Volatility is about
0.0014 per step versus 0.0113 per day, and lag-one return correlations even differ in sign.

## 2. How did you choose the parameters?

We fixed trader behaviour and tested 25 combinations of inventory limit and minimum quote.
For each pair we averaged ten runs without active dealers at J = 0. We summed the squared
relative errors of the two moments. The chosen pair was 100 and one lot. One is the lower
boundary, so we claim only the best feasible result on this grid.

## 3. Did you test on independent data?

The grid and selected_recheck shared seeds 0–9. Validation used fresh replications 30–59
for both settings. This assesses simulation noise. Both settings still use the same historical
period as their target. A market holdout would require another period.

## 4. Does an 86.5% fall in loss mean the market is realistic?

The loss fell from 1.012 to 0.136. Excess kurtosis rose from 0.43 to 11.50, while the
absolute-return ACF barely changed, from 0.212 to 0.213 against a target of 0.285.
The median calibrated run has excess kurtosis of only 4.48. A few runs drive up the mean.

## 5. How sensitive are the targets to the pandemic?

We first computed consecutive daily log returns, then omitted returns dated March 2020.
Excess kurtosis fell from 15.72 to 3.82. Computing returns first avoids creating an artificial
return across a month-long gap. The calibration retains all 2,515 returns.

## 6. What exactly does lambda measure?

We subtract the spread from the fixed-volume spread, divide by order size and average over
10, 20 and 50 lots. This measures execution costs from consuming depth. A buy can execute
at several prices while the best bid stays fixed, so the midpoint can move much less.

## 7. Why keep the original lambda if spread sampling differs?

The frozen estimate uses the mean spread over the retained run. Matching spread observations
to FVS times changes lambda from 0.001801 to about 0.001863. Both give 240 straddles after
rounding. We report the sensitivity and retain the original experiment.

## 8. Where does the multiplier come from?

A price change ΔS changes option delta by approximately Γ ΔS. Hedgers trade −Γ ΔS.
Substituting this into linear impact gives (1 + λΓ) ΔS = λε. Dividing by the external
move λε gives M. The interpretation requires a positive denominator. Near zero, small
estimation errors make the linear approximation unreliable.

## 9. Why is the design multiplier 1.25 but F10 gives 1.162?

The design assumes short gamma with λ|Γ| = 0.2, giving 1/0.8. The ATM estimate uses
S = K = 100, 32.5 steps to expiry and a volatility floor of 0.003. This gives gamma
0.459 per straddle and 241.9 contracts before rounding to 240. At J = 1 the median
run-average signed gamma is −77.23, giving 1.162. F9 pools across J and can differ.

## 10. Why do the original and pooled comparisons differ?

F10 divides the median volatility of 30 dealer runs by the median of 30 controls at that
size. Empty books have the same mechanics across sizes, but the seeds differ. For a
sensitivity check we pool all 150 controls and keep each numerator unchanged. The pooled
ratios share a denominator, so they are statistically dependent.

## 11. Does short gamma lower volatility at twice the base size?

The original ratio is 0.752 [0.638, 0.988]. With pooled controls it is 0.830 [0.757, 1.034].
The second interval includes one. The point estimate stays below one, but the evidence
for a reduction depends on the control sample. At 960 both intervals are above one.

## 12. Does long gamma have no effect?

Every long interval contains one. The data are compatible with no change and with a range
of nonzero effects. Establishing negligible effects would require an equivalence margin
and an appropriately powered comparison.

## 13. Is F10 a formal test of Frey's model?

F10 is exploratory and separate from the three Holm-adjusted tests. Its pointwise bootstrap
intervals describe observed ratios conditional on the experiment. They omit uncertainty
in lambda and gamma. The formula assumes immediate feedback, while simulated hedging
responds with a lag. Comparing several return horizons would help isolate that timing effect.

## 14. How can someone reproduce the figures?

Follow the [archive instructions](../data/calibration/README.md) in a clean checkout for
F1 and F2. Run `python -m frey.summary` for F10 and `python -m frey.sensitivity` for
the [pooled comparison](../results/summary/frey_pooled.csv). The latter uses 10,000
bootstrap resamples with seed 20261213. No new full simulations are needed.

## 15. Why compare the interval with one rather than zero?

We divide two volatilities. A ratio of one means equal volatility. At 480 the pooled
estimate of 0.83 suggests a 17% reduction, but its interval also allows a small increase.

## 16. How would you check whether the delay explains the gap?

I would use the same runs at each horizon, aggregate log returns over several steps
and compare short and long gamma with inactive dealers again. I would resample whole
runs to preserve dependence within a run. A closer fit at longer horizons would support
the timing explanation, although other mechanisms could also contribute.
