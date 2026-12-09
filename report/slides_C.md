# Slides of part C (slides 8–12 of the joint deck, about 4 minutes)

Content of each slide and the speech for it, presented by C. Slides are separated by `---`, as in
`report/slides_A.md` and `report/slides_B.md`. Part B ends with slide 7 (F10); the defence answers for
part C are in `report/qa_C.md`. All numbers come from `docs/results.md` (tag `config-v1`, λ = 0.0018).
The mechanism (κ, F3) and λ with the Frey multiplier are presented on slides 4 and 6, so part C does not
repeat them.

---

## Slide 8. Protocol: frozen before the first full run

- Model frozen under the tag **config-v1**: n₀ = 240 straddles, J_fix = 1.0, J_ref = 0, a₂ = 30
  (amendment 1)
- J from 0 to 2 in steps of 0.1; 1,500 steps per run, the first 500 discarded as burn-in
- The seed depends only on configuration, book size, J and replication: every run can be repeated on
  any machine
- One replication is one observation (one J_c, one σ, one loop area): tests compare replications, not
  time steps
- Jonckheere–Terpstra for MH and A1, Mann–Whitney for A2, Holm correction over all three; 10,000
  permutations and bootstrap resamples

| **3,780** | **11,340** | **184** | **1** |
|---|---|---|---|
| main runs: 3 configurations × 21 values of J × 60 replications | J-sweep runs with the sensitivity analysis (5 book sizes) | hysteresis loops; 4 failed and were replaced | failed run in the main experiment (empty book); no replication replaced |

> **Speech (≈ 35 s).** Now the tests of our three hypotheses. Everything that could influence the result
> was frozen before the first full run, under the tag config-v1: the book size, J_fix, J_ref, and
> amendment 1 with a2 = 30. Every run has 1,500 steps, the first 500 discarded, and a seed fixed by four
> numbers, so any run can be repeated on any machine. One replication gives one observation: one J_c, one
> sigma or one loop area. In total 11,340 runs and 184 hysteresis loops; only one run of the main
> experiment failed.

---

## Slide 9. MH: dealer gamma does not shift the critical coupling

![F4](figures/F4_chi.png) ![F6](figures/F6_jc.png)

| **p = 0.639** | **0.080** | **−0.106** | **0.124** |
|---|---|---|---|
| Jonckheere–Terpstra, J = 5268; Holm-adjusted p = 1 | med J_c(none) − med J_c(short), 95% CI [−0.013; 0.180] | med J_c(long) − med J_c(none), 95% CI [−0.178; 0.049]: opposite sign | smallest shift the test detects with 80% power |

> **Speech (≈ 60 s).** The main hypothesis: short gamma lowers the critical coupling, long gamma raises it.
> J_c is where the susceptibility chi, the variance of the herding order parameter, peaks. On the left, the
> mean chi curves of the three configurations lie on top of each other, inside the band of the runs without
> dealers. On the right, J_c of every replication: the boxes overlap. The Jonckheere–Terpstra test for the
> predicted order gives p = 0.639, and 1 after Holm. Short gamma does lower the median by 0.08, but the
> interval includes zero, and long gamma lowers it too instead of raising it. With 60 replications the test
> detects shifts from 0.124, so a small effect is not excluded, but there is none of a detectable size.

---

## Slide 10. A1 and A2: volatility and hysteresis, no significant effect

**A1 · σ at J_fix: short > none > long**

![F7](figures/F7_sigma.png)

- Jonckheere–Terpstra: J = 5767, p = 0.166, Holm p = 0.498
- med σ(short) / med σ(none) = 1.19 [0.94; 1.44]
- 10-step returns (secondary): 1.36 [0.86; 2.11], p = 0.093

**A2 · loop area: short > none**

![F8](figures/F8_hysteresis.png)

- Mann–Whitney: U = 1777, p = 0.549, Holm p = 1
- P(A_short > A_none) = 0.49 [0.39; 0.60]
- median loop area 0.225 in both configurations

A1: short gamma raises the median σ by 19%, but within the noise, and long gamma does not lower it.
A2: no sign that short gamma makes the transition more abrupt.

> **Speech (≈ 45 s).** The auxiliary hypotheses. A1: at J_fix, volatility should be highest under short
> gamma and lowest under long. Short gamma raises median volatility by 19 percent, but the interval
> includes one, and long gamma does not lower it: p = 0.166, and 0.498 after Holm. Over 10-step returns,
> which smooth out the jumps between the best quotes, the ratio is 1.36 with p = 0.093, still not
> significant. A2: short gamma should make the transition more abrupt and the hysteresis loop larger. The
> loops are the same: the median area is 0.225 in both, p = 0.549.

---

## Slide 11. Sensitivity (exploratory): larger books do not change the picture

![F9](figures/F9_sensitivity.png)

ΔJ_c = med J_c(short) − med J_c(none), 30 replications per size:

| Book | M | ΔJ_c | 95% CI | p (JT) |
|---|---|---|---|---|
| 0.25·n₀ | 1.04 | −0.03 | [−0.14; 0.08] | 0.069 |
| 0.5·n₀ | 1.08 | +0.01 | [−0.12; 0.20] | 0.42 |
| n₀ | 1.17 | −0.09 | [−0.18; 0.10] | 0.92 |
| 2·n₀ | 1.38 | −0.02 | [−0.21; 0.16] | 0.47 |
| 4·n₀ | 1.94 | −0.10 | [−0.23; 0.02] | 0.072 |

No size gives a significant shift, and the shift does not grow with M. At 4·n₀, 6 of 30 short replications
peak at the edge of the grid.

> **Speech (≈ 45 s).** Is the effect hidden at our book size? The sensitivity analysis repeats the main
> comparison for five book sizes, from a quarter of n0 to four times n0, with 30 replications each.
> Negative values are in the predicted direction. No size gives a significant shift, and the shift does
> not grow with the Frey multiplier. Only at four times n0, where M is almost 2, the shift of −0.10 comes
> close, with p = 0.072, uncorrected; and there six of the thirty short replications peak at the edge of
> the grid. So a larger book does not change the conclusion.

---

## Slide 12. Conclusions: none of the three hypotheses is supported

| The tests | The mechanism | Why it is not detected |
|---|---|---|
| Holm-adjusted p: MH 1, A1 0.498, A2 1 | Short gamma strengthens the price channel: 1.10 [1.01; 1.26], Frey 1.17 | Dealers trade about 11% of the aggressive volume |
| Shift of J_c 0.080, below the detectable 0.124 | Median σ up by a factor of 1.19 (not significant) | M = 1.17 instead of the designed 1.25 |
| Same result without the 4 of 180 peaks at the grid edge | Long gamma does not mirror short gamma | J_c varies across replications with SD 0.21–0.28 |

**Not detected is not the same as no effect.** A shift of 0.080 would need about 145 replications per
configuration. Limitations: one model and one calibration, and the price channel exists only with a₂ = 30.

> **Speech (≈ 50 s).** To sum up. None of the three pre-registered hypotheses is supported, with or without
> the Holm correction. The mechanism is there: short gamma strengthens the price channel by 10 percent,
> close to Frey's 17, and raises volatility by 19 percent, but long gamma does not mirror it. The effect on
> J_c is too small to detect: the dealers trade about 11 percent of the volume, the multiplier is 1.17
> instead of the designed 1.25, and J_c varies between replications with a standard deviation of about a
> quarter. So the right wording is "not detected": a shift of 0.08 would need about 145 replications per
> configuration. Thank you.
