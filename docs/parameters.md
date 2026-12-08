# Model and experiment parameters

The same table appears as Appendix A1 of the report section of member A ([report/sections_A.md](../report/sections_A.md)).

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

## 1. Population (112 agents)

| Type | Number | Share | Source | Where in the code |
|---|---|---|---|---|
| Noise traders (`Random`) | 30 | 26.8% | prereg | `MarketConfig.n_random` |
| Fundamentalists (`Fundamentalist`) | 20 | 17.9% | prereg | `MarketConfig.n_fundamentalist` |
| Chartists on the ring (`Chartist`) | 35 | 31.3% | prereg | `MarketConfig.n_chartist` |
| Market makers (`MarketMaker`) | 15 | 13.4% | prereg | `MarketConfig.n_market_maker` |
| Option dealers (`Dealer`) | 12 | 10.7% | prereg | `MarketConfig.n_dealer` |

Each type makes up at least 10% (assignment requirement, section 2.2). Dealers are present in all
configurations; in the none configuration their book is empty and they do not trade.

## 2. Exchange and fundamental value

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

## 3. Noise traders

| Parameter | Value | Source | Where in the code |
|---|---|---|---|
| Side | buy or sell with probability 1/2 | base model | `Random.call` |
| Action per step | market order 15%, limit order 35%, cancel own order 35%, nothing 15% | base model | `Random.call` |
| Limit price | 35%: uniform inside the spread; 65%: behind the best price at an exponential distance with mean 2.5 | base model | `Random.draw_price`, `draw_delta` |
| Order size | uniform on 1–5 lots | base model | `Random.draw_quantity` |

## 4. Fundamentalists

| Parameter | Value | Source | Where in the code |
|---|---|---|---|
| Known future dividends | 1 | base model | `Fundamentalist(access=1)` |
| Order size | min(round(\|p_f − p\| / p / 0.005), 5): about 1 lot per 0.5% gap between price and fundamental value, at most 5 | base model | `Fundamentalist.draw_quantity` |
| Action per step | 55% trade, 45% cancel own oldest order | base model | `Fundamentalist.call` |
| Trading rule | if p_f is above the best ask: market buy or sell limit above p_f (equally likely); below the best bid: the mirror image; inside the spread: buy limit below p_f or sell limit above p_f; distance from p_f exponential with mean 2.5 | base model | `Fundamentalist.call` |

## 5. Chartists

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

## 6. Market makers

| Parameter | Value | Source | Where in the code |
|---|---|---|---|
| Quotes | both sides every step, one tick outside the best prices; both quotes shifted against the accumulated position by at most one spread width | correction of the base model (prereg, section 2) | `MarketMaker.call` |
| Quote size | max(min_quote, softlimit − 1 ∓ position) | base model + quoting obligation | `MarketMaker.call` |
| `mm_softlimit` | 100 | data (5×5 grid; the value coincided with the original one) | `BASE` |
| `mm_min_quote`, quoting obligation | 1 (was 5) | data (calibration to excess kurtosis and ACF(\|r\|)) | `BASE` |

## 7. Option dealers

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

## 8. Run protocol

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

## 9. Statistical analysis

| Parameter | Value | Source | Where in the code |
|---|---|---|---|
| Significance level | α = 0.05, Holm correction for three hypotheses | prereg | `ALPHA`, `analysis/stats_tests.holm` |
| Tests | Jonckheere–Terpstra (MH, A1), one-sided Mann–Whitney (A2) | prereg | `analysis/stats_tests.py` |
| Permutations | 10 000 | prereg | `N_PERM` |
| Bootstrap | 10 000 resamples, 95% CI | prereg | `N_BOOT`, `CI_LEVEL` |
| Secondary analysis of A1 | σ of non-overlapping 10-step returns | prereg, section 10 | `SIGMA_HORIZON` |

## 10. Calibration data

| Parameter | Value | Source |
|---|---|---|
| Instrument, source, period | S&P 500 (^GSPC), Yahoo Finance, daily closing prices 2015–2024, 2515 returns | data |
| Target moments | mean ACF(\|r\|) at lags 1–20 = 0.285; excess kurtosis = 15.7 | data |
| Not in the criterion, reported for comparison | σ = 0.0113 per day; lag-1 autocorrelation of returns = −0.135 | data |
| Model step | a short intraday interval: the level of the model's σ (≈ 0.0014 per step) is below the daily one, so the calibration targets the shape of the distribution | prereg (team decision) |
