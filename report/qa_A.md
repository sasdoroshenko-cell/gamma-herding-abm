# Defence: answers to the expected questions on part A

Answers for the questions on the model and the option dealer. Each one starts with what to say first; the
rest is for follow-up questions. Numbers are from [docs/results.md](../docs/results.md) (data of the tag
`config-v1`, λ = 0.0018) and [report/sections_A.md](sections_A.md); the slides are part A of the joint
deck (slides 1–4, see [report/slides_A.md](slides_A.md)).

## 1. How does a dealer work, step by step?

**Short answer.** In every step the dealer prices its book of straddles by Black–Scholes, computes the
book's delta and sends one market order that brings its stock position to minus that delta. Every 15
steps it opens a new at-the-money straddle, and it closes each straddle 5 steps before expiry.

**Details** (`AgentBasedModel/agents/dealer.py`, `Dealer.call`):
1. If one side of the order book is empty there is no price: the dealer skips the step and logs it.
2. It reads the price and estimates σ: the standard deviation of the last 50 log returns, at least
   0.003 (`options/volatility.py`, `historical_volatility`).
3. `_roll`: straddles with 5 or fewer steps to expiry are closed at their Black–Scholes value; every 15
   steps a new straddle is opened with strike = current price (rounded to the tick) and maturity 60. The
   premium goes to the dealer's cash: a long dealer pays it, a short dealer receives it.
4. `book_greeks`: delta and gamma of the book are the sums over the straddles of quantity × the straddle
   delta and gamma, times the sign of the book (−1 short, +1 long).
5. The hedge order is round(−Δ_book − position) lots, sent as a market order (`_buy_market` or
   `_sell_market`); the part that could not be filled is logged as `unfilled`.
6. Everything is written to `dealer.history`: price, σ, delta, gamma, order, position, number of
   straddles.

At the start each dealer already holds the full ladder (remaining maturities 60, 45, 30 and 15 steps, all
struck at the initial price), so the book gamma does not start from zero.

*What happens when a straddle is closed?* Its delta leaves the book, so the hedge target jumps and the
dealer unwinds the stock position accumulated over the straddle's life with one market order. These
close-out steps (every 15 steps) carry about a third of the dealers' volume: 36% for short and 27% for
long gamma in a test run at J = 1. For short gamma the unwind sells after a rise, against the trend the
hedge followed before. This is the specified behaviour of a delta hedger, not a bug, and it is named in
the limitations. Each of the 12 dealers holds
20 straddles of the book of 240, 5 in each issue.

## 2. Why straddles, and why a ladder?

**Short answer.** We need a book whose sign of gamma we control and whose delta is small. An
at-the-money straddle has almost zero delta and the largest gamma, so selling it gives a short-gamma
position without a directional bet, and buying it gives long gamma. The ladder keeps the gamma roughly
stable over time.

**Details.**
- *Delta.* Δ_straddle = e^(−qT)(2N(d₁) − 1), small near the money but not exactly zero here: with
  per-step rates the drift term (r − q)·T is comparable to σ√T, so a straddle struck at the current price
  starts with a delta between about −0.18 and +0.19, depending on the dividend yield of the run
  (`straddle_delta(100, 100, 60, 5e-4, q, 0.003)` = 0.188 at q/r = 0.82, −0.178 at q/r = 1.19).
- *Gamma.* Γ_straddle = 2e^(−qT)φ(d₁)/(pσ√T), twice the gamma of one call, largest at the money.
- *Why a ladder.* A single straddle would lose its gamma as the price moves away from the strike and
  would expire. Opening one every 15 steps with maturity 60 keeps 3–4 straddles of different ages and
  strikes in the book, which is closer to a real dealer's book of many expiries.
- *Same book for short and long.* The three configurations differ only in the sign: same strikes, same
  sizes, same schedule (Table 2 of the Model section).

## 3. Why Black–Scholes with a historical volatility and a floor of 0.003?

**Short answer.** Dealers in practice hedge with Black–Scholes greeks; in our market there are no traded
options and so no implied volatility, so the dealer uses the historical volatility of the last 50 steps.
The floor is needed because the price often does not move: without it σ goes to zero and the gamma of an
at-the-money straddle grows without bound.

**Details.**
- *Is Black–Scholes correct in this market?* No, and it does not need to be. The model's returns are not
  lognormal (fat tails, many zero returns). What matters for our question is the hedging rule, the flow it
  creates, not whether the option prices are fair; we do not study the dealers' profit.
- *The floor binds most of the time.* In the calibrated market the volatility of a run is below 0.003 per
  step in 97% of the runs of the main experiment (median σ about 0.0015 at J = 0 and 0.0009 at J = 1), so
  the dealers effectively price with σ = 0.003. Their gamma is then driven by how far each strike is from
  the price and by the remaining maturity, not by volatility. We state this as a limitation.
- *Rates.* r = 5·10⁻⁴ per step, the model's risk-free rate; q = current dividend / price, the dividend
  yield of the asset, which pays a dividend every step.
- *Tests.* `tests/test_options.py`: textbook values, put–call parity with dividends, delta and gamma
  against numerical derivatives, straddle = call + put, the floor for a flat price.

## 4. How can dealers change herding if they never interact with chartists?

**Short answer.** Through the price. Chartists react to the last price change, (a2/v1)·Δp/p in their
field. The dealers' hedge adds a flow of −Γ_book·Δp lots after every price move, which follows the trend
under short gamma and goes against it under long gamma. In a local approximation the price move is
multiplied by M = 1/(1 + λΓ_book), 1.17 for short and 0.87 for long at our book size.

**Details.**
- *The chain.* price move → book delta changes by Γ_book·Δp → hedge order −Γ_book·Δp → executed against the
  book, moves the price by λ per lot → larger (short) or smaller (long) price change → price term of the
  chartist field.
- *κ, the price channel.* Herding itself moves the price, so the price term contains a part proportional
  to the magnetisation m. We measure it as κ = (a2/v1)·b, with b the least-squares slope of the one-step log
  return on m (`experiments/measures.py`, `price_channel`). It acts like an addition to the global coupling
  a1: the field is roughly (a1 + κ)·m + J·local. Short gamma should raise κ, so that a weaker local
  coupling J is enough for herding.
- *What we measured.* Over the whole grid κ(short)/κ(none) = 1.10 [1.01; 1.26], consistent with M = 1.17;
  κ(long)/κ(none) = 1.03 [0.91; 1.17], not the predicted 0.87.
- *Why only the price channel?* That is the design: dealers do not observe or imitate anyone, they follow
  their hedging rule. Any effect on herding has to go through prices, which is what makes the question
  clean.

## 5. Why is the Frey multiplier 1.17 and not the designed 1.25?

**Short answer.** The book size was chosen so that λ·|Γ_book| = 0.2 for a book of at-the-money straddles,
which would give M = 1/(1 − 0.2) = 1.25. But a straddle is at the money only on the day it is issued;
afterwards the price moves away from its strike and its gamma falls. The real book has a median gamma of
80.8 instead of 240 × 0.459 = 110, so λ|Γ_book| ≈ 0.15 and M ≈ 1.17.

**Details.**
- 0.459 is the gamma of one straddle at S = K = 100, T = 32.5 (the mean remaining maturity of the ladder)
  and σ = 0.003; λ = 0.0018 per lot (section of member B).
- The rule was fixed in the prereg before any run, so we kept n₀ = 240 and report the lower multiplier as a
  limitation of the design rather than changing the book after seeing the results.
- With λ = 0.0011 (the full-data check with orders of 50 lots) the multiplier would be 1.10; the team kept
  the prereg value (question 6 of part C).

## 6. Why a1 = 0.6, a ring of radius 2, and this form of the chartist field?

**Short answer.** The field U = a1·x + (a2/v1)·Δp/p + J·local is the Lux–Marchesi opinion field with our
local term added. With the global term alone the market starts to herd at a1 = 1 (the mean-field
threshold). We set a1 = 0.6, below that threshold, so that the transition is caused by the local coupling
J, the variable of our experiment.

**Details.**
- *Debug sweep before registration.* With a1 = 1 the peak of χ was at J = 0–0.2, at the edge of the grid,
  so a downward shift of J_c by short gamma could not be seen. With a1 = 0.6 the peak lies inside the grid;
  in the full runs the median J_c is 0.38–0.49.
- *Ring.* Each chartist sees two neighbours on each side, a one-dimensional chain like the Ising model.
  Local interaction is what gives a transition in J; chartists have their own ring, so every neighbour has
  a sentiment.
- *Price term.* Samanidou et al. (2007, eq. 17) write it as (a2/v1)·Δp/p. The base code had a2·v1·Δp/p,
  100 times smaller at v1 = 0.1; we corrected it before the prereg.
- *a2 = 30.* Set by Amendment 1 from runs without dealers: with a2 = 1 the price channel was too weak for
  any dealer effect to be testable (power ≈ 0.05). Details in question "Isn't a2 = 30 tuning" of part C.

## 7. Why a limit order book and not a price set by excess demand?

**Short answer.** The Frey multiplier needs the price impact λ of one lot. In a limit order book λ follows
from the depth of the book and can be measured; with a price-adjustment rule it would be a free parameter
that we would simply choose. The hedge orders also execute against real resting orders, as they would in a
real market.

**Details.**
- λ is measured as (FVS(Q) − spread)/Q: the extra price shift per lot when buying and selling Q lots by
  walking the book (section of member B).
- The closest published model of this kind is Chiarella, Iori and Perelló (2009): fundamentalist, chartist
  and noise behaviour in a limit order book.
- *The cost.* A tick of 0.1 at a price of about 100 and orders of 1–5 lots make the price discrete: 52% of
  the steps have a zero return and σ per step is about 0.0014. This is why the calibration matches the
  shape of returns, not their level.

## 8. What did you write, and what comes from the base model?

**Short answer.** The exchange and the four types of traders (noise traders, fundamentalists, chartists,
market makers) come from the base model of my coursework. I fixed it, built the 112-agent market of the
project, wrote the order-flow journal, the Black–Scholes module and the dealer, and the scripts and tests
for them.

**Details** (all in the commit history under my name):
- *Fixes before the prereg* (commit "Base model for the project"): the chartist price term
  (a2/v1 instead of a2·v1); market makers shift both quotes the same way against their position and always
  quote at least `min_quote` lots; chartists on their own ring; no exogenous price shock; 100 agents instead
  of 9.
- *Market assembly:* `AgentBasedModel/builder.py` (`MarketConfig`, `build_market`, `magnetisation`,
  `dealer_gamma`, `dealer_flow`).
- *Order-flow journal:* `ExchangeAgent._record_flow` and `pop_flow` in `AgentBasedModel/agents/agents.py`:
  the signed aggressive volume of each agent type per step. λ, the dealers' share and the correlation in F3
  are computed from it.
- *Options:* `options/black_scholes.py` (price, delta, gamma of calls, puts and straddles with a dividend
  yield) and `options/volatility.py`.
- *Dealer:* `AgentBasedModel/agents/dealer.py`.
- *Scripts:* `scripts/smoke_run.py`, `debug_sweep_J.py`, `mechanism_check.py`, `make_f3.py`.
- *Tests:* `tests/test_dealer.py` (ladder, closing before expiry, delta neutrality after the hedge, hedge
  direction after a price rise, sign of the gamma, premium direction, an empty book never trades, 12
  dealers in the population), `tests/test_options.py`, `tests/test_market.py`, `tests/test_flow.py`.

## 9. What does F3 show, and which code builds it?

**Short answer.** F3 checks on the full data that the dealers act as designed: (a) the hedge goes with the
trend under short gamma and against it under long gamma at every J; (b) the price channel κ is only
slightly stronger under short gamma and not weaker under long; (c) dealers trade about 11% of the
aggressive volume. It is built by `python scripts/make_f3.py`.

**Details (the chain from a run to the picture).**
1. `experiments/measures.py`: for every run, the correlation of the dealers' flow at t with the price
   change from t − 1 to t, κ (`price_channel`) and the dealers' share of the executed aggressive volume.
2. `experiments/run_sweep.py`: one row per run in `results/summary/sweep.csv`.
3. `scripts/make_f3.py`: the 3779 valid runs of the main experiment (book n₀, replications 0–59), median and
   interquartile range over replications at every J, three panels in the colours of the other figures.
   A repeated build gives the same file byte for byte.

## Other likely questions

**Why are dealers present in the none configuration?** So that the population is the same in all three
configurations: 112 agents with the same number of each type, and the same shares N_ch/N in the chartists'
switching rule. In none their book is empty and they never trade (`tests/test_dealer.py`).

**Who buys the options from the dealers?** Clients outside the model. Premiums and close-out values only
change the dealers' cash and never create orders in the book; the only trace of the options in the market
is the hedge flow, including the unwind of the hedge when a straddle is closed. This isolates the hedging channel from any option-market effects.

**Why hedge with market orders, every step, without a limit on size?** That is the textbook continuous
delta hedge and the case the Frey model describes. Real dealers hedge in bands and in discrete times,
which would weaken the feedback; we name this as a limitation and as an extension.

**Why does long gamma not mirror short gamma?** We do not have a tested explanation. The long hedge does
go against the trend (correlation −0.109) and has the same share of volume as the short hedge, but the
price channel is not weakened. We report it as a finding, not as a mechanism.

**Is the model a realistic market?** It reproduces two stylized facts in shape, fat tails and volatility
clustering, but not the level of volatility, and one step is a short intraday interval of unknown length.
Our conclusions are about the mechanism in this artificial market, not a forecast for the S&P 500.

**Is the order book realistic?** It is a continuous double auction with price priority, but with a few
simplifications of the base model that we kept because the market was calibrated with them: orders at the
same price execute newest first (no time priority); filled orders stay in the agents' lists, so some
cancellations do nothing (noise traders effectively cancel about 20% per step, not 35%); the mid-price is
rounded to the tick, which adds noise to one-step price changes; and agents have no budget or short-sale
limits. All of these are the same in short, none and long, so they add noise but do not bias the
comparison (Model section, "Simplifications of the market mechanics").
