# Slides of part B (slides 5–7 of the joint deck, about 3 minutes)

Content of each slide and the speech for it, presented by B. The slides were drafted by A from part B
of the report (`report/sections_B.md`, `docs/calibration.md`, F1 and F10); B checks the content and gives
the speech. Slides are separated by `---`, as in `report/slides_A.md`. Part A ends with slide 4 (the
mechanism, F3); part C continues with slides 8–12.

---

## Slide 5. Calibration to the S&P 500

**Data:** S&P 500 (^GSPC), daily closes 2015–2024, 2515 log returns (Yahoo Finance)

**Targets (two stylized facts, Cont 2001):**
volatility clustering: mean ACF(|r|) at lags 1–20 = **0.285**; heavy tails: excess kurtosis = **15.7**

**Method:** only the parameters the prereg allows; behaviour of the traders fixed in advance
- 5×5 grid over the market makers' `softlimit` and `min_quote`, 10 runs per point, no dealers, J_ref = 0
- loss = sum of squared relative deviations of the two mean moments from the data

**Result:** `softlimit = 100`, `min_quote` 5 → **1**; on 30 new seeds ACF 0.213, excess kurtosis 11.5;
loss −86.5% (1.01 → 0.14)

![F1](../docs/F1_calibration_acf.png)

**Not matched:** σ per step 0.0014 against 0.0113 per day; lag-1 autocorrelation +0.36 against −0.14

> **Speech (≈ 60 s).** The market has to look like a real one before we put dealers into it. We took daily
> S&P 500 returns for 2015 to 2024 and two stylized facts from Cont: volatility clustering, measured by the
> autocorrelation of absolute returns over the first twenty lags, and heavy tails, measured by excess
> kurtosis. The traders' behaviour was fixed in the pre-registration, so the calibration could only change
> the market makers. On a five-by-five grid of their two parameters, with ten runs per point, the best
> choice lowers their minimum quote from five lots to one. On thirty new seeds this cuts the loss by
> eighty-six percent: the excess kurtosis rises from almost zero to 11.5, against 15.7 in the data, while
> volatility clustering is reproduced but stays weaker than in the data, as F1 shows. We calibrated the shape, not the level:
> a model step is a short intraday interval, so its volatility is about eight times lower than daily, and
> the lag-1 autocorrelation is positive, unlike the data. We report both as limitations.

---

## Slide 6. Price impact and the size of the dealers' book

**Frey feedback, locally:** hedge flow −Γ·ΔS, price move ΔS = λ(ε − Γ·ΔS)
⇒ **M = 1/(1 + λΓ)**: M > 1 for short gamma, M < 1 for long gamma

**Price impact λ** from the order book without dealers, at J_ref = 0:
λ = mean over Q = 10, 20, 50 of (FVS(Q) − spread)/Q = **0.0018** per lot

**Book size, fixed before the runs** (prereg rule λ·|Γ_book| = 0.2, designed M = 1.25):
Γ of one at-the-money straddle = 0.459 (S = K = 100, T = 32.5, σ = 0.003)
n₀ = 0.2 / (0.0018 · 0.459) = 241.9 → **n₀ = 240** straddles (a multiple of 12 dealers)

**After the runs:** the ladder drifts away from the money, median |Γ_book| = 80.8, so M = **1.17**
(short) and **0.87** (long), not 1.25

> **Speech (≈ 50 s).** The second part of my work connects the dealers to the market quantitatively. If
> outside traders push the price by lambda per lot, and the dealers' hedge adds minus gamma times the price
> move, then the move is multiplied by one over one plus lambda gamma: this is the local version of Frey's
> feedback. Lambda we measured in the order book: the extra price shift per lot when someone walks the book
> with ten, twenty or fifty lots, which gives 0.0018. The pre-registration asked for a book where lambda
> times gamma equals 0.2, a multiplier of 1.25. With the gamma of an at-the-money straddle this gives 240
> straddles, which we fixed before any run with dealers. In the full runs the multiplier turned out lower,
> 1.17, because the straddles move away from the money after they are issued.

---

## Slide 7. Does Frey predict the volatility? (Figure F10)

![F10](figures/F10_frey.png)

Observed median σ ratio to none at J_fix, 30 runs per group, 95% bootstrap CI, against Frey M:

| Book | short: M | short: observed | long: M | long: observed |
|---|---|---|---|---|
| n₀ = 240 | 1.16 | **1.18** [0.92; 1.70] | 0.86 | 1.05 [0.85; 1.22] |
| 2n₀ = 480 | 1.45 | **0.75** [0.64; 0.99] | 0.76 | 0.90 [0.69; 1.16] |
| 4n₀ = 960 | 2.02 | **1.56** [1.16; 2.14] | 0.60 | 1.04 [0.81; 1.30] |

- At n₀ the prediction for short gamma is close to the data; across sizes the ratios do not grow with
  the book
- Single sizes are fragile: with one pooled baseline of 150 'none' runs, 2n₀ short is 0.83 [0.76; 1.03]
- Long gamma: every interval includes 1, no damping
- Exploratory, outside the Holm family; λ and Γ uncertainty not included

> **Speech (≈ 50 s).** Finally, F10 checks the Frey prediction against the full experiment. For each book
> size we compare the multiplier with the observed ratio of median volatility to the market without
> dealers, at J_fix, with bootstrap intervals. At our base book the prediction for short gamma, 1.16, is
> very close to the observed 1.18, although that interval still includes one. But the response does not
> grow with the book as Frey predicts, and single sizes are fragile: the low value at twice the book
> depends on which runs without dealers we compare with, and with one pooled baseline its interval
> includes one. At four times the book volatility rises by about 1.6, below the predicted two. For long
> gamma we never see the predicted damping. So the local Frey
> multiplier is a good benchmark at the size we designed for, but it does not describe the market across
> book sizes. This is an exploratory comparison, outside the corrected tests. Gleb will now show the tests
> of our three hypotheses.
