# Sections by member A for the joint report

Prepared on 6–7 December 2026: the Introduction, the Model section and the Conclusions. The model is
described as frozen under the tag `config-v1`; every value comes from the code (`AgentBasedModel/`,
`options/`, `experiments/config.py`), and the full list of parameters with their sources is in
Appendix A1. Figure F3 is drawn by `scripts/make_f3.py` from `results/summary/sweep.csv`. Numbers from the
results are those of `docs/results.md` with the team's value λ = 0.0018.

## Introduction

Option dealers who delta-hedge their book have to trade the underlying asset whenever its price moves.
When they are short gamma, for example after selling options to clients, the hedge buys after a rise and
sells after a fall; when they are long gamma, it trades against the move. Theory shows that this feedback
multiplies price moves by M = 1/(1 + λΓ), above one for short gamma and below one for long gamma (Frey
and Stremme, 1997; Frey, 1998), and that nonlinear hedging demand can turn small shocks into crashes
(Gennotte and Leland, 1990). Empirically, the hedge rebalancing of option market makers is related to the
volatility of the underlying (Ni et al., 2021), and gamma hedging to intraday momentum (Baltussen et al.,
2021).

A second line of research explains fat tails and volatility clustering by herding. In agent-based models,
imitation among traders produces bursts of volatility (Lux and Marchesi, 1999), heavy tails appear when
the connectivity between traders approaches a critical value (Cont and Bouchaud, 2000), and the market
behaves like a system of interacting particles with a transition between a disordered and a herding state
(Samanidou et al., 2007). Both effects work through the same variable, the price trend that traders react
to, yet the two literatures study them separately.

We ask whether the sign of the dealers' gamma changes the critical strength of interaction J_c at which a
market with a limit order book switches to herding. Short-gamma hedging adds a trend-following flow; if
chartists react to the price trend, this flow acts as an extra coupling between them, and herding should
start at a weaker interaction. Long gamma should have the opposite effect.

To answer the question we build an agent-based market of 112 agents trading through a limit order book:
noise traders, fundamentalists, market makers, chartists whose sentiment spreads through a local coupling
J on a ring, and 12 option dealers who delta-hedge a ladder of at-the-money straddles. Three
configurations differ only in the sign of the dealers' book: short, none and long. The market is
calibrated to the shape of daily S&P 500 returns, and the size of the book is fixed in advance by the Frey
rule. For every configuration we sweep J over 21 values in 60 independent replications and locate J_c at
the peak of the susceptibility of the chartists' magnetisation. Three hypotheses were pre-registered
before the dealer was implemented: J_c(short) < J_c(none) < J_c(long) (main hypothesis MH); volatility
ordered as σ(long) < σ(none) < σ(short) at a fixed coupling (A1); and a larger hysteresis loop under short
gamma (A2).

None of the three hypotheses is supported. The mechanism is nevertheless visible: the hedge trades in the
intended direction, short gamma strengthens the price channel of the chartists by a factor of 1.10,
consistent with the Frey multiplier of 1.17, raises volatility by 19% and lowers the median J_c by 0.08.
All of these effects point the predicted way, but they lie within the spread between replications, and
long gamma has no measurable effect. With dealers at about 11% of the traded volume, hedging strengthens
the reaction of prices to herding but is too weak to shift the herding transition detectably. The contribution of the project
is to connect the two lines of research in one model and to test the connection by a pre-registered,
reproducible protocol that explains the size of the null result quantitatively.

Section 2 reviews the literature, Section 3 states the pre-registered hypotheses, Section 4 describes the
model, its calibration and the size of the dealers' book, Section 5 reports the tests and the sensitivity
analysis, and Section 6 concludes.

## Model

### Overview

We study an artificial stock market in which agents trade one risky asset through a limit order book.
The market contains 112 agents of five types (Table 1). Noise traders, fundamentalists, chartists and
market makers form the market of the base model; option dealers are our addition. The dealers are present
in every configuration, so the population is identical whether or not they hold options.

**Table 1. Population.**

| Type | Number | Share | Role |
|---|---|---|---|
| Noise traders | 30 | 26.8% | random orders on both sides |
| Fundamentalists | 20 | 17.9% | trade towards the fundamental value |
| Chartists | 35 | 31.3% | optimists buy, pessimists sell; sentiment spreads by herding |
| Market makers | 15 | 13.4% | quote both sides every step |
| Option dealers | 12 | 10.7% | delta-hedge a book of straddles |

Every type makes up more than 10% of the population. One simulation step runs as follows: the state of
the market is recorded; chartists revise their sentiment; all agents act once in random order; dividends
and interest are paid; a new dividend is drawn. A run lasts 1500 steps, of which the first 500 are
burn-in (the run protocol is described in the results section).

### Exchange

Orders are matched in a continuous double auction with price priority, and a trade is executed at the
price of the resting order. A market order walks the book until its volume is filled. The market price is
the mid-point of the best bid and ask, rounded to the tick of 0.1. The initial book holds 1000 orders whose
prices are drawn from N(75, 25) and N(125, 25); orders priced at or below 100 become bids and the rest
asks, with sizes uniform on 1–5 lots. The asset pays a dividend that starts at 0.05 per step and follows
D_{t+1} = D_t·exp(ε), ε ~ N(0, 0.005); with the risk-free rate r = 5·10⁻⁴ per step the fundamental value
is close to D/r = 100. Trading is free of transaction costs.

**What the matching mechanism rules out.** There is no auctioneer and no market-clearing price: every
trade happens at the price of an order resting in the book, and the price moves only when orders execute
against the book or the best quotes change. Price impact is therefore not a parameter but follows from
the depth of the book, which is what the Frey multiplier needs. The mechanism also rules out trading
between the quotes without an order there, hidden orders, latency and fees; within a price level there is
no time priority (see the simplifications below).

### Traders without options

**Noise traders** choose a side with probability 1/2 and in each step send a market order (15%), a limit
order (35%), cancel one of their orders (35%) or do nothing (15%). A limit order is placed inside the
spread with probability 0.35 and otherwise at an exponentially distributed distance (mean 2.5) behind the
best price; sizes are uniform on 1–5 lots.

**Fundamentalists** compare the price p with the fundamental value p_f. If p_f is above the best ask they
buy at market or post a sell limit above p_f, and symmetrically below the best bid; inside the spread they
post a buy limit below p_f or a sell limit above p_f. Their order size grows with the gap, about one lot per 0.5% of
mispricing and at most 5 lots.

**Chartists** are either optimists, who buy, or pessimists, who sell; they trade like noise traders but on
the side given by their sentiment. Following Lux and Marchesi (1999), a chartist switches sentiment in a
step with probability

  P(optimist → pessimist) = v1·(N_ch/N)·exp(−U),  P(pessimist → optimist) = v1·(N_ch/N)·exp(U),

where N_ch = 35 is the number of chartists, N = 112 the number of agents and U the field

  U = a1·x + (a2/v1)·(Δp/p) + J·local.

Here x = (n_opt − n_pess)/N_ch is the global opinion of the chartists, Δp/p the last relative price change,
and local the mean sentiment (±1) of the four nearest chartists on a ring, two on each side. The form of
the price term follows Samanidou et al. (2007, eq. 17). The weight of the global opinion, a1 = 0.6, lies
below the mean-field threshold a1 = 1 at which the global term alone produces a transition, so herding
appears only when the local coupling J is strong enough. The price weight a2 = 30 was set by Amendment 1
to the pre-registration: in an order book the price moves by fractions of a tick, and with a2 = 1 the price
term was too weak for any dealer effect to be detectable. The revision rate is v1 = 0.1.

**Market makers** quote both sides in every step, one tick outside the best prices. Their quoted sizes are
max(min_quote, softlimit − 1 − position) on the bid and max(min_quote, softlimit − 1 + position) on the
ask, and both quotes are shifted in the same direction against the accumulated position by at most one
spread width. The quoting obligation min_quote keeps at least one lot on each side even at the inventory
limit, which makes an empty side rare but not impossible: in all failed runs the market makers were close
to their inventory limit and quoted a single lot on the side that then emptied. The two parameters
softlimit = 100 and min_quote = 1 were estimated in the calibration (section of member B).

**Simplifications of the market mechanics.** The order book of the base model differs from an exchange in
a few details, which we keep because the market was calibrated with them. Orders at the same price are
executed newest first, so there is price priority but no time priority. Filled orders stay in the agents'
lists of their orders; a cancellation that picks such an order does nothing, so the effective cancellation
rate of noise traders is about 20% per step rather than 35%. With a spread of one tick, a limit order drawn
"inside the spread" is rounded to the best price, and about 14% of the limit orders of noise traders and
chartists execute on arrival; the order-flow journal counts them as aggressive. The mid-price is rounded to
the tick, and a mid-point that falls between two ticks is rounded up or down without a systematic drift;
in test runs this rounding accounts for roughly a quarter of the variance of one-step price changes, which
enters both the chartists' price term and the one-step volatility of A1. Finally, agents face no budget or
short-sale constraints: no decision depends on cash, and dividends and interest are paid with the correct
sign on negative positions. All of these features are identical in the three configurations, so they do
not bias the comparison between short, none and long.

### Option dealers

**Book.** The 12 dealers are identical and share a book of n₀ = 240 at-the-money straddles, a call and a
put with the same strike. A straddle near the money has the largest gamma and a small delta, so it gives
the dealer a gamma exposure with little directional position. The delta is not exactly zero: with
per-step rates the drift term (r − q)·T is comparable to σ√T, and a straddle struck at the current price
starts with a delta between about −0.18 and +0.19, depending on the dividend yield of the run. Each dealer holds a ladder: every 15 steps
it opens a straddle with maturity 60 steps and strike equal to the current price, and it closes a straddle
5 steps before expiry, so the book contains 3–4 straddles of different ages (20 straddles per dealer, 5
in each issue). At the start the full ladder is already in place, struck at the initial price. The
counterparties of the options are clients outside the model: premiums and close-out values change only
the dealer's cash and never reach the order book. Closing a straddle does, however, release its hedge:
the book delta jumps, and the dealer unwinds the stock position accumulated over the straddle's life with
one market order in that step. These close-out steps carry about a third of the dealers' volume (36% for
short and 27% for long gamma in a test run at J = 1), and for short gamma the unwind trades against the
trend that the hedge followed before. The size n₀ was fixed in advance by the Frey rule
λ·|Γ_book| = 0.2 (section of member B).

**Pricing.** Options are valued by Black–Scholes with a dividend yield q = D_t/p_t and r = 5·10⁻⁴ per
step. For a straddle with strike K and remaining maturity T,

  Δ_straddle = e^(−qT)·(2N(d₁) − 1),  Γ_straddle = 2e^(−qT)·φ(d₁)/(pσ√T),
  d₁ = [ln(p/K) + (r − q + σ²/2)T]/(σ√T).

The volatility σ is the standard deviation of the last 50 log returns, with a floor of 0.003 per step:
without a floor the gamma of an at-the-money option grows without bound while the price stands still. In
the calibrated market the volatility of a run is below the floor in 97% of the runs of the main
experiment, so the dealers price with σ = 0.003 in most steps, and the gamma of their book is driven by the
moneyness and maturity of the straddles rather than by volatility.

**Hedging.** In every step a dealer computes the delta Δ_book and gamma Γ_book of its book and sends a
market order of round(−Δ_book − position) lots, which brings its stock position to minus the book delta.
The size of the hedge order is not limited. The three configurations differ only in the sign of the book:

**Table 2. Configurations.**

| Configuration | Book | Γ_book | Hedge after a price rise |
|---|---|---|---|
| short | dealers sold n₀ straddles | < 0 | buy (with the trend) |
| none | empty book; dealers do not trade | 0 | — |
| long | dealers bought n₀ straddles | > 0 | sell (against the trend) |

**How dealers reach herding.** Dealers never interact with chartists directly. After a price change Δp
the book delta changes by about Γ_book·Δp, and the hedge sends an order of −Γ_book·Δp lots. With short
gamma this order follows the move; it executes against the book and pushes the price further by λ per lot,
where λ is the price impact of one lot. In a local approximation the price move is multiplied by
M = 1/(1 + λΓ_book) (Frey and Stremme, 1997; derivation in the section of member B), which is above one
for short gamma and below one for long gamma. The amplified price change enters the chartists' field
through the price term (a2/v1)·Δp/p. Because herding itself moves the price, this term contains a
component κ·m proportional to the chartist magnetisation m: we measure the strength of this price channel
as κ = (a2/v1)·b, where b is the least-squares slope of the one-step log return on m. The price channel
then acts like an addition to the global coupling a1. Short gamma should strengthen it, so that herding
needs a weaker local coupling, and long gamma should weaken it. This is the reasoning behind the main
hypothesis J_c(short) < J_c(none) < J_c(long).

### Order parameter

The state of herding is measured by the magnetisation of the chartists, m_t = (n_opt − n_pess)/N_ch. For
each J we compute the susceptibility χ(J) = N_ch·Var_t(|m_t|) over the steps after burn-in; it peaks where
the fluctuations of the herd are largest, and the location of the peak, J_c, is the critical coupling of
the replication (refined by a parabola through the three points around the maximum). The absolute value
is used because in the ordered phase of a finite system the sign of m flips between the two herds, which
would inflate Var(m) after the transition.

### Algorithms

The three procedures below are the ones that cannot be read off the description directly. Names in
brackets point to the code.

**Algorithm 1. One simulation step** (`AgentBasedModel/simulator/simulator.py`, `Simulator.simulate`).

```text
record the state: price p_t (mid-point), agent types and sentiments
for each chartist i:
    x     <- (n_opt - n_pess) / N_ch                       # snapshot at the start of the step
    local <- mean current sentiment (+1 / -1) of the 4 ring neighbours
    U     <- a1 * x + (a2 / v1) * (p_t - p_{t-1}) / p_t + J * local
    switch optimist -> pessimist with probability v1 * (N_ch / N) * exp(-U)
    switch pessimist -> optimist with probability v1 * (N_ch / N) * exp(+U)
shuffle all 112 agents; each acts once (posts, cancels or executes orders; dealers hedge)
record signed and gross executed order flow for the step
pay the dividend D_t per share held and interest r on cash
draw D_{t+1} = D_t * exp(eps),  eps ~ N(0, 0.005)
```

**Algorithm 2. One step of a dealer** (`AgentBasedModel/agents/dealer.py`, `Dealer.call`).

```text
if one side of the order book is empty: log the skip, advance t and return
p     <- mid-price;  append p to the dealer's price history
sigma <- max(sample std of up to 50 log returns, 0.003),
         using 0.003 if fewer than two returns are available
for each live straddle with T = expiry - t <= 5:                # close 5 steps before expiry
    cash += sign * q * BS_straddle_price(p, K, T, r, q_div, sigma);  remove it
if sign != 0 and t > 0 and t mod 15 == 0:                                # new straddle every 15 steps
    K <- round(p, 0.1);  cash -= sign * q * BS_straddle_price(p, K, 60, r, q_div, sigma)
    add the straddle (K, expiry t + 60, quantity q)
Delta_book <- sign * sum over straddles of q * Delta_straddle(p, K, T, r, q_div, sigma)
Gamma_book <- sign * sum over straddles of q * Gamma_straddle(p, K, T, r, q_div, sigma)
order <- round(-Delta_book - position)                     # target position = -Delta_book
send a market buy of order lots if order > 0, a market sell of -order lots if order < 0
log p, sigma, Delta_book, Gamma_book, order and the unfilled part; advance t
```

Here sign = −1 for short, +1 for long and 0 for none; q = 5 straddles per issue for each dealer, and
q_div = D_t/p is the dividend yield.

**Algorithm 3. The critical coupling of one replication** (`analysis/susceptibility.py`,
`critical_coupling`).

```text
for each J in 0, 0.1, ..., 2.0:                            # 21 separate simulations
    run 1500 steps; if the run failed, leave the point out
    m_t <- (n_opt - n_pess) / N_ch for steps 501..1500
    chi(J) <- N_ch * Var_t(|m_t|)
J* <- the grid point with the largest chi
if J* is the first or last completed point:
    J_c <- J*, flagged as an edge peak
else:
    fit a parabola to J* and its nearest completed neighbours
    use the vertex if the parabola is concave, clipped to those neighbours
```

### The mechanism in the full data (Figure F3)

Before the hypotheses are tested, F3 checks on the runs of the main experiment (3779 valid runs of 3780)
that the dealers act as designed. The hedge has the intended direction at every value of J (panel a): the
dealers' flow is positively correlated with the previous price change for short gamma (median 0.097 over
the grid) and negatively for long gamma (−0.109), and the correlation is stronger above J ≈ 1, where the
herd is almost fully ordered. Dealers account for about 11% of the executed aggressive volume below J_fix
and for 9–10% above it (panel c). Panel b shows why the effect on herding is small: the price channel κ falls from about 0.5 at
J = 0 to about zero at J = 2 in all three configurations, and the three curves almost coincide. Over the
whole grid short gamma raises κ by a factor of 1.10 and long gamma does not lower it; the confidence
intervals are given in the results section. With the team's value of the price impact, λ = 0.0018 per lot
(the prereg rule, section of member B), the Frey multiplier of the actual book is 1.17 for short gamma and
0.87 for long gamma. It is smaller than the 1.25 assumed in the design because the straddles drift away
from the money after they are issued: the median gamma of the book is 80.8 in absolute value, against
240 × 0.459 = 110 for a book of at-the-money straddles.

![F3](figures/F3_mechanism.png)

**Figure F3.** The hedging mechanism in the main experiment (book n₀ = 240, 60 replications, failed runs
left out). (a) Correlation of the dealers' signed market-order volume at step t with the price change from
t − 1 to t. (b) Strength of the price channel κ = (a2/v1)·b, b the slope of the log return on the chartist
magnetisation. (c) Dealers' share of the executed aggressive volume. Lines are medians over replications at
each J, bands the interquartile range (in panel b for 'none' only); the dotted line marks J_fix = 1.0.

### Base model and changes

The exchange and the four types of traders without options come from the agent-based market of A's
coursework. Before the pre-registration we made the following changes: the price term of the chartist
field was corrected from a2·v1·Δp/p to (a2/v1)·Δp/p, which at v1 = 0.1 is 100 times larger; market makers
now shift both quotes in the same direction against their position and always quote at least min_quote
lots, whereas the original version moved bid and ask in opposite directions and stopped quoting at the
inventory limit; chartists sit on a ring of their own instead of a ring through all traders; the exogenous
price shock of the original runs was removed; the population was raised from 9 agents to 100. After
registration we added a journal of the aggressive order flow per agent type, on which the measures of F3
and the estimate of λ are based, the Black–Scholes module (`options/`) and the 12 option dealers, which
brought the population to 112 as fixed in the pre-registration.

## Conclusions

**Answer to the research question.** In our model the sign of the dealers' gamma does not shift the
critical coupling of the herding transition by a detectable amount. None of the three pre-registered
hypotheses is supported: the order of J_c (MH: Jonckheere–Terpstra p = 0.639), the order of volatility
at J_fix (A1: p = 0.166, Holm-adjusted 0.498) and the larger hysteresis loop under short gamma (A2:
Mann–Whitney p = 0.549) are all not rejected at α = 0.05, with or without the Holm correction.

**The mechanism works, but weakly.** Every link of the chain we designed is present in the data. The hedge
trades with the trend under short gamma and against it under long gamma (F3), and dealers account for about
11% of the executed aggressive volume. Short gamma strengthens the price channel of the chartist field by a
factor of 1.10 [1.01; 1.26], consistent with the Frey multiplier of 1.17 of the actual book; it raises
median volatility by 19% (ratio 1.19 [0.94; 1.44]; over 10-step returns 1.36 [0.86; 2.11]) and lowers the
median J_c by 0.08 [−0.01; 0.18]. All these effects point in the predicted direction, but only the first
excludes no effect. Long gamma does not mirror short gamma: the price channel is not weakened (1.03
[0.91; 1.17] against a predicted 0.87), and volatility and J_c do not differ from the market without
dealers. The experiment leaves the source of this asymmetry open.
The local Frey multiplier provides a benchmark for the base book (F10, section of member B). At J_fix and
240 straddles, the short-gamma prediction of 1.162 is close to the observed ratio of 1.180 using
the original control. Both the original and pooled intervals at that size include one. At 480
straddles, the original ratio is 0.752 [0.638, 0.988]. With the common pool of 150 controls, the
ratio is 0.830 [0.757, 1.034], so the evidence of a reduction depends on the control sample. At
960 straddles both short-gamma intervals lie above one. Every long-gamma interval includes one.
The benchmark assumes immediate feedback. In the simulation dealers act in random order during
each step, so the response to a price move can extend over several steps. A comparison over
several return horizons would help assess the role of this delay.

**Why the effect is not detected.** The dealers change the price channel by about 10%, while J_c varies
across replications with a standard deviation of 0.21–0.28. With 60 replications, a one-sided test of the
difference in median J_c at α = 0.05 detects a shift of 0.124 with 80% power, above the observed 0.080; a
simulation of the Jonckheere–Terpstra test at the Holm level, with only short gamma shifting J_c, gives a
similar value. These are post hoc calculations. Detecting a shift of 0.080 would take about
60·(0.124/0.080)² ≈ 145 replications per configuration. The effect is also smaller than
designed: the book size was fixed by the Frey rule for at-the-money straddles, but the ladder drifts away
from the money, so the multiplier is 1.17 instead of 1.25. Larger books do not change the picture: across
five sizes there is no consistent growth of the shift, and even at 4·n₀ (M = 1.94) the shift of −0.10 has
p = 0.072 in an exploratory, uncorrected test. The correct wording is therefore "not detected": a small
effect of short gamma is not excluded.

**What this means for real markets.** In our market, short-gamma hedging by dealers with about 11% of the
turnover strengthens the reaction of prices to herding and tends to raise volatility, in line with the
empirical link between hedging demand and intraday momentum (Baltussen et al., 2021), but it does not by
itself push the market into herding at a weaker interaction between traders. For that, hedging would have
to be a much larger part of the order flow, or traders much more sensitive to the price trend than in our
calibration.

**Limitations.** (1) *Scale of the model* (member B): the volatility per step is about 0.0014 against
0.0113 per day in the data, 52% of the steps have a zero return, the lag-1 autocorrelation of returns is
+0.36 against −0.14, and the excess kurtosis is unstable across runs; the calibration matches the shape of
returns, not their level. (2) *Strength of the price channel* (members B and C): the conclusions hold for
a2 = 30, the strengthened reaction of chartists to the price trend adopted in Amendment 1; with a2 = 1 the
dealers' channel is practically absent. (3) *Power and measures* (member C): the main test has less power
than designed, the hysteresis area with an absolute value is biased upwards by noise, and the sensitivity
analysis is exploratory. (4) *Dealers* (member A): they price options by Black–Scholes with a historical
volatility that sits at its floor of 0.003 in most steps, the option counterparties are outside the model,
the hedge is rebalanced in every step without a no-trade band, each closed straddle unwinds its hedge in a
single market order (about a third of the dealers' volume), new straddles start with a small non-zero
delta, and the populations of the trader types are fixed; with a single asset, there is no cross-market
hedging. (5) *Market mechanics* (member A): no time priority at equal prices, filled orders among the
candidates for cancellation, rounding of the mid-price and no budget constraints (Model section); they are
the same in all configurations, but they add noise to one-step price changes.

**Further work.** The analysis above suggests four extensions: about 145 replications per configuration
to test a shift of the size we observed; a model of the microstructure noise in the volatility estimate
instead of coarser sampling; a calibration of the chartists' reaction to the trend on intraday data; and a
study of the asymmetry between short and long gamma, for example with hedging bands or with dealers who
hedge only part of their delta.

## References for this section

- Baltussen, G., Da, Z., Lammers, S., & Martens, M. (2021). Hedging demand and market intraday momentum.
  *Journal of Financial Economics*, 142(1), 377–403. doi:10.1016/j.jfineco.2021.04.029
- Cont, R., & Bouchaud, J.-P. (2000). Herd behavior and aggregate fluctuations in financial markets.
  *Macroeconomic Dynamics*, 4(2), 170–196. doi:10.1017/S1365100500015029
- Frey, R. (1998). Perfect option hedging for a large trader. *Finance and Stochastics*, 2(2), 115–141.
  doi:10.1007/s007800050035
- Frey, R., & Stremme, A. (1997). Market volatility and feedback effects from dynamic hedging.
  *Mathematical Finance*, 7(4), 351–374. doi:10.1111/1467-9965.00036
- Gennotte, G., & Leland, H. (1990). Market liquidity, hedging, and crashes. *American Economic Review*,
  80(5), 999–1021.
- Lux, T., & Marchesi, M. (1999). Scaling and criticality in a stochastic multi-agent model of a financial
  market. *Nature*, 397(6719), 498–500. doi:10.1038/17290
- Ni, S. X., Pearson, N. D., Poteshman, A. M., & White, J. (2021). Does option trading have a pervasive
  impact on underlying stock prices? *Review of Financial Studies*, 34(4). doi:10.1093/rfs/hhaa082
- Samanidou, E., Zschischang, E., Stauffer, D., & Lux, T. (2007). Agent-based models of financial
  markets. *Reports on Progress in Physics*, 70(3), 409–450. doi:10.1088/0034-4885/70/3/R03

## Appendix A1: model and experiment parameters

All values are taken from the code (`AgentBasedModel/`, `options/`, `experiments/config.py`) as frozen
under the tag `config-v1`. The final n₀, J_fix and J_ref were recorded in the change log of
`docs/prereg.md` on 2 December 2026 and entered into `experiments/config.py` before the tag.

**Source of each value:**

- **data**: estimated by calibration to daily S&P 500 returns (`docs/calibration.md`);
- **literature**: the form of a rule or a value from a published model;
- **base model**: default of the base agent-based model, unchanged;
- **prereg**: chosen and fixed in `docs/prereg.md` before the full runs;
- **Amendment 1**: changed by Amendment 1 to the prereg (section 11) before the full runs;
- **prereg rule**: not chosen but computed by a rule fixed in the prereg.

### A1.1 Population (112 agents)

| Type | Number | Share | Source | Where in the code |
|---|---|---|---|---|
| Noise traders (`Random`) | 30 | 26.8% | prereg | `MarketConfig.n_random` |
| Fundamentalists (`Fundamentalist`) | 20 | 17.9% | prereg | `MarketConfig.n_fundamentalist` |
| Chartists on the ring (`Chartist`) | 35 | 31.3% | prereg | `MarketConfig.n_chartist` |
| Market makers (`MarketMaker`) | 15 | 13.4% | prereg | `MarketConfig.n_market_maker` |
| Option dealers (`Dealer`) | 12 | 10.7% | prereg | `MarketConfig.n_dealer` |

Each type makes up at least 10% (assignment requirement, section 2.2). Dealers are present in all
configurations; in the none configuration their book is empty and they do not trade.

### A1.2 Exchange and fundamental value

| Parameter | Value | Source | Where in the code |
|---|---|---|---|
| Matching | continuous double auction with a limit order book, price priority, execution at the price of the resting order | base model | `ExchangeAgent.limit_order`, `market_order` |
| Market price | mid-point of the spread, rounded to the tick | base model | `ExchangeAgent.price` |
| Tick size | 0.1 | base model | rounding in `Trader._buy_limit` etc. |
| Initial price | 100 | base model | `ExchangeAgent(price=100)` |
| Initial book | 1000 orders, 500 each with prices from N(75, 25) and N(125, 25); orders priced at or below 100 become bids, above 100 asks; size uniform on 1–5 lots; these orders have no owner and are never cancelled | base model | `ExchangeAgent._fill_book`, `MarketConfig.book_volume` |
| Risk-free rate r | 5·10⁻⁴ per step (on agents' cash) | base model | `ExchangeAgent(rf=5e-4)` |
| Initial dividend | r · 100 = 0.05 per step | base model | `ExchangeAgent.__init__` |
| Dividend process | D_{t+1} = D_t · exp(ε), ε ~ N(0, 0.005) | base model | `ExchangeAgent._next_dividend` |
| Fundamental value | discounted known dividends plus a perpetuity; with one known dividend ≈ D/r = 100 | base model | `Fundamentalist.evaluate` |
| Transaction costs | 0 | base model | `ExchangeAgent(transaction_cost=0)` |
| Initial cash | 1000 (dealers 10⁶, so that their equity never crosses zero: an agent's return is divided by its equity) | base model / prereg | `MarketConfig.cash`, `dealer_cash` |

### A1.3 Noise traders

| Parameter | Value | Source | Where in the code |
|---|---|---|---|
| Side | buy or sell with probability 1/2 | base model | `Random.call` |
| Action per step | market order 15%, limit order 35%, cancel own order 35%, nothing 15% | base model | `Random.call` |
| Limit price | 35%: uniform inside the spread; 65%: behind the best price at an exponential distance with mean 2.5 | base model | `Random.draw_price`, `draw_delta` |
| Order size | uniform on 1–5 lots | base model | `Random.draw_quantity` |

### A1.4 Fundamentalists

| Parameter | Value | Source | Where in the code |
|---|---|---|---|
| Known future dividends | 1 | base model | `Fundamentalist(access=1)` |
| Order size | min(round(\|p_f − p\| / p / 0.005), 5): about 1 lot per 0.5% gap between price and fundamental value, at most 5 | base model | `Fundamentalist.draw_quantity` |
| Action per step | 55% trade, 45% cancel own oldest order | base model | `Fundamentalist.call` |
| Trading rule | if p_f is above the best ask: market buy or sell limit above p_f (equally likely); below the best bid: the mirror image; inside the spread: buy limit below p_f or sell limit above p_f; distance from p_f exponential with mean 2.5 | base model | `Fundamentalist.call` |

### A1.5 Chartists

| Parameter | Value | Source | Where in the code |
|---|---|---|---|
| Sentiment field | U = a1·x + (a2/v1)·(Δp/p) + J·local; x the global chartist opinion, local the mean sentiment of ring neighbours | literature (Lux & Marchesi, 1999; price term: Samanidou et al., 2007, eq. 17) | `Chartist.sentiment_field` |
| Switching probability per step | v1 · (N_ch / N) · exp(∓U) | literature (Lux & Marchesi, 1999) | `Chartist.change_sentiment` |
| a1, weight of the global opinion | 0.6 | prereg (below the mean-field threshold a1 = 1, so that the transition is driven by the local coupling J) | `experiments/config.py: BASE` |
| a2, weight of the price trend | 30 | Amendment 1 (at a2 = 1 the power of the main test ≈ 0.05; `docs/power.md`) | `BASE` |
| v1, revision frequency | 0.1 | base model | `BASE` |
| Ring neighbours | 2 on each side, chartists only | prereg | `MarketConfig.ring_radius`, `build_market` |
| Local coupling J | grid 0–2 in steps of 0.1 (experimental variable) | prereg | `experiments/config.py: J_GRID` |
| Action per step | optimists buy, pessimists sell: market order 15%, limit order 35%, cancel own latest order 35% | base model | `Chartist.call` |
| Order price and size | as for noise traders | base model | `Random.draw_price`, `draw_quantity` |

### A1.6 Market makers

| Parameter | Value | Source | Where in the code |
|---|---|---|---|
| Quotes | both sides every step, one tick outside the best prices; both quotes shifted against the accumulated position by at most one spread width | correction of the base model (prereg, section 2) | `MarketMaker.call` |
| Quote size | max(min_quote, softlimit − 1 ∓ position) | base model + quoting obligation | `MarketMaker.call` |
| `mm_softlimit` | 100 | data (5×5 grid; the value coincided with the original one) | `BASE` |
| `mm_min_quote`, quoting obligation | 1 (was 5) | data (calibration to excess kurtosis and ACF(\|r\|)) | `BASE` |

### A1.7 Option dealers

| Parameter | Value | Source | Where in the code |
|---|---|---|---|
| Configurations | short (sold the book), none (empty book), long (bought the book) | prereg | `Dealer(side=...)`, `MarketConfig.dealer_side` |
| Options | at-the-money straddles (a call and a put with one strike), strike = current price | prereg | `Dealer._roll` |
| Ladder | a new straddle every 15 steps, maturity 60 steps, closed 5 steps before expiry; 3–4 straddles in the book | prereg | `Dealer(issue_every=15, maturity=60, close_before=5)` |
| Pricing | Black–Scholes with a dividend yield; r = 5·10⁻⁴, q = current dividend / price | prereg | `options/black_scholes.py`, `Dealer._rates` |
| Volatility | standard deviation of the last 50 log returns, at least 0.003 per step | prereg | `options/volatility.py`, `Dealer(vol_window=50, vol_floor=0.003)` |
| Hedge | every step a market order up to the position −Δ of the book, size not limited | prereg | `Dealer.call` |
| Book size n₀ | 240 straddles in total (20 per dealer, 5 in each issue) | prereg rule: λ·\|Γ\| = 0.2, λ ≈ 0.0018, straddle gamma 0.459 at S = 100, T = 32.5, σ = 0.003 | `MarketConfig.dealer_book`, `experiments/config.py: N0` |
| Sizes for the sensitivity analysis | {0.25; 0.5; 1; 2; 4}·n₀ | prereg | `SIZE_FACTORS` |

### A1.8 Run protocol

| Parameter | Value | Source | Where in the code |
|---|---|---|---|
| Run length | 1500 steps | prereg | `STEPS` |
| Burn-in | 500 steps; statistics over steps 501–1500 | prereg | `BURN_IN` |
| Replications | 60 per configuration in the main tests, 30 per size in the sensitivity analysis | Amendment 1 | `N_REPS`, `N_REPS_SENSITIVITY` |
| Seeds | 1 000 000·configuration + 10 000·size + 100·J point + replication; debug runs +10 000 000 | prereg | `seed()` |
| J_ref | 0.0 | rule of Amendment 1 (the largest grid point left of the χ peak with χ at most half the maximum; there is none → 0) | `J_REF` |
| J_fix | 1.0 | prereg rule (the smallest grid point where mean \|m\| without dealers ≥ 0.8) | `J_FIX` |
| Failed runs | the grid point is excluded; with more than 3 failed points of 21 the replication is replaced | prereg | `MAX_FAILED_POINTS` |
| Hysteresis | 500 steps at J = 0, then J up and down the grid, 200 steps per level, the first 50 not used | prereg | `HYST_*` |

### A1.9 Statistical analysis

| Parameter | Value | Source | Where in the code |
|---|---|---|---|
| Significance level | α = 0.05, Holm correction for three hypotheses | prereg | `ALPHA`, `analysis/stats_tests.holm` |
| Tests | Jonckheere–Terpstra (MH, A1), one-sided Mann–Whitney (A2) | prereg | `analysis/stats_tests.py` |
| Permutations | 10 000 | prereg | `N_PERM` |
| Bootstrap | 10 000 resamples, 95% CI | prereg | `N_BOOT`, `CI_LEVEL` |
| Secondary analysis of A1 | σ of non-overlapping 10-step returns | prereg, section 10 | `SIGMA_HORIZON` |

### A1.10 Calibration data

| Parameter | Value | Source |
|---|---|---|
| Instrument, source, period | S&P 500 (^GSPC), Yahoo Finance, daily closing prices 2015–2024, 2515 returns | data |
| Target moments | mean ACF(\|r\|) at lags 1–20 = 0.285; excess kurtosis = 15.7 | data |
| Not in the criterion, reported for comparison | σ = 0.0113 per day; lag-1 autocorrelation of returns = −0.135 | data |
| Model step | a short intraday interval: the level of the model's σ (≈ 0.0014 per step) is below the daily one, so the calibration targets the shape of the distribution | prereg (team decision) |
