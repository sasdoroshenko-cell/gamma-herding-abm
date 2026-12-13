"""
Power of the main hypothesis, checked without dealers before the full runs.

The dealers act on herding only through the price. By the Frey model they multiply the price
response to the flow of the other agents by M = 1 / (1 + lambda * Gamma_book), so the chartists see
price trends M times larger. Here this is emulated without dealers by multiplying the weight a2 of
the price term in the chartists' field by M: 1.25 for 'short' (lambda |Gamma| = 0.2, the book-size
rule of the prereg), 1 for 'none', 1 / 1.2 for 'long'.

For every setting (a1, a2) the script runs the full J grid of the prereg with n replications per
arm, computes J_c exactly as analysis/ does, runs the Jonckheere-Terpstra test of the main
hypothesis and estimates the power by resampling the observed J_c. It also reports the strength
of the price channel kappa (experiments/measures.py) near the transition.

No dealer is simulated, so this is not a look at the outcome of the experiment. The emulation
assumes that the dealers' effect on the chartists is fully described by M; the mechanism check of
the prereg (section 6) has to confirm this on runs with dealers: kappa(short) > kappa(none) > kappa(long).

Usage (from the repository root, with .venv active):
    python experiments/power_check.py                         # the settings below, ~5 min each on 18 cores
    python experiments/power_check.py --settings 0.5:30 --reps 30
Output: results/power/ (tables, not in git) and docs/power.md
"""
import argparse
import os
import platform
import sys
import time
from datetime import date

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from analysis import stats_tests as st  # noqa: E402
from analysis import susceptibility as sus  # noqa: E402
from experiments import config as C  # noqa: E402
from experiments import run_sweep as rs  # noqa: E402
from experiments.pilot import git_state, md_table  # noqa: E402

OUT = os.path.join(ROOT, 'results', 'power')
ARMS = {'short': 1.25, 'none': 1.0, 'long': 1 / 1.2}    # Frey multiplier M at lambda |Gamma| = 0.2
SETTINGS = ((0.6, 1.0), (0.6, 10.0), (0.6, 30.0), (0.5, 30.0))
POWER_SEED_OFFSET = 50_000_000   # own seed stream; the same seeds for every setting (common random numbers)


def tasks_for(a1, a2, arm, n_reps):
    overrides = rs.format_overrides({'a1': a1, 'a2': a2 * ARMS[arm]})
    return [rs.Task(config='none', size_index=C.BASE_SIZE, j_index=j, rep=rep, J=C.J_GRID[j], book=0.0,
                    steps=C.STEPS, burn_in=C.BURN_IN,
                    seed=POWER_SEED_OFFSET + 1_000_000 * C.CONFIG_INDEX[arm] + 100 * j + rep, overrides=overrides)
            for j in range(len(C.J_GRID)) for rep in range(n_reps)]


def path_for(a1, a2, arm):
    return os.path.join(OUT, f'a1_{a1:g}_a2_{a2:g}_{arm}.csv')


def resampled_power(jc: dict, n: int, draws: int = 1000, seed: int = 0, arms=tuple(ARMS)) -> tuple:
    """
    Share of resampled designs (n per arm, drawn from the observed J_c) where JT rejects at alpha and
    alpha / 3. `arms` names the emulated sample used for short, none and long: ('short', 'none', 'none')
    is the scenario in which only short gamma acts and long gamma leaves the price channel as it is.
    """
    rng = np.random.default_rng([C.ANALYSIS_SEED, seed, n])
    p = np.array([st.jonckheere_terpstra([rng.choice(jc[a], n) for a in arms], n_perm=1).p_asymptotic
                  for _ in range(draws)])
    return float(np.mean(p <= C.ALPHA)), float(np.mean(p <= C.ALPHA / 3))


def analyse(a1, a2, n_reps):
    frames = {arm: sus.load_sweep(path_for(a1, a2, arm)) for arm in ARMS}
    jc_tables = {arm: sus.jc_table(df, n_reps=n_reps) for arm, df in frames.items()}
    jc = {arm: t['jc'].to_numpy() for arm, t in jc_tables.items()}
    report = st.main_hypothesis_test(jc)
    none = frames['none'][~frames['none']['failed']]
    near = none[np.abs(none['J'] - np.median(jc['none'])) <= 0.2 + 1e-9]
    row = {
        'a1': a1, 'a2': a2,
        'κ (none, near the transition)': near['kappa'].median(),
        'σ per step (none)': none['sigma'].median(),
        'med J_c short': np.median(jc['short']), 'med J_c none': np.median(jc['none']),
        'med J_c long': np.median(jc['long']), 'SD J_c none': np.std(jc['none'], ddof=1),
        'edge peaks': '/'.join(str(int(jc_tables[a]['edge'].sum())) for a in ARMS),
        'failed runs': int(sum(f['failed'].sum() for f in frames.values())),
        'p (JT)': report.p_value,
    }
    for n in sorted({30, n_reps}):     # 30: the replications of the prereg; n_reps: as run here
        a, h = resampled_power(jc, n)
        row[f'power, n={n}'] = f'{a:.2f} / {h:.2f}'
    a, h = resampled_power(jc, n_reps, arms=('short', 'none', 'none'))
    row[f'power, short only, n={n_reps}'] = f'{a:.2f} / {h:.2f}'
    return row, report


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--settings', nargs='+', help='a1:a2 pairs, e.g. 0.5:30')
    parser.add_argument('--reps', type=int, default=C.N_REPS)
    parser.add_argument('--workers', type=int, default=os.cpu_count())
    parser.add_argument('--analyse-only', action='store_true', help='no new runs: analyse the tables in results/power')
    args = parser.parse_args()
    if not 1 <= args.reps <= 100:
        parser.error('--reps must be 1..100: the seed is offset + 100 * point + replication')
    settings = [tuple(map(float, s.split(':'))) for s in args.settings] if args.settings else list(SETTINGS)
    code = git_state()
    os.makedirs(OUT, exist_ok=True)

    runs_code_path = os.path.join(OUT, 'runs_code.txt')   # code state of the runs, kept for --analyse-only
    t0 = time.perf_counter()
    if not args.analyse_only:
        for a1, a2 in settings:
            for arm in ARMS:
                print(f'a1 = {a1:g}, a2 = {a2:g}, {arm}')
                rs.run_tasks(tasks_for(a1, a2, arm, args.reps), path_for(a1, a2, arm), args.workers)
        with open(runs_code_path, 'w') as f:
            f.write(code)
    wall = time.perf_counter() - t0
    runs_code = open(runs_code_path).read().strip() if os.path.exists(runs_code_path) else 'not recorded'

    rows, reports = [], []
    for a1, a2 in settings:
        row, report = analyse(a1, a2, args.reps)
        rows.append(row)
        reports.append((a1, a2, report))
    table = pd.DataFrame(rows)
    table.to_csv(os.path.join(OUT, 'power.csv'), index=False)
    print(table.to_string(index=False))
    write_doc(table, reports, args.reps, code, wall, runs_code)
    print('saved: docs/power.md, results/power/')


def write_doc(table, reports, n_reps, code, wall, runs_code=''):
    lines = [
        '# Power of the main hypothesis: a check without dealers', '',
        f'Created by `experiments/power_check.py` on {date.today():%d.%m.%Y}. Analysis code: {code}; '
        f'runs code: {runs_code or code}. '
        f'Machine: {platform.machine()}, {os.cpu_count()} cores; computation {wall / 60:.0f} min.', '',
        '## Method', '',
        'Dealers affect herding only through the price. By the Frey model they multiply the price response to '
        'the flow of the other agents by M = 1/(1 + λΓ_book), so the chartists see the trend M times stronger. '
        'This is emulated without dealers: the weight a2 of the price term in the chartist field is multiplied by '
        'M: 1.25 for short (λ|Γ| = 0.2, the book-size rule of the prereg), 1 for none, 1/1.2 for long.', '',
        f'For every pair (a1, a2): the full J grid of the prereg (0–2, step 0.1), {n_reps} replications per '
        f'"configuration", {C.STEPS} steps, burn-in {C.BURN_IN}; J_c and the Jonckheere–Terpstra test with the '
        'same code as the main analysis (`analysis/`). Seeds come from a separate stream, the same for all pairs '
        '(a1, a2).', '',
        'Power is estimated by resampling the observed J_c (1000 samples of n per configuration, asymptotic p). '
        'This estimate is optimistic: it takes the observed effect as the true one. The two values separated by '
        f'"/" are the shares of rejections at α = {C.ALPHA} and at α/3 = {C.ALPHA / 3:.4f} (the worst case of the '
        'Holm correction for three hypotheses). Power at n = 30 comes from resamples of 30 out of all computed '
        'replications. An estimate from a single sample is noisy: with 30 replications on another set of seeds '
        f'it differed several-fold, so it is computed from {n_reps} replications.', '',
        'κ is the strength of the price channel: (a2/v1) × the slope of the regression of the log return on the '
        'chartist magnetisation, the median over the none runs within ±0.2 of the median J_c. The price term of '
        'the field contains κ·m, so it acts as an addition to the global coupling a1.', '',
        'No run here has a dealer, so this is not a look at the outcome of the experiment. The emulation assumes '
        'that the dealers\' effect on the chartists is fully described by M; on runs with dealers this is checked '
        'by the mechanism check: κ(short) > κ(none) > κ(long).', '',
        'The column "short only" is the scenario in which short gamma acts as the Frey model predicts and long '
        'gamma leaves the price channel unchanged: the long sample is taken from none. This is how the dealers '
        'behave in the debug runs with dealers (mechanism check, `experiments/kappa_check.py`); this column is '
        'the realistic estimate, the columns "n = …" the optimistic one.', '',
        '## Results', '', md_table(table), '',
    ]
    for a1, a2, r in reports:
        lines += [f'### a1 = {a1:g}, a2 = {a2:g}', '', r.to_markdown(), '']
    with open(os.path.join(ROOT, 'docs', 'power.md'), 'w') as f:
        f.write('\n'.join(lines))


if __name__ == '__main__':
    main()
