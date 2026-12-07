# Figures of the results: captions and scripts

All figures are regenerated with one command, `python analysis/make_figures.py`, from the summary tables of the full runs (tag `config-v1`).

| Figure | Caption | Function in analysis/make_figures.py | Data |
|---|---|---|---|
| `F4_chi.png` | Susceptibility χ(J) = N_ch·Var(\|m\|) in the main experiment (book n₀ = 240 straddles, 60 replications per configuration): lines are means over replications, the grey band is the 10–90% quantile range over the replications without dealers (none). short: short dealer gamma; none: empty book; long: long gamma. | `plot_curves` | `results/summary/sweep.csv` |
| `F5_m.png` | Mean \|m\| after burn-in as a function of J, main experiment; lines are means over 60 replications, the grey band is the 10–90% quantile range without dealers (none). | `plot_curves` | `results/summary/sweep.csv` |
| `F6_jc.png` | J_c of every replication (argmax χ(J) refined by a parabola), main experiment, 60 replications per configuration; the box shows the median and quartiles; hollow markers are peaks at the edge of the grid (J_c set to the edge). | `plot_jc` | `results/summary/sweep.csv` |
| `F7_sigma.png` | σ of log returns at J_fix = 1.0, main experiment, 60 runs per configuration: left, one-step returns (hypothesis A1); right, non-overlapping 10-step returns (secondary analysis, prereg section 10); log scale. | `plot_samples` | `results/summary/sweep.csv` |
| `F8_hysteresis.png` | Hysteresis loops: mean \|m\| per level with J increasing (solid line) and decreasing (dashed), averaged over 60 loops per configuration; 200 steps per level, the first 50 discarded; the shading is the loop area. Descriptive for long (hypothesis A2 compares short with none). | `plot_hysteresis_panels` | `results/summary/hysteresis.csv` |
| `F9_sensitivity.png` | Sensitivity analysis: ΔJ_c = med J_c(short) − med J_c(none) with a 95% bootstrap CI for five sizes of the dealers' book (30 replications per configuration and size); below the axis, the book size in straddles and the Frey multiplier M = 1/(1 + λΓ_book) for short with λ = 0.0018 (prereg rule). Negative values are in the direction of the main hypothesis (MH). | `plot_sensitivity` | `results/summary/sweep.csv` |
