"""F10 from the full sweep summary, using the frozen lambda and recorded book gamma.

Run from the repository root: python -m frey.summary
This summary-level diagnostic does not require or reconstruct per-step NPZ journals.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from experiments import config as C
from frey.compare import ratio_ci

ROOT = Path(__file__).resolve().parents[1]


def select_runs(frame):
    """Use the first 30 successful runs at J_fix for each size and configuration.

    A failed run at another J does not invalidate its successful J_fix observation.
    This is the volatility-sample rule, not the rule for constructing a J_c curve.
    """
    C.require_frozen()
    keys = ['config', 'size_index', 'j_index', 'rep']
    if frame.empty or frame.model.isna().any() or frame.model.nunique() != 1:
        raise ValueError('Need a nonempty summary of one model')
    if frame.model.iloc[0] != C.model_id(C.BASE):
        raise ValueError('Summary model differs from the frozen BASE')
    if frame.duplicated(keys).any():
        raise ValueError('Duplicate run keys')
    if not frame['config'].isin(C.CONFIGS).all():
        raise ValueError('Unknown configuration')
    if not frame.steps.eq(C.STEPS).all() or not frame.burn_in.eq(C.BURN_IN).all():
        raise ValueError('Unexpected run length or burn-in')
    for r in frame.itertuples():
        if r.seed != C.seed(r.config, r.size_index, r.j_index, r.rep):
            raise ValueError('Need exact full experiment seeds; debug/mismatched seeds are forbidden')
        if not 0 <= r.size_index < len(C.SIZE_FACTORS) or not 0 <= r.j_index < len(C.J_GRID):
            raise ValueError('Grid index outside the frozen experiment')
        if not np.isclose(r.J, C.J_GRID[r.j_index], rtol=0, atol=1e-12):
            raise ValueError('J does not match j_index')
        if not np.isclose(r.book, C.book_size(r.config, r.size_index, C.N0), rtol=0, atol=1e-12):
            raise ValueError('Book size differs from the frozen experiment')
    frame = frame.copy()
    frame['failed'] = frame.failed_at.notna() & frame.failed_at.ne('')
    point = frame.loc[frame.j_index == C.j_index(C.J_FIX)]
    selected = []
    for size in range(len(C.SIZE_FACTORS)):
        for side in C.CONFIGS:
            group = point.loc[(point['config'] == side) & (point.size_index == size) & ~point.failed]
            group = group.sort_values('rep').head(C.N_REPS_SENSITIVITY)
            if len(group) < C.N_REPS_SENSITIVITY:
                raise ValueError(f'{side}, size {size}: fewer than {C.N_REPS_SENSITIVITY} valid J_fix runs')
            if not np.isfinite(group[['sigma', 'dealer_gamma']].to_numpy(float)).all() or (group.sigma <= 0).any():
                raise ValueError('Invalid sigma/gamma in a successful selected run; no silent dropping')
            if side == 'none' and not np.allclose(group.dealer_gamma, 0):
                raise ValueError('Nonzero gamma in none configuration')
            if side == 'short' and (group.dealer_gamma >= 0).any():
                raise ValueError('Nonnegative short book gamma')
            if side == 'long' and (group.dealer_gamma <= 0).any():
                raise ValueError('Nonpositive long book gamma')
            selected.append(group)
    return pd.concat(selected, ignore_index=True), frame.loc[frame.failed].copy()


def summarize(frame, n_boot=C.N_BOOT):
    selected, failures = select_runs(frame)
    rows = []
    for size, factor in enumerate(C.SIZE_FACTORS):
        group = selected.loc[selected.size_index == size]
        baseline = group.loc[group['config'] == 'none']
        for side in ('short', 'long'):
            runs = group.loc[group['config'] == side]
            # Separate streams for each interval; no pairing of unrelated seeds.
            rng = np.random.default_rng([C.ANALYSIS_SEED, 40, size, C.CONFIG_INDEX[side]])
            ratio, lo, hi = ratio_ci(runs.sigma, baseline.sigma, rng, n_boot=n_boot)
            gamma = float(runs.dealer_gamma.median())
            invalid = int((1 + C.LAMBDA * runs.dealer_gamma <= 0).sum())
            prediction = np.nan if invalid else 1 / (1 + C.LAMBDA * gamma)
            group_failures = failures.loc[(failures.size_index == size) & (failures['config'] == side)]
            rows.append(dict(size_index=size,book_factor=factor,book=factor*C.N0,config=side,
                             J_fix=C.J_FIX,n_runs=len(runs),n_none=len(baseline),lambda_fvs=C.LAMBDA,
                             gamma_median=gamma,sigma_median=float(runs.sigma.median()),
                             sigma_none_median=float(baseline.sigma.median()),frey_M=prediction,
                             observed_ratio=ratio,ci_low=lo,ci_high=hi,
                             prediction_in_observed_ci=bool(lo <= prediction <= hi),
                             no_change_in_observed_ci=bool(lo <= 1 <= hi),
                             invalid_prediction_runs=invalid,failed_runs_all_J=len(group_failures),
                             failed_runs_at_J_fix=int(group_failures.j_index.eq(C.j_index(C.J_FIX)).sum())))
    return pd.DataFrame(rows), selected, failures


def plot_f10(result, path):
    os.environ.setdefault('MPLCONFIGDIR', str(ROOT/'.local-cache/matplotlib'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from analysis.make_figures import COLORS, style
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.8), sharey=True)
    x = np.arange(len(C.SIZE_FACTORS))
    for ax, side in zip(axes, ('short', 'long')):
        g = result.loc[result['config'] == side].sort_values('size_index')
        ax.errorbar(x-.05, g.observed_ratio,
                    yerr=[g.observed_ratio-g.ci_low, g.ci_high-g.observed_ratio],
                    fmt='o', color=COLORS[side], ms=5, capsize=4, lw=1.5,
                    label='Observed ratio, 95% bootstrap CI', zorder=3)
        ax.plot(x+.05, g.frey_M, 'D--', color='#222222', ms=4, lw=1.3,
                label='Frey M from median book gamma', zorder=3)
        ax.axhline(1, color='#777777', lw=1, ls=':', label='No volatility change')
        labels = [f'{f:g}×\n{f*C.N0:g}' for f in C.SIZE_FACTORS]
        ax.set_xticks(x, labels)
        ax.set_xlabel('Book / n₀\nTotal straddles below each factor', fontsize=10)
        ax.set_title(f'{side} gamma relative to none', fontsize=12)
        style(ax)
        ax.grid(False, axis='x')
    axes[0].set_ylabel('Volatility ratio / Frey multiplier', fontsize=11)
    axes[0].legend(loc='upper left', fontsize=8, frameon=False)
    fig.suptitle(f'F10: local Frey prediction vs observed volatility at J = {C.J_FIX:g}', fontsize=14)
    fig.text(.5, .012,
             f'λ = {C.LAMBDA:.4f} (fixed)   |   {C.N_REPS_SENSITIVITY} runs per group   |   '
             'Pointwise intervals; exploratory comparison', ha='center', fontsize=9, color='#52514e')
    fig.tight_layout(rect=(0, .05, 1, .95))
    fig.savefig(path, dpi=200)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--summary', type=Path, default=ROOT/'results/summary/sweep.csv')
    parser.add_argument('--out', type=Path, default=ROOT/'results/summary')
    parser.add_argument('--figure', type=Path, default=ROOT/'report/figures/F10_frey.png')
    args = parser.parse_args()
    raw = pd.read_csv(args.summary)
    result, selected, failures = summarize(raw)
    args.out.mkdir(parents=True, exist_ok=True)
    args.figure.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.out/'frey.csv', index=False)
    columns = ['config','size_index','j_index','rep','seed','J','book','sigma','dealer_gamma']
    selected[columns].to_csv(args.out/'frey_runs.csv', index=False)
    failures.to_csv(args.out/'frey_failed_runs.csv', index=False)
    manifest = dict(summary_sha256=hashlib.sha256(args.summary.read_bytes()).hexdigest(),
                    model=C.model_id(C.BASE),lambda_fvs=C.LAMBDA,J_fix=C.J_FIX,n0=C.N0,
                    n_reps=C.N_REPS_SENSITIVITY,n_boot=C.N_BOOT,ci_level=C.CI_LEVEL,
                    seed_rule='SeedSequence([ANALYSIS_SEED, 40, size_index, CONFIG_INDEX[side]])',
                    analysis_seed=C.ANALYSIS_SEED,source_rows=len(raw),selected_rows=len(selected),
                    failed_rows=len(failures),numpy=np.__version__,pandas=pd.__version__,
                    estimand='median(sigma_side) / median(sigma_none) at J_fix',
                    prediction='1 / (1 + LAMBDA * median(dealer_gamma)) on the same selected J_fix rows',
                    gamma_definition='Signed total book gamma, averaged within each run by run_summary',
                    uncertainty='Independent percentile bootstrap over runs; pointwise 95% CI for observed ratio only',
                    selection='First 30 valid runs in replication order per size/config; base size also 30, not 60',
                    limitation='Conditional plug-in diagnostic; not mean over steps of M; lambda/gamma uncertainty not included')
    (args.out/'frey_manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    plot_f10(result, args.figure)
    if args.figure.parent.resolve() == (ROOT/'report/figures').resolve():
        from analysis.make_figures import CAPTIONS, write_captions
        existing = [name for name in CAPTIONS if (args.figure.parent/name).exists()]
        write_captions(str(args.figure.parent), existing, C.J_FIX, C.N_REPS)
    print(result[['book_factor','config','gamma_median','frey_M','observed_ratio','ci_low','ci_high']].to_string(index=False))
    print(f'Figure: {args.figure}\nSummary tables: {args.out}')


if __name__ == '__main__':
    main()
