# Defence: answers to the expected questions on part C

Answers for the questions on experiments and statistics. Each one starts with what to say first; the
rest is for follow-up questions. All numbers are from [docs/results.md](../docs/results.md) (data of the
tag `config-v1`, λ = 0.0018); the slides are part C of the joint deck (slides 8–12).

## 1. Why Jonckheere–Terpstra and not ANOVA?

**Short answer.** Our hypotheses predict an order of three groups (short ≤ none ≤ long), and the
Jonckheere–Terpstra test is built for exactly that alternative. ANOVA tests "the means are not all equal"
in any direction and assumes normal errors; our J_c and σ are skewed, and we only want to assume an
ordinal scale.

**Details.**
- *Power.* An omnibus test (ANOVA's F, or its rank version Kruskal–Wallis) spreads its power over every
  way the groups could differ, including orders we do not predict, and needs a post-hoc step to say
  anything about the order. Jonckheere–Terpstra puts all its power on the predicted order.
- *What it computes.* J is the sum, over the three pairs of groups taken in the predicted order, of how
  often an observation of the later group exceeds one of the earlier group (ties count ½). It is
  equivalent to Kendall's τ between the group number and the observations, which we report as the effect
  size. Under H₀, E[J] = (N² − Σn²)/4 = (180² − 3·60²)/4 = 5400. For MH, J = 5268, below its null mean:
  the data lean, if anything, against the predicted order (z = −0.35, τ = −0.020 [−0.130; 0.091]).
- *Assumptions.* ANOVA needs normal residuals and equal variances. The skewness of J_c is 0.83, 0.31 and
  0.64 in the three configurations, and that of σ at J_fix reaches 4.8 because of a few outliers.
  A rank test needs neither assumption; independence comes from the seeds (question 3).
- *p-value.* Permutation p-value: the configuration labels are shuffled 10 000 times and p =
  (1 + #{J* ≥ J})/(1 + 10 000). It is exact in the sense that it needs no asymptotics; its Monte Carlo
  error at p ≈ 0.64 is about 0.005. The normal approximation with the tie correction gives the same
  answer (0.636 against 0.639).
- *Where.* Our own implementation, `analysis/stats_tests.py`: `jt_statistic`, `jt_null_moments`,
  `jonckheere_terpstra`; covered by the tests in `tests/`. Reference: Jonckheere (1954).

## 2. Why is J_c the maximum of χ?

**Short answer.** χ(J) = N_ch·Var(|m|) is the susceptibility of the herding order parameter. At a phase
transition the fluctuations of the order parameter are largest; in an infinite system χ diverges at the
critical point, in a finite one it has a finite peak. The position of that peak is the standard estimate
of the critical point of a finite system, and it needs no arbitrary threshold.

**Details.**
- *Why fluctuations.* In equilibrium spin models χ is the response of the mean magnetisation to a small
  external field, and by the fluctuation–dissipation relation it equals N·Var(m). Our market is not an
  equilibrium system, so we use the fluctuation form directly as the definition. Below the transition the chartists' moods are
  nearly independent and m stays near 0; far above it they are locked together and m stays near ±1. In
  both cases m barely moves. Near the transition, large herds form and break up, so |m| swings most.
- *Why |m| and not m.* In a finite system in the ordered phase, m can flip between "almost all
  optimists" and "almost all pessimists". Var(m) would then stay high after the transition and shift the
  peak to the right. Using |m| is the usual remedy for finite systems (prereg, section 5, clarification).
- *Alternatives.* The J at which mean |m| crosses 0.5 depends on the chosen level; the steepest slope of
  mean |m| (F5) is a derivative of a noisy curve. The peak of χ is defined for every replication
  separately, which gives one J_c per replication (question 3).
- *Refinement.* The grid step is 0.1. If the maximum is inside the grid, J_c is the vertex of the parabola
  through the maximum and its two neighbours, so J_c is not tied to grid points
  (`analysis/susceptibility.py`, `critical_coupling`, `parabolic_vertex`).
- *Edge of the grid.* If the maximum is at J = 0 or J = 2, J_c is set to the edge and flagged (prereg,
  section 7). This happened in 4 of 180 replications of the main experiment; without them the test gives
  p = 0.693, the same conclusion.
- In our data the median J_c is 0.41 (short), 0.49 (none) and 0.38 (long); F4 shows the mean χ curves
  peaking at about J = 0.3–0.5 inside the band of the runs without dealers.

## 3. Why are the tests over replications?

**Short answer.** The hypotheses are about quantities that one replication gives once: one J_c per J
sweep, one σ per run at J_fix, one loop area per hysteresis loop. Replications are independent by
construction (separate seeds), so they are valid observations for a test. Time steps inside a run are
strongly dependent, and counting them as observations would make p-values far too small
(pseudo-replication).

**Details.**
- *Steps are not independent.* Herding states last many steps, so |m_t| at neighbouring steps is highly
  correlated. Steps 501–1500 are used only to compute one statistic of the run (Var(|m|), σ).
- *Grid points are not pooled either.* The 21 runs of one replication give one χ(J) curve and therefore
  one J_c. They are separate simulations with their own seeds, but they are the input to one observation.
- *Independence.* seed = 1 000 000·(configuration) + 10 000·(book size) + 100·(J point) + (replication);
  the configurations have disjoint seed streams, so the samples are independent, and under H₀ the
  configuration labels are exchangeable, which is what the permutation test needs.
- *Sample size fixed in advance.* 60 replications per configuration (amendment 1, chosen by the power
  check in `docs/power.md` before any full run with dealers), not chosen after seeing the results.
- *A failed run* (empty order book) leaves its point out of χ(J) of that replication; a replication with
  more than 3 failed points would be replaced. In the main experiment one run of 3780 failed and no
  replication was replaced.

## 4. How does the Holm correction work?

**Short answer.** We test three pre-registered hypotheses (MH, A1, A2) and want the probability of at
least one false rejection to stay at most 5%. Holm sorts the p-values and compares the smallest with
α/3, the next with α/2 and the last with α; it stops at the first one that is not rejected. With our
p-values the adjusted values are 1 (MH), 0.498 (A1) and 1 (A2): nothing is rejected.

**Details.**
- *Adjusted p-values.* p̃₍ᵢ₎ = max over j ≤ i of min(1, (m − j + 1)·p₍ⱼ₎). Sorted raw p-values:
  A1 0.166, A2 0.549, MH 0.639. Then A1: 3 × 0.166 = 0.498; A2: 2 × 0.549 = 1.10, capped at 1; MH: max(1,
  0.639) = 1.
- *Why Holm.* It controls the familywise error rate like Bonferroni and rejects at least as often, so it is
  never worse. Its proof uses only the Bonferroni inequality, so it holds under any dependence between the
  tests. That matters here: MH and A1 are not independent, because σ for A1 is measured in the same
  main-sweep runs at J_fix that also enter χ(J) for MH. Hochberg's procedure would need an assumption on
  the dependence; Benjamini–Hochberg controls the false discovery rate, a weaker guarantee than we
  pre-registered.
- *What is outside the family.* The secondary analysis of A1 (10-step returns, p = 0.093) and the
  exploratory analyses (sensitivity, MH without edge peaks, κ ratios) are reported without correction and
  labelled as such.
- *Did it matter?* No: no raw p-value is below 0.05, so the conclusion is the same with or without it.
- *Where.* `analysis/stats_tests.py`: `holm` (step-down adjusted p-values), applied to the three reports
  in `apply_holm`. Reference: Holm (1979).

## 5. Which code builds F4?

**Short answer.** `analysis/make_figures.py`, function `plot_curves` with `value='chi'`, called from
`make_all`. The whole set of figures and `captions.md` is rebuilt with one command:

```bash
python analysis/make_figures.py
```

**Details (the chain from a run to the picture).**
1. `experiments/measures.py`, `run_summary`: for every run, χ = N_ch·Var(|m|) over steps 501–1500.
2. `experiments/run_sweep.py`: one row per run in `results/summary/sweep.csv` (11 340 runs).
3. `analysis/susceptibility.py`, `jc_table`: J_c of every replication and the first 60 valid
   replications per configuration at n₀.
4. `analysis/susceptibility.py`, `mean_curves`: the mean of χ over those replications at every J and the
   10–90% quantile band.
5. `analysis/make_figures.py`, `plot_curves`: mean curves for short, none and long; the band only for
   none, as the reference spread (three bands would hide each other). The same function with
   `value='mean_abs_m'` draws F5.

Options: `--summary` (default `results/summary`), `--out` (default `report/figures`), `--j-fix`,
`--reps`. The figures do not depend on λ: after the λ decision F4–F8 were regenerated and are
byte-identical.

## 6. Where do the two values of λ come from?

**Short answer.** λ is the price shift per lot traded against the book. The main value, λ = 0.0018, comes
from the rule fixed in the prereg (section 3): the mean of (FVS(Q) − spread)/Q over Q = 10, 20 and 50 lots
in B's calibration runs without dealers. n₀ = 240 was computed with it, and every Frey multiplier in the
report uses it. The value 0.0011 is a check on the full data with Q = 50 alone; it is lower because the
price shift per lot falls as the order gets larger.

**Details.**
- *What FVS is.* The fixed-volume spread FVS(Q) is the difference between the average prices of buying and
  of selling Q lots by walking the order book. (FVS(Q) − spread)/Q is the extra price shift per lot beyond
  the quoted spread.
- *What λ is for.* The Frey multiplier M = 1/(1 + λΓ_book) says how much the dealers' hedging amplifies
  (short gamma, M > 1) or dampens (long, M < 1) price moves. λ fixed the book size before the runs: n₀ is
  the book with λ·n₀·Γ_straddle(ATM) ≈ 0.2, i.e. a designed M = 1.25. After the runs λ only enters the
  interpretation; no test statistic or p-value depends on it.
- *Why the two values differ.* The book is deeper away from the best quotes, so each extra lot moves the
  price less. On the full data without dealers, the mean shift per lot is 0.0027, 0.0020 and 0.0012 for
  Q = 10, 20 and 50 (whole J grid). The prereg rule applied to the full data gives 0.0019 at J_ref and
  0.0020 over the grid, close to the calibration value 0.0018; the median at Q = 50 alone is 0.0011
  (`results/summary/lambda.csv`).
- *What changes between them.* M at n₀: 1.17 (short) and 0.87 (long) with λ = 0.0018; 1.10 and 0.92
  with 0.0011.
- *If asked "with 0.0011 the short prediction (1.10) matches the measured κ ratio (1.10) exactly, so why
  not use it?"* Choosing λ after seeing which value fits better would be a post-hoc choice; the rule was
  fixed before the runs, and the team kept it (decision of 7 December). With 0.0018 the prediction 1.17
  still lies inside the interval [1.01; 1.26]. For long gamma neither value fits well: the measured ratio
  is 1.03 [0.91; 1.17], against 0.87 (outside) or 0.92 (just inside the lower end).
- *Why M at n₀ is 1.17 and not the designed 1.25.* The n₀ rule uses the gamma of an at-the-money
  straddle; the dealers hold a ladder of strikes around the price, whose gamma per straddle is lower, so
  λ|Γ_book| ≈ 0.15 instead of 0.2.
- *Where.* `experiments/config.py`, `LAMBDA` (one source for every M); the check in
  `analysis/run_analysis.py`, `q50_lambda` and `lambda_table`; calibration data in
  `docs/calibration_lambda.csv`.

## Other likely questions

**Is the negative result just a lack of power?** Partly, and we say so. With 60 replications the
standard error of the difference in median J_c is 0.050, so a one-sided test with 80% power detects a
shift of 0.124 or more; the observed shift for short gamma is 0.080 in the predicted direction, with a CI
of [−0.013; 0.180]. So a small effect of short gamma is not excluded. For long gamma the shift is in the
wrong direction (−0.106 [−0.178; 0.049]). The sensitivity analysis points the same way: only the largest
book (4·n₀, M = 1.94) gives a shift near significance, −0.10 [−0.23; 0.02], p = 0.072. The honest wording
is "not detected", not "no effect".

**Why one-sided tests?** The direction of every hypothesis was fixed in the prereg from theory (Frey &
Stremme; Gennotte & Leland). A two-sided test would spend power on the direction we did not predict.
Results in the opposite direction are not hidden: they are reported as effect sizes with intervals.

**Isn't a2 = 30 tuning the model to get a result?** Amendment 1 was decided from runs without dealers
only: with a2 = 1 the price channel through which dealers act was so weak that the power of the main test
was about 0.05 (`docs/power.md`). With a2 = 30 and 60 replications the power check gave 0.53 (only short
gamma acts) to 0.92 (both signs act). It was recorded in the prereg journal before the first full run
with dealers; the hypotheses, tests, α and the Holm correction did not change. And it did not produce a
positive result.

**Why does long gamma not mirror short gamma?** We do not have a tested explanation. What we measured is
that the dealers' flow does go against the trend under long gamma (correlation with the previous price
change −0.109) and has the same share of volume as under short (10.5% against 10.9%), but the price
channel of the chartist field is not weakened (κ ratio 1.03 [0.91; 1.17]). We report this as a finding
and a limitation, not as a confirmed mechanism.

**Why 1500 steps with 500 of burn-in?** Both were fixed in the prereg (section 4) before the runs: the
first 500 steps remove the influence of the initial state, and every statistic is computed over the same
1000 steps (501–1500) in every run.

**Can someone reproduce the numbers?** Yes: every run is fixed by four numbers and its seed, the model by
the tag `config-v1`, and the analysis uses a fixed seed for permutations and bootstrap
(`ANALYSIS_SEED`), so `python analysis/run_analysis.py` and `python analysis/make_figures.py` give the
same tables and figures. The check on a clean clone is part of the code freeze (tag v1.0).
