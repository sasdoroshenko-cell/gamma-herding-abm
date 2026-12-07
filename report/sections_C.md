# Section by member C: results and statistical analysis

Prepared on 2 December 2026. All numbers in this section are produced by `analysis/run_analysis.py` and
recorded in [docs/results.md](../docs/results.md) and the tables `results/summary/*.csv`; figures F4–F9
are drawn by `analysis/make_figures.py` (see the appendix "Figure → script"). The runs were made from the
commit tagged `config-v1`.

## Results and statistical analysis

### Data and protocol

The model is frozen under the tag `config-v1`: a1 = 0.6, a2 = 30, v1 = 0.1 (Amendment 1 to the prereg),
market-maker parameters from the calibration (`mm_softlimit = 100`, `mm_min_quote = 1`), dealer book size
n₀ = 240 straddles, J_fix = 1.0, J_ref = 0.0. The values of n₀, J_fix and J_ref were computed by the
prereg rules, not chosen.

The main experiment has three configurations (short, none, long), 21 points of the J grid from 0 to 2 in
steps of 0.1, and 60 replications; each point of each replication is a separate simulation of 1500
steps, the first 500 of which are discarded as burn-in. The seed of each simulation is a function of the
configuration, the book size, the grid point and the replication number; the configurations have
disjoint seed streams. The sensitivity analysis adds four book sizes (60, 120, 480 and 960 straddles)
with 30 replications each; the hysteresis loops for auxiliary hypothesis A2 number 60 per configuration.
In total there are 11 340 sweep runs and 184 loops.

Failed runs (one side of the order book emptied) are rare: 1 of 3780 in the main experiment (long),
2 of 630 in the sensitivity analysis (short with 960 straddles), and 4 of 184 among the loops; they were
replaced by the next seeds according to the prereg rule. No replication had to be replaced as a whole,
so all samples are complete: 60 observations per configuration for each hypothesis. A peak of χ(J) at
the edge of the grid, where J_c is not refined by the parabola and is set to the edge value, occurred in
2, 1 and 1 of 60 replications (short, none, long).

Each hypothesis is tested on one statistic per run (the J_c of a replication, the σ of a run, the loop
area), not on time steps, so the observations are independent. The ordered hypotheses MH and A1 are
tested with the Jonckheere–Terpstra test (Jonckheere, 1954): it is non-parametric and sensitive
precisely to an ordered alternative, while the distributions of J_c and especially σ are skewed (the
skewness of J_c is 0.3–0.8 and that of σ reaches 4.8), which makes ANOVA inappropriate. The p-value is
a permutation p-value (10 000 permutations); the normal approximation with a tie correction is reported
for comparison. Hypothesis A2 compares two groups and is tested with a one-sided Mann–Whitney test. The
Holm correction (Holm, 1979) is applied to the three main tests at α = 0.05. Effect sizes come with 95%
percentile bootstrap intervals (10 000 resamples, each group resampled separately).

### The mechanism in the full data

Before testing the hypotheses we checked that the dealers act on the market as intended. The hedge
follows the trend under short gamma and trades against it under long gamma: the median correlation of
the dealers' flow with the price change on the previous step is 0.097 and −0.109. Dealers account for
10.9% and 10.5% of the executed aggressive volume.

Dealers affect herding only through the price term in the chartist field. We measure its strength as
κ, the slope of the log return on the chartist magnetisation multiplied by a2/v1: the price term then
contains κ·m and acts as an addition to the global coupling. The Frey multiplier M = 1/(1 + λΓ_book)
(Frey & Stremme, 1997) is computed with λ = 0.0018, the price shift per lot given by the prereg rule (the
mean of (FVS(Q) − spread)/Q over Q = 10, 20 and 50 in the calibration runs), and the median gamma of the
dealers' book; at n₀ it is 1.17 for short and 0.87 for long. Over the whole J grid, short gamma
strengthens the channel by a factor of 1.10 [1.01; 1.26]: the prediction of 1.17 lies inside the interval,
although the point estimate is lower. Long gamma does not weaken the channel: 1.03 [0.91; 1.17] against a
prediction of 0.87, which lies outside the interval. At J = J_fix the order κ(short) > κ(none) > κ(long)
holds (0.175; 0.159; 0.138), but the intervals are wide: 1.10 [0.79; 1.39] and 0.86 [0.58; 1.28], both
covering the predictions.

Two remarks on λ and M. First, λ estimated on the full data with Q = 50 alone is lower (median 0.0011),
because the book is deeper away from the best quotes and the price shift per lot falls with Q; the prereg
rule applied to the full-data runs without dealers gives 0.0019–0.0020, close to the calibration value
(docs/results.md). With λ = 0.0011 the multipliers would be 1.10 and 0.92. Second, even with λ = 0.0018
the multiplier at n₀ is 1.17, not the 1.25 assumed in the power calculation. The prereg rule for n₀
(λ|Γ| = 0.2) uses the gamma of an at-the-money straddle, whereas the actual gamma of the ladder is lower:
straddles are issued at the current price and then drift away from the money. The median gamma of the
book at n₀ is 80.8 for 240 straddles, which gives λ|Γ| ≈ 0.15. This is a limitation of the design, not a
computational error: the book size was set by a rule fixed in advance.

### Main hypothesis (MH): the critical coupling

- **Quantity:** J_c = argmax_J χ(J), χ(J) = N_ch·Var_t(|m_t|), refined by the vertex of a parabola.
- **H₀:** the distributions of J_c in the three configurations are identical. **H₁:**
  J_c(short) ≤ J_c(none) ≤ J_c(long), with at least one inequality strict.
- **Test:** Jonckheere–Terpstra, one-sided, α = 0.05; 60 replications per configuration.
- **Result:** J = 5268, permutation p = 0.639 (normal approximation: z = −0.35, p = 0.636);
  Holm-adjusted p = 1.
- **Effect size:** med J_c(none) − med J_c(short) = 0.080 [−0.013; 0.180];
  med J_c(long) − med J_c(none) = −0.106 [−0.178; 0.049]; Kendall's τ between the configuration order
  and J_c = −0.020 [−0.130; 0.091].
- **Conclusion:** H₀ is not rejected. The data do not support the claim that the sign of the dealers'
  gamma shifts the critical coupling in the predicted order.

The χ(J) curves of the three configurations practically coincide (Fig. F4), as does the mean
magnetisation (Fig. F5): the short and long means lie within the spread of the replications without
dealers. The distributions of J_c (Fig. F6) are wide: the standard deviation is 0.21–0.28 with medians
of 0.38–0.49. Short gamma shifts the median J_c down, in the direction of the hypothesis, by 0.08, but
the interval covers zero. Contrary to the hypothesis, long gamma also shifts the median down, by 0.11,
and this interval covers zero as well. This agrees with the mechanism: long gamma does not weaken the
price channel, so it has no means of raising J_c. Re-running the test without the replications whose
peak lies at the edge of the grid (exploratory, 58/59/59 observations) gives the same conclusion:
p = 0.693.

### Auxiliary hypothesis A1: volatility

- **Quantity:** σ, the standard deviation of per-step log returns over steps 501–1500 at J = J_fix = 1.0.
- **H₀:** the distributions of σ are identical. **H₁:** σ(long) ≤ σ(none) ≤ σ(short), with at least one
  inequality strict.
- **Test:** Jonckheere–Terpstra, one-sided, α = 0.05; 60 runs per configuration.
- **Result:** J = 5767, permutation p = 0.166 (z = 0.96); Holm-adjusted p = 0.498.
- **Effect size:** med σ(short)/med σ(none) = 1.19 [0.94; 1.44]; med σ(none)/med σ(long) = 0.97 [0.85; 1.19].
- **Conclusion:** H₀ is not rejected.

Short gamma raises median volatility by 19%, of the same order as the Frey multiplier predicts, but the
interval covers one; long gamma does not lower volatility (Fig. F7, left). The pre-registered secondary
analysis of σ of non-overlapping 10-step returns (outside the Holm family) shows the same direction more
strongly: σ(short)/σ(none) = 1.36 [0.86; 2.11], σ(none)/σ(long) = 1.05 [0.64; 1.56], p = 0.093
(Fig. F7, right). One-step returns at J_fix mostly reflect price jumps between the best quotes; over a
horizon of several steps this noise averages out. Sampling returns at a coarser frequency is the simple
remedy for such microstructure noise in realised volatility when the noise is not modelled explicitly
(Aït-Sahalia, Mykland & Zhang, 2005).

### Auxiliary hypothesis A2: hysteresis

- **Quantity:** the loop area A = Σ_J |m↑(J) − m↓(J)|·ΔJ in one long run: J sweeps the grid up and
  down, 200 steps per level, the first 50 of which are discarded.
- **H₀:** the distributions of A in the short and none configurations are identical. **H₁:** A(short) is
  stochastically larger than A(none).
- **Test:** Mann–Whitney, one-sided, α = 0.05; 60 loops per configuration.
- **Result:** U = 1777, exact p = 0.549; Holm-adjusted p = 1.
- **Effect size:** P(A_short > A_none) = U/(n₁n₂) = 0.494 [0.388; 0.599];
  med A(short) − med A(none) = −0.0003 [−0.023; 0.022].
- **Conclusion:** H₀ is not rejected.

The loops of all three configurations are almost closed (Fig. F8), and the median areas coincide
(0.225; 0.225; 0.220). At this book size there is no discontinuous transition of the kind that nonlinear
hedging demand could produce (Gennotte & Leland, 1990). The non-zero area arises mainly from noise: the
absolute value in the definition of A makes it positive even without hysteresis.

### Summary and the Holm correction

| Hypothesis | Test | Statistic | p | Holm-adjusted p | Decision at α = 0.05 |
|---|---|---|---|---|---|
| MH: J_c(short) ≤ J_c(none) ≤ J_c(long) | Jonckheere–Terpstra | J = 5268 | 0.639 | 1 | H₀ not rejected |
| A1: σ(long) ≤ σ(none) ≤ σ(short) | Jonckheere–Terpstra | J = 5767 | 0.166 | 0.498 | H₀ not rejected |
| A2: A(short) > A(none) | Mann–Whitney | U = 1777 | 0.549 | 1 | H₀ not rejected |

Holm correction: the smallest p (0.166) is multiplied by 3, the next (0.549) by 2 and the last (0.639)
by 1; the adjusted values are made non-decreasing and capped at one. No hypothesis is rejected, with or
without the correction.

### Test assumptions

Independence of the observations holds by construction: each observation is a separate simulation with
its own seed, and the configurations have disjoint seed streams. The scale is ordinal. The tests compare
a shift of distributions correctly if their shapes are similar. The spread within groups is comparable:
the Fligner–Killeen test does not reject equality of spread for J_c (p = 0.378), σ (p = 0.152) or the
loop area (p = 0.430). The shapes of σ differ in skewness (1.2 for short against 4.8 and 4.2 for none
and long, where a few runs have very high volatility), so the result for A1 should be read as a test of
stochastic ordering, not of a shift in medians. We phrase the conclusions accordingly.

### Exploratory analyses: book size

The sensitivity analysis (Fig. F9) is not part of the Holm family. For each of the five book sizes we
compare the medians of J_c with 30 replications per configuration:

| Book | Frey M (short) | ΔJ_c = med short − med none | 95% CI | p (Jonckheere–Terpstra) |
|---|---|---|---|---|
| 0.25·n₀ = 60 | 1.04 | −0.025 | [−0.138; 0.082] | 0.069 |
| 0.5·n₀ = 120 | 1.08 | +0.014 | [−0.121; 0.196] | 0.422 |
| 1·n₀ = 240 | 1.17 | −0.087 | [−0.184; 0.096] | 0.916 |
| 2·n₀ = 480 | 1.38 | −0.017 | [−0.212; 0.163] | 0.465 |
| 4·n₀ = 960 | 1.94 | −0.101 | [−0.234; 0.024] | 0.072 |

The largest shift in the direction of the hypothesis occurs with the largest book: −0.10, p = 0.072,
where the Frey multiplier reaches 1.94. However, across the five sizes there is no consistent growth of
the effect with book size, and p ≈ 0.07 also appears with the smallest book, where the Frey multiplier is
1.04 and no effect is expected. With
five uncorrected tests, one or two such values are expected by chance, so we do not treat the result at
4·n₀ as evidence of an effect. The market remained stable at all sizes: at most 2 of 630 runs failed.

### Summary of results

None of the three pre-registered hypotheses is supported. The mechanism, however, is visible along the
whole chain. The hedge trades in the right direction. Short gamma strengthens the price channel by a
factor of 1.10, consistent with the Frey multiplier of 1.17, raises volatility by 19% and shifts J_c down
by 0.08, all in the
direction of the hypotheses but within the spread between replications. Long gamma does not act
symmetrically: its price channel, volatility and J_c do not differ from the market without dealers. A
10% change in the price channel is too small to detect a shift of the transition with 60 replications:
the spread of J_c across replications (SD 0.21–0.28) is several times larger, and the minimum detectable
shift in medians (0.124) exceeds the observed one (0.080). The effect is small because the dealers
strengthen the price channel by only about 10%: the Frey multiplier for a book of n₀ is 1.17 instead of
the 1.25 built into the design, and the measured amplification is lower still.

For a real market this means that, with dealers at about 11% of turnover, short-gamma hedging noticeably
amplifies short-term price moves (cf. the empirical effect of hedging demand on intraday momentum:
Baltussen et al., 2021), but in our model we find no evidence that it pushes the market into the herding
regime at a weaker interaction between traders. As the prereg requires, the negative result is reported
in as much detail as a positive one would be.

**Limitations (part C).** (1) The power of the main test at the actual M ≈ 1.17 (measured amplification 1.10) is lower than designed:
the standard error of the difference in median J_c with 60 replications is 0.050, so a test with 80%
power detects a shift in medians of 0.124 or more, whereas the observed shift for short gamma is 0.080.
(2) The conclusion is conditional on a2 = 30, the strengthened weight of the price trend without which
the channel is practically absent (Amendment 1). (3) The loop area with an absolute value is biased
upwards by noise and discriminates poorly against weak hysteresis. (4) The sensitivity analysis is
exploratory, with no correction for multiplicity.

## Appendix: figure → script

All figures are regenerated from the summary tables with a single command,
`python analysis/make_figures.py`; a repeated build produces byte-identical files. The captions are in
`report/figures/captions.md`.

| Figure | What it shows | Function in `analysis/make_figures.py` | Data |
|---|---|---|---|
| F4 | χ(J) by configuration, main experiment | `plot_curves` | `results/summary/sweep.csv` |
| F5 | mean \|m\| after burn-in as a function of J | `plot_curves` | `results/summary/sweep.csv` |
| F6 | J_c of each replication by configuration | `plot_jc` | `results/summary/sweep.csv` |
| F7 | σ at J_fix: per step (A1) and per 10 steps (secondary analysis) | `plot_samples` | `results/summary/sweep.csv` |
| F8 | hysteresis loops by configuration | `plot_hysteresis_panels` | `results/summary/hysteresis.csv` |
| F9 | ΔJ_c by book size with the Frey multiplier | `plot_sensitivity` | `results/summary/sweep.csv` |

Reproducing all numbers and figures of this section (from the repository root, environment from
`requirements.txt`):

```bash
python experiments/run_sweep.py --scale main           # main experiment, results/summary/sweep.csv
python experiments/run_hysteresis.py --scale main      # hysteresis loops, results/summary/hysteresis.csv
python experiments/run_sweep.py --scale sensitivity    # four more book sizes, same file
python analysis/run_analysis.py                        # docs/results.md and tables results/summary/*.csv
python analysis/make_figures.py                        # report/figures/F4–F9 and captions.md
```

The runs are deterministic given the seeds: recomputing on any machine gives the same values. On 18
cores the full computation takes about 45 minutes.

## References for this section

- Aït-Sahalia, Y., Mykland, P. A., & Zhang, L. (2005). How often to sample a continuous-time process in
  the presence of market microstructure noise. *Review of Financial Studies*, 18(2), 351–416.
  doi:10.1093/rfs/hhi016
- Baltussen, G., Da, Z., Lammers, S., & Martens, M. (2021). Hedging demand and market intraday momentum.
  *Journal of Financial Economics*, 142(1), 377–403. doi:10.1016/j.jfineco.2021.04.029
- Frey, R., & Stremme, A. (1997). Market volatility and feedback effects from dynamic hedging.
  *Mathematical Finance*, 7(4), 351–374. doi:10.1111/1467-9965.00036
- Gennotte, G., & Leland, H. (1990). Market liquidity, hedging, and crashes. *American Economic Review*,
  80(5), 999–1021.
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of
  Statistics*, 6(2), 65–70.
- Jonckheere, A. R. (1954). A distribution-free k-sample test against ordered alternatives.
  *Biometrika*, 41(1–2), 133–145. doi:10.1093/biomet/41.1-2.133
