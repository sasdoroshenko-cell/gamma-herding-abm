# Option hedging as a hidden coupling

Final project in Financial Mathematics (HSE, Faculty of Computer Science): how the gamma of option dealers changes the herding phase transition in an agent-based market model with a limit order book.

The model builds on the agent-based model from A's coursework (hypothesis 1, branch `hypothesis-1-phase-transition`).

**Language.** The report sections in `report/`, the results figures, the pilot, the power check and the mechanism check are in English. The original pre-registration and calibration log are in Russian. See `docs/prereg_EN.md` for the English translation of the pre-registration.

## Environment

Python 3.11 or newer is required. On macOS 27, scipy for Python 3.10 does not load (error `_spropack ... zero-fill section type`).

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

On Windows: `.venv\Scripts\pip install -r requirements.txt`. The versions in `requirements.txt` are pinned and install as prebuilt wheels on Python 3.11–3.14 (macOS arm64 and x86_64, Windows, Linux); nothing is compiled. If no suitable Python is available, install one with `uv` (`pip install uv`, then `uv python install 3.12` and `uv venv --python 3.12 .venv`) or from python.org.

## VS Code

1. File → Open Folder → this folder (`1d-abm-phase-transition`).
2. Cmd+Shift+P → Python: Select Interpreter → `./.venv/bin/python`.
3. Tests: the Testing tab (flask icon) or `pytest` in the terminal.

## Quick start

```bash
python scripts/smoke_run.py --J 0          # one run: summary and a plot of the price and |m|
python scripts/smoke_run.py --J 0.8 --a1 0.6
python scripts/smoke_run.py --J 0.5 --a1 0.6 --dealer short --book 240   # with dealers
python scripts/debug_sweep_J.py --quick    # small sweep over J to check that everything works
python scripts/debug_sweep_J.py            # debug sweep: docs/debug_sweep_J.png
python scripts/mechanism_check.py          # check of the hedging mechanism: docs/mechanism_check.png
pytest                                     # model tests
```

## Dealers

Every market contains 12 option dealers (`AgentBasedModel/agents/dealer.py`). The configuration is set in `MarketConfig`:

```python
MarketConfig(dealer_side='short', dealer_book=240)   # dealers sold 240 straddles in total (short gamma)
MarketConfig(dealer_side='long', dealer_book=240)    # dealers bought them (long gamma)
MarketConfig(dealer_side='none')                     # empty book, dealers do not trade
```

Each dealer holds a ladder of at-the-money straddles (a new one every 15 steps, maturity 60 steps, closed 5 steps before expiry). Every step it computes the delta and gamma of its book by Black–Scholes and keeps its position delta-neutral with a market order. The dealer's journal is `dealer.history`; the gamma of the whole book per step is `dealer_gamma(market)`, and the dealers' flow is `dealer_flow(market)`. The book size n₀ = 240 straddles was computed by the pre-registered Frey rule after calibration.

## Order-flow journal

At every step the exchange records the aggressive flow: how much each type of agent bought (+) or sold (−) with orders that executed immediately against the book (market orders and limit orders that crossed the spread). Orders that only rested in the book are not part of the flow.

```python
from AgentBasedModel.builder import MarketConfig, build_market, run

market = build_market(MarketConfig(a1=0.6), seed=1)
run(market, 1500)
info = market.simulator.info
info.flows[t]                 # {'Random': 3, 'Chartist': -5, ...} at step t
info.prices[t + 1] - info.prices[t]   # the price change caused by this flow
```

## Report and defence

- [Joint report (PDF)](report/report.pdf) and [Markdown source](report/report.md)
- [Joint slides (PDF)](report/Defence_Slides.pdf)
- [Timed defence script](report/defence_7min.md), covering slides 1–12 in 6:40 with a 20-second reserve
- [Part A](report/sections_A.md), [Part B](report/sections_B.md), and [Part C](report/sections_C.md)
- [Pre-registered hypotheses](report/hypotheses.md) and [statistical results](docs/results.md)

## Reproduce the reported figures

Use an isolated checkout with the dependencies in `requirements.txt` installed. The saved calibration
inputs and the committed experiment summaries suffice to regenerate F1–F10.

```bash
shasum -a 256 -c data/calibration/calibration_F1_F2_saved_data.zip.sha256
unzip -o data/calibration/calibration_F1_F2_saved_data.zip
python -m calibration.report       # F1–F2
python scripts/make_f3.py          # F3
python analysis/make_figures.py    # F4–F9
python -m frey.summary             # F10 and selected runs
python -m frey.sensitivity         # F10 with a common pool of 150 controls
python -m pytest -q
```

See the [calibration archive instructions](data/calibration/README.md) for what the ZIP restores.
The figure generators read saved results. To rebuild the statistical tables from the committed full-run
summaries, run `python analysis/run_analysis.py` before rebuilding the figures. Use the commands below
only when you intend to rerun simulations. Versions of the numerical and plotting packages can affect
the last digits of CSV output or the bytes of a figure.

To regenerate the report, run `python scripts/build_report_tex.py` followed by
`tectonic report/report.tex` from the repository root. The LaTeX source uses Libertinus fonts.

## Experiments and analysis

All run parameters are in `experiments/config.py`: the J grid, run length and burn-in, the number of replications, book sizes, and the hysteresis and analysis settings. The seed of each run is a function of (configuration, book size, grid point, replication) by the pre-registered formula, so any run can be repeated, and the computation can be split between machines and the CSV files merged afterwards.

The final values n₀ = 240, J_fix = 1.0 and J_ref = 0.0 were computed by the pre-registered rules after calibration and frozen under the tag `config-v1` before the full runs. Debug runs use a separate seed stream.

```bash
python experiments/run_sweep.py --scale debug --reps 2 --grid-step 0.5 --steps 600 --burn-in 200   # check
python experiments/run_sweep.py --scale main            # main experiment: 3 × 21 × 60 runs
python experiments/run_sweep.py --scale sensitivity     # plus 4 more book sizes with 30 replications each
python experiments/run_sweep.py --scale main --configs short   # only a part, e.g. on another machine
python experiments/run_hysteresis.py --scale main       # hysteresis loops for auxiliary hypothesis A2
python experiments/pilot.py                             # pilot of the whole pipeline with timing: docs/pilot.md
python experiments/power_check.py                       # power of the main hypothesis without dealers: docs/power.md
python experiments/kappa_check.py                       # mechanism and stability with dealers: docs/kappa_check.md
python analysis/run_analysis.py                         # all tests: docs/results.md and results/summary/*.csv
python analysis/make_figures.py                         # figures F4–F9 from results/summary/
python -m frey.summary                                 # F10, median volatility ratios and bootstrap CIs
```

Each run is written to a CSV file as soon as it finishes (`results/summary/sweep.csv`, `results/summary/hysteresis.csv`), and a repeated launch skips completed runs. Failed runs are recorded with the step at which they stopped, and missing replications are added by the replacement rules of the pre-registration (section 7).

Analysis:

```python
from analysis import susceptibility as sus, stats_tests as st

df = sus.load_sweep('results/summary/sweep.csv')
jc = sus.jc_table(df)                       # J_c of each replication: argmax χ(J) + parabola, edge flag
report = st.main_hypothesis_test({c: jc[jc.config == c].jc for c in ('short', 'none', 'long')})
print(report.to_markdown())                 # H0/H1, statistic, p, effect sizes with CIs, conclusion
```

## Structure

| Path | Contents | Member |
|------|----------|--------|
| `AgentBasedModel/` | model core: order book, agents, simulator | A |
| `AgentBasedModel/agents/dealer.py` | option dealer: straddle ladder and delta hedging | A |
| `AgentBasedModel/builder.py` | market assembly: 112 agents (12 of them dealers), the chartist ring, parameters | A |
| `options/` | Black–Scholes (price, delta and gamma of calls, puts and straddles) and historical volatility for the dealer | A |
| `scripts/` | smoke run, debug sweep, mechanism check, figure F3 (`make_f3.py`) | A |
| `calibration/` | calibration of the return shape to the S&P 500 (ACF of absolute returns, excess kurtosis) | B |
| `data/calibration/` | saved calibration inputs and instructions for F1–F2 | B |
| `frey/` | local Frey feedback model: λ, book gamma and the multiplier M = 1/(1 + λΓ) | B |
| `experiments/` | parameters and seeds, sweeps over J, hysteresis, pipeline pilot | C |
| `analysis/` | χ(J) and J_c, tests (Jonckheere–Terpstra, Mann–Whitney, Holm, bootstrap), figures | C |
| `results/summary/` | summary CSV files of the full runs (tracked in git) | C |
| `report/` | joint report, hypotheses, defence script, figures F3–F10 with captions | all |
| `tests/` | tests | all, each for their own modules |
| `docs/` | pre-registration, parameter table, calibration, results, debug figures, pilot | all |

Calibration results, figures F1/F2, λ and the commands to reproduce them: [`docs/calibration.md`](docs/calibration.md). Results of all tests: [`docs/results.md`](docs/results.md). Report sections: [`report/sections_B.md`](report/sections_B.md), [`report/sections_C.md`](report/sections_C.md).

Joint report material: [Hypotheses: MH, A1, A2](report/hypotheses.md).
[F10](report/figures/F10_frey.png) compares the frozen Frey prediction with ratios of median one-step
volatility at J_fix=1.0, using 30 valid runs per configuration and size. Its table, selected-run audit
and reproducibility manifest are in `results/summary/frey*`. At 480 straddles the pooled-control
interval includes one, so the evidence of lower volatility depends on the control sample. See the
[report section on F10](report/sections_B.md#f10-comparison-with-the-full-experiment).
