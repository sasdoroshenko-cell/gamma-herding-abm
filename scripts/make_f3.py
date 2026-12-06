"""
Figure F3: the hedging mechanism on the full data of the main experiment (book n0, 60 replications).

    python scripts/make_f3.py            # results/summary/sweep.csv -> report/figures/F3_mechanism.png

(a) direction of the hedge: correlation of the dealers' signed market-order volume at step t with the
    price change from t-1 to t, per run (prereg, section 6: > 0 for short, < 0 for long);
(b) strength of the price channel kappa = (a2/v1) * slope of the log return on the chartist
    magnetisation (experiments/measures.py), the only route by which dealers reach herding;
(c) dealers' share of the executed aggressive volume.

Lines are medians over replications at each grid point of J, bands the interquartile range (in (b)
only for 'none', as in F4); the dotted line marks J_fix. Failed runs are left out.
Colours, markers and axis style are those of analysis/make_figures.py.
"""
import argparse
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from analysis.make_figures import COLORS, MARKERS, LABELS, INK_2, style  # noqa: E402
from experiments import config as C  # noqa: E402

PANELS = [
    ('corr_flow_past_move', ('short', 'long'), ('short', 'long'),
     '(a) Direction of the hedge', 'corr(dealer flow at t, price change t−1 → t)'),
    ('kappa', ('short', 'none', 'long'), ('none',),
     '(b) Strength of the price channel', 'κ = (a2/v1) · slope of log return on m'),
    ('dealer_share', ('short', 'long'), ('short', 'long'),
     '(c) Dealers in the order flow', 'share of executed aggressive volume'),
]


def load_main(path):
    df = pd.read_csv(path)
    main = df[(df.size_index == C.BASE_SIZE) & df.failed_at.isna() & (df.rep < C.N_REPS)]
    return main.assign(J=main.J.round(2))


def draw(df, out):
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.6))
    for ax, (col, configs, band, title, ylabel) in zip(axes, PANELS):
        style(ax)
        for cfg in configs:
            g = df[df.config == cfg].groupby('J')[col]
            med, q1, q3 = g.median(), g.quantile(0.25), g.quantile(0.75)
            if cfg in band:
                ax.fill_between(med.index, q1, q3, color=COLORS[cfg], alpha=0.15, lw=0)
            ax.plot(med.index, med.values, color=COLORS[cfg], marker=MARKERS[cfg], ms=3.5, lw=1.4,
                    label=LABELS[cfg])
        ax.axvline(C.J_FIX, color=INK_2, lw=0.8, ls=':')
        if col == 'corr_flow_past_move':
            ax.axhline(0, color=INK_2, lw=0.8)
        ax.set_title(title, fontsize=10, loc='left')
        ax.set_xlabel('local coupling J')
        ax.set_ylabel(ylabel, fontsize=9)
    axes[1].legend(fontsize=8, frameon=False, loc='best')
    fig.tight_layout()
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    fig.savefig(out, dpi=200)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('--sweep', default=os.path.join(ROOT, 'results', 'summary', 'sweep.csv'))
    parser.add_argument('--out', default=os.path.join(ROOT, 'report', 'figures', 'F3_mechanism.png'))
    args = parser.parse_args()
    df = load_main(args.sweep)
    draw(df, args.out)
    summary = df.groupby('config')[['corr_flow_past_move', 'kappa', 'dealer_share']].median()
    print(f'{len(df)} runs; medians over the whole grid:\n{summary.round(4)}')
    print(f'kappa at J_fix = {C.J_FIX}:\n{df[df.J == C.J_FIX].groupby("config").kappa.median().round(4)}')
    print(f'written {args.out}')


if __name__ == '__main__':
    main()
