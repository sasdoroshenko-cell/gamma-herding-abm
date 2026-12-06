# Sections by member A for the joint report

Prepared on 6 December 2026. The model is described as frozen under the tag `config-v1`; every value
comes from the code (`AgentBasedModel/`, `options/`, `experiments/config.py`), and the full list of
parameters with their sources is in Appendix A1. Figure F3 is drawn by `scripts/make_f3.py` from
`results/summary/sweep.csv`.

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
spread width. The quoting obligation min_quote keeps both sides of the book populated even at the
inventory limit. The two parameters softlimit = 100 and min_quote = 1 were estimated in the calibration
(section of member B).

### Option dealers

**Book.** The 12 dealers are identical and share a book of n₀ = 240 at-the-money straddles, a call and a
put with the same strike. A straddle at the money has almost no delta and the largest gamma, so it gives
the dealer a gamma exposure with little directional position. Each dealer holds a ladder: every 15 steps
it opens a straddle with maturity 60 steps and strike equal to the current price, and it closes a straddle
5 steps before expiry, so the book contains 3–4 straddles of different ages (20 straddles per dealer, 5
in each issue). At the start the full ladder is already in place, struck at the initial price. The
counterparties of the options are clients outside the model: premiums and close-out values change only
the dealer's cash and never reach the order book. The size n₀ was fixed in advance by the Frey rule
λ·|Γ_book| = 0.2 (section of member B).

**Pricing.** Options are valued by Black–Scholes with a dividend yield q = D_t/p_t and r = 5·10⁻⁴ per
step. For a straddle with strike K and remaining maturity T,

  Δ_straddle = e^(−qT)·(2N(d₁) − 1),  Γ_straddle = 2e^(−qT)·φ(d₁)/(pσ√T),
  d₁ = [ln(p/K) + (r − q + σ²/2)T]/(σ√T).

The volatility σ is the standard deviation of the last 50 log returns, with a floor of 0.003 per step:
without a floor the gamma of an at-the-money option grows without bound while the price stands still.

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

### The mechanism in the full data (Figure F3)

Before the hypotheses are tested, F3 checks on the runs of the main experiment (3779 valid runs of 3780)
that the dealers act as designed. The hedge has the intended direction at every value of J (panel a): the
dealers' flow is positively correlated with the previous price change for short gamma (median 0.097 over
the grid) and negatively for long gamma (−0.109), and the correlation is stronger above J ≈ 1, where the
herd is almost fully ordered. Dealers account for about 11% of the executed aggressive volume below J_fix
and for 9–10% above it (panel c). Panel b shows why the effect on herding is small: the price channel κ falls from about 0.5 at
J = 0 to about zero at J = 2 in all three configurations, and the three curves almost coincide. Over the
whole grid short gamma raises κ by a factor of 1.10 and long gamma does not lower it; the confidence
intervals are given in the results section. The realised multiplier is smaller than the 1.25 assumed in
the design because the straddles drift away from the money after they are issued: the median gamma of the
book is 80.8 in absolute value, against 240 × 0.459 = 110 for a book of at-the-money straddles.

![F3](figures/F3_mechanism.png)

**Figure F3.** The hedging mechanism in the main experiment (book n₀ = 240, 60 replications, failed runs
left out). (a) Correlation of the dealers' signed market-order volume at step t with the price change from
t − 1 to t. (b) Strength of the price channel κ = (a2/v1)·b, b the slope of the log return on the chartist
magnetisation. (c) Dealers' share of the executed aggressive volume. Lines are medians over replications at
each J, bands the interquartile range (in panel b for 'none' only); the dotted line marks J_fix = 1.0.

### Base model and changes

The exchange and the noise, fundamentalist and chartist agents come from the agent-based market of A's
coursework. Before the pre-registration we made the following changes: the price term of the chartist
field was corrected from a2·v1·Δp/p to (a2/v1)·Δp/p, which at v1 = 0.1 is 100 times larger; market makers
now shift both quotes in the same direction against their position and always quote at least min_quote
lots, whereas the original version moved bid and ask in opposite directions and stopped quoting at the
inventory limit; chartists sit on a ring of their own instead of a ring through all traders; the exogenous
price shock of the original runs was removed; the population was raised from 9 agents to 100. After
registration we added a journal of the aggressive order flow per agent type, on which the measures of F3
and the estimate of λ are based, the Black–Scholes module (`options/`) and the 12 option dealers, which
brought the population to 112 as fixed in the pre-registration.

## References for this section

- Frey, R., & Stremme, A. (1997). Market volatility and feedback effects from dynamic hedging.
  *Mathematical Finance*, 7(4), 351–374. doi:10.1111/1467-9965.00036
- Lux, T., & Marchesi, M. (1999). Scaling and criticality in a stochastic multi-agent model of a financial
  market. *Nature*, 397(6719), 498–500. doi:10.1038/17290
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
| `mm_min_quote`, quoting obligation | 1 (was 5) | data (calibration to kurtosis and ACF(\|r\|)) | `BASE` |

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
| Target moments | mean ACF(\|r\|) at lags 1–20 = 0.285; kurtosis = 15.7 | data |
| Not in the criterion, reported for comparison | σ = 0.0113 per day; lag-1 autocorrelation of returns = −0.135 | data |
| Model step | a short intraday interval: the level of the model's σ (≈ 0.0014 per step) is below the daily one, so the calibration targets the shape of the distribution | prereg (team decision) |
