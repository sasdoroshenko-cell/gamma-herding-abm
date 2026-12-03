# Pre-registration of hypotheses and protocol (English translation)

> This is an English translation of [`docs/prereg.md`](prereg.md), made on 3 December 2026 from the
> version in `main` of that date. The Russian original is the binding document: it was registered under
> the tag `prereg` on 23 November 2026, and all later changes were recorded in its change log before
> the first full run. The translation adds and changes nothing. Hypothesis labels follow the report:
> Г → MH (main hypothesis), В1 → A1, В2 → A2.

**Project:** "Option hedging as a hidden coupling: how dealer gamma changes the herding phase transition"
**Authors:** Alexandra Doroshenko (A), Semen Burlakov (B), Gleb Nazarov (C)
**Registration date:** 23 November 2026
**Model at registration:** `main`, commit `399203b` (base model without the dealer)

This document was written before the first full-scale run with the dealer. At registration the dealer
had not yet been implemented. Before registration only debug sweeps of the base model without the dealer
were run (`scripts/debug_sweep_J.py`, `docs/debug_sweep_J.png`); a1 and the range of the J grid were
chosen from them. These runs are not reported as results.

The hypotheses were approved by the lecturer. Here they are stated in full together with the protocol
by which they will be tested. After registration only the changes listed in section 9 are allowed, and
each one is recorded in the change log at the end of the document.

## 1. Research question

How does the sign of the gamma of the book of option dealers, who delta-hedge their position in the
underlying asset, change the critical strength of the local coupling J_c at which a market with a limit
order book switches to herding?

## 2. Model

**Matching mechanism.** A continuous double auction with a limit order book (`ExchangeAgent`): price
priority, execution at the price of the resting order; the market price is the mid-point of the spread;
the tick size is 0.1. A market order is executed against the best opposite prices until its volume is
exhausted.

**Simulation step.** Record the state → chartists revise their sentiment → all agents act once in random
order → dividends and interest are paid → a new dividend is drawn.

**Population in the base configuration (112 agents):**

| Type | Number | Share |
|---|---|---|
| Noise traders | 30 | 26.8% |
| Fundamentalists | 20 | 17.9% |
| Chartists (on the ring) | 35 | 31.3% |
| Market makers | 15 | 13.4% |
| Option dealers | 12 | 10.7% |

**Chartists.** The field that drives sentiment switching is U = a1·x + (a2/v1)·(dp/dt)/p + J·local,
where x is the global opinion of the chartists and local is the mean sentiment of the neighbours on the
ring (2 on each side). The switching rule follows the model of Lux & Marchesi (1999); the price term
follows Samanidou, Zschischang, Stauffer & Lux (2007), eq. 17. Parameters: **a1 = 0.6**, a2 = 1, v1 = 0.1.

Why a1 = 0.6: in the Lux model a single global term produces a transition at a1 = 1. At a1 = 1 the debug
sweep showed the peak of χ at J = 0–0.2, i.e. at the edge of the grid, so a downward shift of J_c under
short gamma would be unobservable. At a1 = 0.6 global herding alone is subcritical, the transition is
driven by the local coupling, and the peak of χ lies at J ≈ 0.6–1.0.

**Market makers.** They quote both sides every step; inventory is managed by shifting both quotes in the
same direction (by no more than the spread width); each side always carries at least `min_quote` lots.

**What calibration may still change (before the tag `config-v1`, no later than 29 November 2026):** the
number of market makers (keeping their share at no less than 10%), their `softlimit` and `min_quote`, the
share of noise traders and the dispersion of their order prices, and the volume of the initial book.
Nothing else in this document is changed by calibration.

## 3. Dealer and configurations

**Dealer book.** All 12 dealers are identical, and the total book is split equally among them. Each holds
a ladder of 4 straddles (a call and a put with the same strike): every 15 steps a new straddle is issued
with maturity 60 steps and strike equal to the current price; a straddle is closed 5 steps before expiry.
The option counterparties are external (clients outside the model): option settlements change only the
dealer's cash and create no orders in the book.

**Option pricing.** Black–Scholes with a dividend yield: r is the model's risk-free rate (5·10⁻⁴ per
step) and q is the current dividend divided by the price. Volatility is the rolling standard deviation of
log returns over **w = 50 steps**, but no less than **σ_floor = 0.003 per step** (without a floor, the
gamma of an at-the-money option grows without bound when the price does not move).

**Hedging.** Every step the dealer computes the delta of its book and brings its position in the
underlying asset to delta neutrality with a market order. The size of the hedge order is not limited.

**The three configurations** differ only in the sign of the book, with the same size of n₀ straddles:

| Configuration | Book | Book gamma | Hedge after a price rise |
|---|---|---|---|
| short | dealers sold n₀ straddles | < 0 | buy (with the trend) |
| none | empty book (dealers do not trade) | 0 | — |
| long | dealers bought n₀ straddles | > 0 | sell (against the trend) |

In the none configuration the dealers are present with an empty book, so the number of agents is the
same in all configurations.

**Rule for the book size n₀.** The size is chosen in advance from the Frey feedback model, not from the
results. n₀ is the number of straddles at which the predicted λ·|Γ_book| = 0.2 (Frey multiplier
M = 1/(1 − 0.2) = 1.25 under short gamma), where:
- λ is the price shift per unit volume of a market order, estimated on the calibrated model without the
  dealer at J_ref: λ ≈ (FVS(Q) − spread)/Q, Q = 10, 20, 50, averaged over 10 seeds;
- Γ_book = n₀ · Γ_straddle, where Γ_straddle is the Black–Scholes gamma of one at-the-money straddle at
  S = 100, the mean remaining maturity of the ladder and the calibrated σ.

n₀ is computed by this rule after calibration and entered into the configuration, with a date, before the
first full run. The value is rounded to an integer multiple of 12.

**Sizes for the sensitivity analysis:** n ∈ {0.25; 0.5; 1; 2; 4}·n₀. At 4·n₀ the predicted λ|Γ| = 0.8 < 1,
so the Frey feedback is still stable.

## 4. Run protocol

- **J grid:** from 0.0 to 2.0 in steps of 0.1 (21 points).
- **Run length:** 1500 steps; the first 500 are burn-in; all statistics are computed over steps 501–1500.
- **Replications:** 30 per configuration. Each grid point in a replication is a separate simulation with
  its own seed.
- **Seeds:** seed = 1 000 000·(configuration number) + 10 000·(book size number) + 100·(J point number)
  + (replication number). The seed streams of the configurations do not overlap, so the samples are
  independent.
- **J_ref** (for calibration and the estimate of λ): the largest grid point at which the calibrated model
  without the dealer has mean |m| ≤ 0.3 (over 3 seeds of the debug check).
- **J_fix** (for hypothesis A1): the smallest grid point at which the calibrated model without the dealer
  has mean |m| ≥ 0.8 (over 3 seeds of the debug check). According to the current debug sweep this is
  J ≈ 1.1.

**Order before the full runs:** calibration → debug check of the calibrated model without the dealer
(J_ref, J_fix, grid range) → estimate of λ → n₀ → check of the hedging mechanism (section 6) → full runs.

## 5. Hypotheses

Common conditions: α = 0.05, Holm correction for three hypotheses, 30 independent replications per
configuration.

### Main hypothesis (MH)

- **Quantity.** The critical coupling J_c of one replication: J_c = argmax_J χ(J), where
  χ(J) = N_ch · Var_t(|m_t|), m_t = (n_opt − n_pess)/N_ch is the chartist magnetisation at step t, and the
  variance is taken over steps 501–1500. If the maximum lies inside the grid, J_c is refined by the vertex
  of a parabola through the three points around it.
- **Direction and rationale.** J_c(short) < J_c(none) < J_c(long). Under short gamma the hedge flow follows
  the trend: dealers buy after a price rise and sell after a fall. Through the price term in the chartist
  field this acts as an additional positive coupling, so herding appears at a smaller J. Long gamma gives
  a counter-trend flow and the opposite effect (Frey & Stremme, 1997; Gennotte & Leland, 1990; Frey
  multiplier M = 1/(1 + λΓ)).
- **H₀:** the distributions of J_c in the three configurations are identical.
- **H₁:** J_c(short) ≤ J_c(none) ≤ J_c(long), with at least one inequality strict.
- **Test:** Jonckheere–Terpstra, permutation p-value (10 000 permutations).

**Clarification relative to the approved wording:** χ is computed from |m_t|, not from m_t. In the ordered
phase of a finite system the sign of m can flip between "almost all optimists" and "almost all
pessimists"; Var(m) is then inflated after the transition, and the peak shifts. Using |m| is a standard
technique for finite systems; the hypothesis itself and its direction do not change.

### Auxiliary hypothesis 1 (A1)

- **Quantity.** σ, the standard deviation of log returns over steps 501–1500 in a run at J = J_fix.
- **Direction and rationale.** σ(long) < σ(none) < σ(short): short-gamma hedging amplifies price
  fluctuations and long-gamma hedging dampens them (Frey & Stremme, 1997; empirically, Ni, Pearson,
  Poteshman & White, 2021).
- **H₀:** the distributions of σ in the three configurations are identical.
- **H₁:** σ(long) ≤ σ(none) ≤ σ(short), with at least one inequality strict.
- **Test:** Jonckheere–Terpstra, permutation p-value (10 000 permutations).

### Auxiliary hypothesis 2 (A2)

- **Quantity.** The area of the hysteresis loop A = Σ_J |m↑(J) − m↓(J)| · ΔJ. In one long run J first
  sweeps the grid from 0 to 2 and then back from 2 to 0; each level lasts 200 steps, the first 50 are
  discarded, and m↑(J) and m↓(J) are the mean |m| over the remaining 150 steps. The first level is
  preceded by 500 steps of burn-in at J = 0. The state is not reset between levels.
- **Direction and rationale.** A(short) > A(none): gamma depends on the distance to the strike, so the
  feedback is nonlinear, and under short gamma the transition becomes discontinuous. Nonlinear hedging
  demand turns small shocks into price jumps (Gennotte & Leland, 1990); as λ|Γ| → 1 the Frey multiplier
  grows without bound.
- **H₀:** the distributions of A in the short and none configurations are identical.
- **H₁:** A(short) is stochastically larger than A(none).
- **Test:** Mann–Whitney, one-sided.

## 6. Analysis plan

**Effect sizes (each test with a 95% bootstrap CI, 10 000 resamples):**
- MH: differences of medians J_c(none) − J_c(short) and J_c(long) − J_c(none); Kendall's τ between the
  configuration order (short = 1, none = 2, long = 3) and J_c.
- A1: ratios of medians σ(short)/σ(none) and σ(none)/σ(long).
- A2: P(A_short > A_none) = U/(n₁n₂) and the difference of the medians of A.

**The Holm correction** is applied to the three p-values of the main tests at α = 0.05.

**Assumptions.** Independence of the samples is ensured by separate seed streams. The scale is ordinal.
The similarity of the distribution shapes is checked with box plots and density estimates; if the shapes
differ noticeably, the result of the Mann–Whitney test is interpreted as stochastic dominance.

**The mechanism check is a condition for starting the full runs, not a hypothesis.** At debug scale and
then on the full data: the correlation of the dealers' hedge flow with the return of the previous step
must be positive for short and negative for long. If it is not, the dealer is fixed before the full runs,
and this is recorded in the change log.

**Exploratory analyses (not part of the Holm correction):**
- Sensitivity: for each of the 5 book sizes, ΔJ_c = med J_c(short) − med J_c(none) with a bootstrap CI and
  a Jonckheere–Terpstra test. The conclusion is considered robust if the sign of the effect does not
  change; |ΔJ_c| is expected to grow with the book size.
- Frey model: predicted σ(short)/σ(none) and σ(long)/σ(none) against the observed ratios for the 5 book
  sizes.
- Hysteresis for the long configuration, descriptively.

**Reporting for each test:** H₀ and H₁, α, the statistic, the p-value, the effect size with its CI, the
number of replications, the conclusion in words, and the Holm correction. A negative result is reported in
as much detail as a positive one.

## 7. Failed runs

A run is considered failed if the simulation stopped with an error (for example, one side of the book
emptied and the price is undefined). The step at which it stopped is recorded.
- **MH:** a grid point with a failed run is excluded from χ(J) of that replication; J_c is computed from
  the remaining points. If more than 3 of the 21 points failed in a replication, the replication is
  replaced by the next one in the seed stream.
- **A1, A2:** a failed run is replaced by the next seed in the stream.
- The number of failed runs and replacements for each configuration is given in the report. Runs are
  never dropped silently.

**Peak at the edge of the grid.** If argmax χ falls at J = 0 or J = 2, J_c is set to the edge of the grid
and flagged. The share of such replications is given in the report; test MH is additionally recomputed
without them (exploratory).

## 8. References

- Frey, R., & Stremme, A. (1997). Market volatility and feedback effects from dynamic hedging. *Mathematical Finance*, 7(4), 351–374.
- Frey, R. (1998). Perfect option hedging for a large trader. *Finance and Stochastics*, 2(2), 115–141.
- Gennotte, G., & Leland, H. (1990). Market liquidity, hedging, and crashes. *American Economic Review*, 80(5), 999–1021.
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, 6(2), 65–70.
- Jonckheere, A. R. (1954). A distribution-free k-sample test against ordered alternatives. *Biometrika*, 41(1–2), 133–145.
- Lux, T., & Marchesi, M. (1999). Scaling and criticality in a stochastic multi-agent model of a financial market. *Nature*, 397(6719), 498–500.
- Ni, S. X., Pearson, N. D., Poteshman, A. M., & White, J. (2021). Does option trading have a pervasive impact on underlying stock prices? *Review of Financial Studies*, 34(4).
- Samanidou, E., Zschischang, E., Stauffer, D., & Lux, T. (2007). Agent-based models of financial markets. *Reports on Progress in Physics*, 70(3), 409–450. doi:10.1088/0034-4885/70/3/R03 (arXiv: physics/0701140)

## 9. What may be changed after registration

Only the following, and only before the first full run with the dealer:
1. The calibration parameters from section 2, before the tag `config-v1`.
2. The range of the J grid, if on the calibrated model without the dealer the peak of χ turns out to be at
   the edge of the grid or below J = 0.3 (then there is no room for a downward shift). The step remains
   0.1 or finer.
3. J_ref, J_fix and n₀, which are computed by the rules of sections 3–4, not chosen.
4. Bug fixes in the code that do not change the hypotheses, tests or protocol.

Every change is recorded in the change log below: date, what was changed, and why.

## 10. Secondary analysis of A1 (declared on 27 November 2026, before the full runs)

In addition to σ of one-step log returns (the main test of A1, section 5), the same runs at J = J_fix are
used to compute σ of non-overlapping 10-step log returns (column `sigma_10` of the run summary). The same
Jonckheere–Terpstra test and the same effect sizes are applied to it. The analysis is secondary and not
part of the Holm family; the 10-step horizon is fixed here and not tuned.

Reason: in debug runs at J ≈ J_fix, one-step returns mostly reflect price jumps between the best quotes:
the lag-1 autocorrelation is negative, and in most steps the price does not change (columns `acf1` and
`mean_abs_return` of the run summary). This noise is the same in all configurations and masks the effect
of hedging, but it averages out over a horizon of several steps. The same is done when estimating realised
volatility: returns are sampled at a frequency where microstructure noise is negligible (Aït-Sahalia,
Mykland & Zhang, 2005).

Source: Aït-Sahalia, Y., Mykland, P. A., & Zhang, L. (2005). How often to sample a continuous-time process in the presence of market microstructure noise. *Review of Financial Studies*, 18(2), 351–416.

## 11. Amendment 1 (27 November 2026): before the first full run with the dealer

**What was changed.** One model parameter, the number of replications and one rule. The model formulas,
the agents, the dealer, the rule for the book size n₀, the J grid, the run length, the book sizes in the
sensitivity analysis, the three hypotheses, the tests, α and the Holm correction do not change; a1 = 0.6
remains.

| What | Before | After |
|---|---|---|
| a2, weight of the price trend in the chartist field (section 2) | 1 | 30 |
| Replications in the main tests MH, A1, A2 (section 4) | 30 | 60 |
| Replications for each book size in the sensitivity analysis (section 6) | 30 | 30; for size n₀, the first 30 valid replications of the main experiment |
| J_ref (section 4) | the largest grid point where mean \|m\| without dealers ≤ 0.3 | the largest grid point to the left of the peak of mean χ(J) without dealers where χ is at most half its maximum; if there is none, J = 0 |

**Why.** The dealer affects herding only through the price term (a2/v1)·(dp/dt)/p in the chartist field.
In a model with a limit order book the price changes per step by fractions of a tick (σ per step ≈ 0.0008),
so at a2 = 1 the price channel adds only κ ≈ 0.004 to the global coupling at a1 = 0.6 (κ is the slope of
the log return on the chartist magnetisation multiplied by a2/v1). The power check without dealers
(`experiments/power_check.py`, `docs/power.md`) gave a power of the main test of about 0.05 at a2 = 1: at
a2 = 1 the research question cannot be tested.

**How a2 was chosen**: only from runs without dealers. The dealer effect was emulated by multiplying a2
by the Frey multiplier M = 1/(1 + λΓ) at λ|Γ| = 0.2 (1.25 for short, 1/1.2 for long); the full J grid,
60 replications per configuration, J_c and the Jonckheere–Terpstra test with the same code as in the main
analysis. Of the values tested, {1, 10, 30}, only a2 = 30 gives a power noticeably above α. Rescaling the
weight to the real daily volatility (σ of the S&P 500 ≈ 1.1% per day against ≈ 0.1% per model step) would
give a2 ≈ 10, with a power of 0.31 even in the optimistic scenario; a2 = 30 is stronger than this
rescaling. Therefore the conclusion about the main hypothesis applies to a market in which chartists react
noticeably to the price trend; this limitation is stated in the report.

**Expected power.** Before the amendment, the only runs with dealers at a2 = 30 were a check of the
mechanism and stability at debug scale (`experiments/kappa_check.py`, `docs/kappa_check.md`; κ, the
direction of the hedge, the dealers' share and failures were examined, but not χ, J_c or σ). Short gamma
strengthens the price channel roughly as Frey predicts (κ(short)/κ(none) = 1.42 [1.11; 1.97] at M = 1.30),
while long gamma does not weaken it (1.09 and 0.77 at M ≈ 0.7; both CIs cover 1). The realistic estimate is
therefore the "only short gamma acts" scenario: a power of the main test of 0.53 at α = 0.05 and 0.34 at
α/3 (60 replications). If both signs act, the power is 0.92 and 0.80. It is expected in advance that at n₀
the inequality J_c(short) < J_c(none) is more likely to show than J_c(none) < J_c(long).

**60 replications**: the assignment requirement of "at least 30" is met; with 30 replications even the
optimistic power is 0.69. Seeds follow the formula of section 4; the main replications are 0–59, and
replacements start from 60.

**a1 is unchanged**: at a1 = 0.6 and a2 = 30 the peak of χ without dealers lies inside the grid (median
J_c ≈ 0.42 before calibration), and the power is higher than at a1 = 0.5 (0.53 against 0.38 in the
realistic scenario). For short, 5 of 60 emulated replications give a peak at the edge J = 0; this is
handled by the rule of section 7.

**J_ref**: at a2 = 30 the mean |m| without dealers is already about 0.41 at J = 0, and the old rule selects
no point. The new rule selects a point clearly below the transition in χ.

**The mechanism check** (section 6) gains a condition: at n₀, over 30 or more debug runs per
configuration, the medians of κ are ordered as κ(short) > κ(none) > κ(long). Before calibration
(n₀ = 1152) the condition holds at J = 1.0 and fails at J = 0.5 because of long. The final check comes
after calibration, and its result is recorded in the change log. The condition does not stop the full
runs, but if it fails, this is stated in the report as a limitation.

**Stability with a large book.** In the same debug runs the short-gamma market breaks down at 2·n₀ and
4·n₀ (30 of 30 runs failed), although by Frey λ|Γ| = 0.4 and 0.8 < 1. The protocol covers this
(section 7): failed runs are not dropped, and if a book size has no valid replications, this is reported
as a market breakdown. The sizes of the sensitivity analysis do not change.

**Order after the amendment.** Calibration (section 2) at a2 = 30 → J_fix, J_ref, λ and n₀ by the rules of
sections 3–4 → mechanism check with the condition on κ → tag `config-v1` → full runs.

**The result at a2 = 1** (from `docs/power.md`) is reported as exploratory: with the weight from Lux &
Marchesi (1999), the dealer effect on J_c is unobservable in this model.

## Change log

| Date | What was changed | Why |
|---|---|---|
| 26.11.2026 | Clarification, not a change: numbering in the seed formula (section 4). Configurations: short = 1, none = 2, long = 3. Book sizes: 0–4 in the order {0.25; 0.5; 1; 2; 4}·n₀, the main experiment is number 2. Grid points of J and replications are numbered from 0; the main replications are 0–29, and replacements start from 30. | Section 4 gives the formula without numbering. The order of the configurations matches the order for Kendall's τ (section 6). The hypotheses, tests and protocol do not change. |
| 26.11.2026 | Clarification: the seeds of the hysteresis loops (A2) use the same formula with J point number 99. | Section 5 does not define a seed stream for hysteresis; number 99 lies outside the grid and does not overlap with the sweeps. |
| 26.11.2026 | Clarification: σ for A1 is taken from the runs of the main sweep at J = J_fix and book size n₀; a failed run is replaced by the next replication number at the same point. | By the formula of section 4, a separate run at J_fix would get the same seed, i.e. it would coincide with the sweep run. |
| 26.11.2026 | Clarification: debug and pilot runs use the seed from the formula + 10 000 000. | So that no debug run coincides with a run of the full experiment. |
| 27.11.2026 | Secondary analysis of A1 declared (section 10): σ of 10-step log returns at J_fix. | One-step returns at J_fix are driven by price jumps between the best quotes. The analysis was declared before the full runs and is not part of the Holm family; the main test of A1 does not change. |
| 27.11.2026 | Amendment 1 (section 11): a2 = 30 instead of 1, 60 replications in the main tests, a new rule for J_ref; a1, the hypotheses, tests, α and Holm do not change. | Power check without dealers (docs/power.md): at a2 = 1 the power of the main test ≈ 0.05; at a2 = 30 and 60 replications, 0.53 (only short gamma acts) to 0.92 (both signs). Done before the first full run with the dealer; before that, the only runs with dealers were the mechanism and stability check (docs/kappa_check.md). |
| 02.12.2026 | B's result for review in a PR: calibration of the shape at fixed a1 = 0.6, a2 = 30, v1 = 0.1. A 5×5 grid over mm_softlimit and mm_min_quote, 10 debug seeds per point; (100, 1) selected, with a separate check on 30 seeds. σ is excluded from the criterion. | The targets are the mean ACF of absolute returns at lags 1–20 and the kurtosis of ^GSPC 2015–2024. The parameters come from the permitted list of section 2; the method, the original protocol, the results and the limitations are in docs/calibration.md. The calibration was done after the original calendar deadline, before config-v1 was frozen in this branch; acceptance of the result rests with the team. |
| 02.12.2026 | Order of B's recheck: provisional J_ref → selection of parameters → recomputation of J_ref/J_fix → one check of the moments without new tuning. After the team's final J_ref, if it shifts, one additional recheck of the shape and of λ/n₀; the constants are not frozen before that. | The original 3 seeds per J gave J_ref = 0, χ peak = 0.3 and J_fix = 1.1 for the selected model; extending to 10 seeds per J after the selection gave J_ref = 0, χ peak = 0.5, J_fix = 1.0. The peak stays inside the grid and ≥ 0.3. All data are from debug runs; the hypotheses, α, the grid and the full-run seeds are unchanged. |
| 02.12.2026 | Provisional λ = 0.0018012766666666812, n₀ = 240 at J_ref = 0, T = 32.5, dealer σ = 0.003. Check at J_fix = 1.1 and then 1.0, 30 debug runs per configuration each, no failures. | At both values of J the hedge signs and the order of the κ medians κ(short) > κ(none) > κ(long) hold. At J = 1.0, κ = 0.139149, 0.121144, 0.100690. The results were not used to re-tune the parameters. The dealers' share is about 10%; N0/J_REF/J_FIX await confirmation by A/C. |
| 02.12.2026 | The diagnostic dealer_share was refined: the share of executed aggressive volume before buy and sell flows net out. The old ratio is kept as dealer_share_net_proxy. The journal now also records FVS/spread and the total gamma for frey/feedback.py. | Passive accounting does not change trading; prices and signed flows in control runs matched main. Synthetic checks of the Frey model do not replace the future F10 on the full data. |
| 02.12.2026 | Final values on the calibrated model (a1 = 0.6, a2 = 30, v1 = 0.1, mm_softlimit = 100, mm_min_quote = 1): J_ref = 0.0, J_fix = 1.0, λ ≈ 0.0018, n₀ = 240. J_ref and J_fix follow the rules of section 4 and Amendment 1 on the first three replications of the run_sweep debug stream without dealers (replications 0–2, seeds by the formula of section 4 + 10 000 000); in all 120 triples from 10 seeds J_ref = 0.0, and in 104 of 120 J_fix = 1.0. The transition lies inside the grid: the peak of mean χ at J ≈ 0.4, J_c across replications 0.30–0.90, no peaks at the edge. The mechanism check with the condition on κ at n₀ = 240 was done (docs/calibration_mechanism.csv): at J = 1.0, κ(short) > κ(none) > κ(long), the hedge signs are correct, and there are no failed runs. | Confirmation of the values that awaited confirmation by A and C in the previous entries of 02.12.2026. The values were computed by the rules, not chosen; there had been no full runs with the dealer before this. The next step is to enter the values into experiments/config.py and set the tag config-v1. |
