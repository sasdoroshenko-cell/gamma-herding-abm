# Slides of part A (slides 1–4 of the joint deck, about 3 minutes)

Content of each slide and the speech for it. Slides are separated by `---`, so the file can be turned into
a deck as it is (for example with Marp) or copied into the joint deck. Numbers are those of the report
(`docs/results.md`, λ = 0.0018). Part B continues with slides 5–7, part C with slides 8–12.

---

## Slide 1. Option hedging as a hidden coupling

**How the gamma of option dealers changes the herding transition in an agent-based market**

Alexandra Doroshenko (A) · Semen Burlakov (B) · Gleb Nazarov (C)
HSE, Faculty of Computer Science · Financial Mathematics · 15 December 2026

Question: *does the sign of the dealers' gamma shift the critical coupling J_c at which traders start to
herd?*

> **Speech (≈ 30 s).** Option dealers who delta-hedge must trade the stock whenever its price moves. With
> short gamma they buy after a rise and sell after a fall, so they push the price further; with long gamma
> they trade against the move. Separately, agent-based models explain crashes and fat tails by herding.
> We connect the two and ask: does the sign of the dealers' gamma change the strength of interaction at
> which a market starts to herd?

---

## Slide 2. Idea and hypotheses

price move Δp → dealers' delta changes by Γ·Δp → hedge order −Γ·Δp → price impact λ per lot
→ amplified (short) or dampened (long) price move → chartists react to the price trend → herding

Frey multiplier: M = 1/(1 + λΓ) — above 1 for short gamma, below 1 for long gamma

Pre-registered on 23 November 2026, before the dealer was implemented:

- **MH:** J_c(short) < J_c(none) < J_c(long)
- **A1:** σ(long) < σ(none) < σ(short) at a fixed coupling J_fix
- **A2:** larger hysteresis loop under short gamma than without dealers

> **Speech (≈ 45 s).** The idea is a chain. When the price moves, the delta of the dealers' book changes
> by gamma times the move, and the hedge sends an order of that size. Under short gamma the order follows
> the trend; it hits the order book and moves the price further. Frey's model says the move is multiplied
> by one over one plus lambda gamma. Our chartists react to the price trend, so for them this extra push
> works like an additional coupling. Hence the main hypothesis: short gamma lowers the critical coupling,
> long gamma raises it. Two auxiliary hypotheses concern volatility and hysteresis. All three were
> registered before the dealer existed in the code.

---

## Slide 3. The model

| 112 agents | | |
|---|---|---|
| Noise traders 30 | Fundamentalists 20 | Market makers 15 |
| **Chartists 35** on a ring | **Option dealers 12** | every type ≥ 10% |

- Continuous double auction with a limit order book, tick 0.1, price = mid-point
- Chartist switches sentiment with probability v1·(N_ch/N)·exp(∓U),
  **U = a1·x + (a2/v1)·Δp/p + J·local** (Lux & Marchesi, 1999); a1 = 0.6 < 1, so herding needs J
- Dealers: ladder of at-the-money straddles (new every 15 steps, maturity 60), Black–Scholes delta,
  market-order hedge every step; book of **n₀ = 240** fixed in advance by the Frey rule (part B)
- Three configurations, same population: **short** (sold the book) · **none** (empty) · **long** (bought)

> **Speech (≈ 60 s).** The market has 112 agents trading one stock through a limit order book. Noise
> traders, fundamentalists and market makers come from our base model. The key players are 35 chartists
> sitting on a ring: each switches between optimism and pessimism depending on the global mood, the last
> price change and the mood of its four neighbours, weighted by the coupling J. We keep the global weight
> at 0.6, below the mean-field threshold of one, so herding appears only when the local coupling J is
> strong enough. The 12 dealers each hold a ladder of at-the-money straddles: a straddle has almost no
> delta and maximal gamma, so the sign of the book sets the sign of gamma. Every step they price the book
> by Black–Scholes and hedge with a market order. The three configurations differ only in that sign; the
> book size was fixed in advance by the Frey rule, which Semen will explain.

---

## Slide 4. Does the mechanism work? (Figure F3)

![F3](figures/F3_mechanism.png)

- (a) Hedge direction is right at every J: correlation with the last move +0.10 (short), −0.11 (long)
- (b) Price channel κ: short × **1.10** [1.01; 1.26], consistent with Frey M = 1.17; long not weaker
- (c) Dealers trade about **11%** of the aggressive volume

> **Speech (≈ 45 s).** Before testing the hypotheses we checked the mechanism on all runs of the main
> experiment. Panel a: the hedge goes with the trend under short gamma and against it under long gamma, at
> every value of J. Panel c: dealers make about eleven percent of the aggressive volume. Panel b is the
> key one: the strength of the price channel through which dealers reach the chartists. Short gamma
> strengthens it by a factor of 1.10, close to Frey's prediction of 1.17, but long gamma does not weaken
> it, and the three curves are very close. So the mechanism is there, but it is weak. Semen will now show
> how we calibrated the market and sized the dealers' book.
