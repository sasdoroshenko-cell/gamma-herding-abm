# Hypotheses

This section follows [the English pre-registration](../docs/prereg_EN.md), section 5, with
Amendment 1 in section 11. The [Russian original](../docs/prereg.md) is binding. The labels are
**MH** (main hypothesis), **A1** and **A2** (auxiliary hypotheses). Their directions and tests were
specified before the full experiments; the results are reported separately in
[sections_C.md](sections_C.md).

The three configurations have the same population of 112 agents. The 12 option dealers hold a short
book, an empty book (none), or a long book. The base book is n₀=240 straddles in total. The frozen model
uses a1=0.6, a2=30 and v1=0.1. Amendment 1 raises the number of independent replications in **each
main test to 60 per configuration**; the earlier figure of 30 in section 5 is superseded. The family
significance level is α=0.05, with Holm's correction across exactly MH, A1 and A2.

## MH: dealer gamma shifts the critical herding coupling

**1. Directional statement.** The critical coupling is lower with short-gamma dealers and higher with
long-gamma dealers than without active dealers:

`J_c(short) < J_c(none) < J_c(long)`.

For each replication, the observable is the location of the susceptibility peak,
`J_c = argmax_J χ(J)`, where `χ(J)=N_ch·Var_t(|m_t|)` and
`m_t=(n_optimistic−n_pessimistic)/N_ch`, with N_ch=35. The time variance uses steps 501–1500.
The grid is J=0,0.1,…,2.0. An interior maximum is refined by the vertex of a parabola through the
maximum and its two neighbours. Thus a replication provides one J_c from its sweep, not 21
independent J_c observations. We use |m| to avoid inflating the susceptibility through sign flips
between ordered states. In this finite market J_c is an operational estimate of the herding transition.

**2. Rationale.** A short-gamma dealer buys after a price rise and sells after a price fall.
Its hedge therefore reinforces the price trend. Chartists respond to that trend through the field
term `(a2/v1)·Δp/p`, so the feedback can act as additional positive coupling: less local imitation J
should be needed for herding. Long-gamma hedging acts against the trend and should shift the transition
in the opposite direction. Dynamic-hedging feedback motivates this prediction, but does not by itself
prove an ordering of the finite-market susceptibility peaks. See
[Frey & Stremme (1997)](https://doi.org/10.1111/1467-9965.00036) and
[Gennotte & Leland (1990)](../docs/prereg_EN.md#8-references).

**3. Null and alternative.** H₀: the distributions of J_c in short, none and long are identical.
H₁: J_c is stochastically ordered as `short ≤ none ≤ long`, with at least one strict inequality.
Equivalently, writing F for a cumulative distribution function, the ordered alternative has
`F_short(x) ≥ F_none(x) ≥ F_long(x)` for all x, with strict inequality somewhere. This is an
alternative about distributions, not merely about three sample medians.

**4. Test.** One-sided Jonckheere–Terpstra test with group order **short, none, long** and
10 000 label permutations. The statistic counts cross-group ordered pairs, assigning one half to
ties. Its permutation p-value enters the three-test Holm family. Report the two median differences
`med J_c(none)−med J_c(short)` and `med J_c(long)−med J_c(none)`, and Kendall's τ between the
configuration order and J_c, each with a 95% bootstrap interval over independent replications.

## A1: short gamma raises volatility and long gamma lowers it

**1. Directional statement.** At the same fixed coupling J_fix=1.0 and base book n₀,

`σ(long) < σ(none) < σ(short)`.

Each observation is one run's standard deviation of one-step log returns after burn-in.
The common runner uses the 1000 recorded prices at indices 500–1499, giving 999 log returns;
σ uses the sample standard deviation. J_fix is fixed before the full runs from the none debug
sweep, as the first grid point where mean |m| reaches 0.8. It is not selected by the volatility results.

**2. Rationale.** The local feedback relation is
`ΔS=λ(ε−Γ_book·ΔS)`, giving `M=1/(1+λΓ_book)` relative to the price move without hedging.
If the denominator is positive, M>1 for short gamma and M<1 for long gamma. Under the local
approximation this predicts amplification and damping of fluctuations, respectively.
[Frey & Stremme (1997)](https://doi.org/10.1111/1467-9965.00036) provide the theoretical
motivation; [Ni et al. (2021)](https://doi.org/10.1093/rfs/hhaa082) provide empirical evidence
for a non-informational hedging channel affecting stock-return volatility. The prediction is conditional
on the local approximation; an endogenous limit order book need not preserve its simple scaling.

**3. Null and alternative.** H₀: the distributions of σ in long, none and short are identical.
H₁: σ is stochastically ordered as `long ≤ none ≤ short`, with at least one strict inequality
(`F_long(x) ≥ F_none(x) ≥ F_short(x)` for all x, strict somewhere).

**4. Test.** One-sided Jonckheere–Terpstra test with group order **long, none, short**, using
10 000 label permutations and Holm adjustment with MH and A2. There are 60 independent valid runs
per group. Report the ratios of medians `med σ(short)/med σ(none)` and
`med σ(none)/med σ(long)` with 95% bootstrap intervals, resampling each configuration independently.
Equal replication numbers do not imply paired observations because the seed streams are disjoint.

## A2: short gamma increases hysteresis

**1. Directional statement.** The area of the herding hysteresis loop is greater with short-gamma
dealers than without active dealers:

`A(short) > A(none)`.

The loop area is `A=Σ_J |m_up(J)−m_down(J)|·ΔJ`, with ΔJ=0.1. Here m_up and m_down denote
the **mean absolute magnetisation** at each level, not the signed mean. Within each long simulation,
J increases from 0 to 2 and then decreases to 0 without resetting the market. Each level lasts 200
steps; the first 50 are discarded and the remaining 150 enter its mean. A 500-step burn-in at J=0
precedes the first level. One entire loop supplies one observation.

**2. Rationale.** Gamma changes with moneyness and maturity, so short-gamma hedging creates nonlinear
positive feedback. As λ|Γ_book| approaches one, the local short-gamma multiplier becomes large.
This motivates the prediction that the market retains ordered states differently on upward and
downward sweeps, increasing the loop area. [Gennotte & Leland (1990)](../docs/prereg_EN.md#8-references)
show how hedging demand can support discontinuous price responses in a different market model.
That result motivates A2; it does not establish that our market must exhibit hysteresis. A positive
finite-sweep loop area alone is also not proof of a first-order phase transition.

**3. Null and alternative.** H₀: the distributions of loop area A in short and none are identical.
H₁: A(short) is stochastically larger than A(none), i.e. `F_short(x) ≤ F_none(x)` for all x,
with strict inequality somewhere. Long-gamma loops are descriptive and do not enter this test.

**4. Test.** One-sided Mann–Whitney U test, with **short greater than none**, using 60 independent
valid loops per group. The p-value enters the same Holm family. Report the probability-of-superiority
effect `U/(n_short·n_none)` (including one half of the tie probability) and
`med A(short)−med A(none)`, with 95% bootstrap intervals. Without a common distributional shape,
the rank comparison should not be described as a test of medians alone.

## Shared protocol and the scope of Amendment 1

- **Replication and uncertainty.** Every simulation has its registered seed. Observations for
  inference are independent runs or loops, not dependent time steps. Effect-size intervals use
  10 000 independent bootstrap resamples and the fixed analysis seed.
- **Multiplicity.** Apply Holm's step-down correction to the three primary p-values at familywise
  α=0.05. Report the statistic, unadjusted and adjusted p-values, effect sizes with intervals,
  actual sample sizes and a verbal conclusion, including negative results.
- **Failures.** A failed point is omitted from its χ curve and explicitly counted. A replication
  with more than three failed grid points is replaced by the next replication in the seed stream.
  For A1/A2, a failed run/loop is replaced by the next seed. A J_c peak on an edge is retained at
  that edge and flagged; removing edge peaks is a separate exploratory check.
- **Amendment 1.** The pre-full-run change is a2: 1→30, 30→60 replications for the main tests,
  and the new J_ref rule: the largest point left of the mean χ peak with χ no greater than half
  its maximum, falling back to J=0. J_ref=0 and J_fix=1.0 serve different purposes. a1=0.6,
  v1=0.1, the three hypotheses, their directions and tests, α and Holm remain unchanged.
- **Separate analyses.** Section 10's σ of non-overlapping 10-step returns is a pre-declared
  secondary A1 analysis, outside the Holm family. Book-size sensitivity and F10 are exploratory,
  with 30 valid runs per configuration and size, including the first 30 at n₀. They do not replace
  the 60-run primary A1 test or change its interpretation.

The amendment's realistic power scenario (only short gamma affects the price channel) gave power
about 0.53 at α=0.05 and 0.34 at α/3, before the full experiment. The conclusion therefore remains
conditional on finite sample size and the strengthened chartist price response. A failure to reject
H₀ should be reported as an effect not detected under this design, not as proof that no effect exists.
