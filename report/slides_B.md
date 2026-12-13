# Part B · Slides 5–7 · Approximately three minutes

## Slide 5. What did calibration improve?

![F1](../docs/F1_calibration_acf.png)

| Moment | S&P 500 | Baseline | Calibrated |
|---|---:|---:|---:|
| Mean ACF of absolute returns, lags 1–20 | 0.285 | 0.212 | 0.213 |
| Excess kurtosis | 15.72 | 0.43 | 11.50 |

- 2,515 daily log returns, 2015–2024. The full sample includes March 2020.
- 25 parameter pairs × 10 runs at J = 0 without active dealers. Minimum quote fell from 5 lots to 1.
- On 30 fresh seeds, loss fell 86.5%. Almost all the improvement came from the tails.

> **Speech (55 s).** We held trader behaviour fixed and varied two market-maker settings.
> The best pair kept the inventory limit at 100 and reduced the minimum quote to one lot,
> the lowest value we tested. We then used thirty fresh seeds. The loss fell sharply because
> simulated returns developed heavier tails. Figure 1 shows what barely changed. Volatility
> clustering remained weaker than in the index. The tail target also depends on the period.
> Leaving out March 2020 lowers excess kurtosis from 15.7 to 3.8. We kept the full sample.
> A model step has no fixed conversion to a trading day, so we compare distribution shapes.

---

## Slide 6. Why 240 straddles?

- Hedge flow ≈ −Γ ΔS. Solving ΔS = λ(ε − Γ ΔS) gives **M = 1/(1 + λΓ)**.
- Execution-cost proxy at J = 0, averaged over 10, 20 and 50 lots, gives λ ≈ 0.0018.
- Target λ|Γ| = 0.2. With ATM gamma 0.459 per straddle, 241.9 rounds to **240 across 12 dealers**.
- Short gamma at the base size and J = 1 gives M = 1.162. Varying λ from 0.0010 to 0.0024 gives 1.084–1.228.

> **Speech (55 s).** When prices rise, short-gamma dealers buy to rebalance. Long-gamma
> dealers sell. The multiplier describes how that feedback changes a price move if hedging
> happens immediately. We estimated lambda from the extra execution cost of walking the book.
> The midpoint moves less, so this is a proxy. We set a target multiplier of one point two five
> for short gamma before the main experiment. At the money that gives twenty straddles per dealer.
> As prices move away from the strikes, gamma changes. Using the median book gamma at our
> comparison point gives a smaller multiplier of about one point sixteen.

---

## Slide 7. Does the multiplier predict one-step volatility?

![F10](figures/F10_frey.png)

Short gamma at J = 1. Ratios of median volatility with pointwise 95% bootstrap intervals.

| Book | Frey M | Original control (30) | Pooled control (150) |
|---|---:|---|---|
| 240 | 1.16 | 1.18 [0.92, 1.70] | 1.05 [0.84, 1.52] |
| 480 | 1.45 | 0.75 [0.64, 0.99] | 0.83 [0.76, 1.03] |
| 960 | 2.02 | 1.56 [1.16, 2.14] | 1.67 [1.26, 2.22] |

Exploratory comparison outside Holm correction. All long-gamma intervals include one.

> **Speech (60 s).** The short-gamma prediction looks close at 240 straddles, but the
> interval includes one. At 480, the original interval lies below one. Each book size
> used a different set of thirty control runs, even though dealers are inactive in every
> control. Pooling all 150 controls moves the upper bound above one. We therefore cannot
> confidently claim a reduction. At 960 both intervals stay above one. For long gamma,
> the data leave room for both damping and amplification. An important reason to be cautious
> is timing. Dealers react to past price moves, so feedback can build over several steps.
> Gleb will now present the three preregistered tests.
