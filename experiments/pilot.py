"""
Pilot of the whole pipeline on a small scale (task C-8; milestone M4): runs -> summary tables ->
J_c -> tests -> figures, plus the time per run and the plan of the full computation.

Not a result: the model is not calibrated yet, the book size is the provisional n0, there are few
replications and a coarse grid, and the seeds come from the debug stream (config.DEBUG_SEED_OFFSET),
so none of these runs coincides with a run of the full experiment.

Usage (from the repository root, with .venv active):
    python experiments/pilot.py                  # about two minutes on 8+ cores
    python experiments/pilot.py --reps 3 --hyst-reps 2

Output: results/pilot/ (tables and figures, not in git), docs/pilot.md and docs/pilot.png (in git).
"""
import argparse
import os
import platform
import shutil
import subprocess
import sys
import time
from datetime import date

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from analysis import make_figures as mf  # noqa: E402
from analysis import stats_tests as st  # noqa: E402
from analysis import susceptibility as sus  # noqa: E402
from experiments import config as C  # noqa: E402
from experiments import run_hysteresis as rh  # noqa: E402
from experiments import run_sweep as rs  # noqa: E402

OUT = os.path.join(ROOT, 'results', 'pilot')
PROBE_J = (5, 10, 15)       # grid points of the book-size probe: J = 0.5, 1.0, 1.5


def md_table(df: pd.DataFrame, floatfmt='{:.3g}') -> str:
    def fmt(v):
        if isinstance(v, (float, np.floating)):
            return floatfmt.format(v)
        return str(v)
    head = '| ' + ' | '.join(map(str, df.columns)) + ' |'
    sep = '|' + '|'.join('---' for _ in df.columns) + '|'
    rows = ['| ' + ' | '.join(fmt(v) for v in row) + ' |' for row in df.itertuples(index=False)]
    return '\n'.join([head, sep] + rows)


def git_state() -> str:
    try:
        head = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=ROOT, capture_output=True,
                              text=True, check=True).stdout.strip()
        dirty = subprocess.run(['git', 'status', '--porcelain'], cwd=ROOT, capture_output=True,
                               text=True, check=True).stdout.strip()
        return head + (' + uncommitted changes' if dirty else '')
    except Exception:
        return 'no git'


def timed(fn, *args, **kwargs):
    t0 = time.perf_counter()
    out = fn(*args, **kwargs)
    return out, time.perf_counter() - t0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--reps', type=int, default=6, help='replications per configuration in the sweep')
    parser.add_argument('--grid-step', type=float, default=0.2)
    parser.add_argument('--hyst-reps', type=int, default=3)
    parser.add_argument('--probe-reps', type=int, default=2, help='replications of the book-size probe')
    parser.add_argument('--book', type=float, default=C.N0_PROVISIONAL, help='provisional n0')
    parser.add_argument('--workers', type=int, default=os.cpu_count())
    args = parser.parse_args()
    code = git_state()   # state of the code when the pilot starts, before it writes its own files
    shutil.rmtree(OUT, ignore_errors=True)   # the pilot always starts from scratch: its tables are not kept
    os.makedirs(OUT, exist_ok=True)
    grid = list(range(0, len(C.J_GRID), round(args.grid_step / C.J_STEP)))
    n0 = args.book

    # 1. sweep at the base book size
    print('1. J sweep')
    sweep_path = os.path.join(OUT, 'sweep.csv')
    _, sweep_wall = timed(rs.sweep, list(C.CONFIGS), [C.BASE_SIZE], grid, args.reps, n0, sweep_path,
                          args.workers, debug=True)
    # 2. hysteresis with the full protocol of the prereg (21 levels up and down, 8900 steps)
    print('2. Hysteresis')
    hyst_path = os.path.join(OUT, 'hysteresis.csv')
    _, hyst_wall = timed(rh.hysteresis, list(C.CONFIGS), args.hyst_reps, n0, hyst_path, args.workers, debug=True)
    # 3. book-size probe: does the market survive 4 * n0, and how long does a run take
    print('3. Book-size probe')
    probe_path = os.path.join(OUT, 'probe_sizes.csv')
    probe_tasks = [rs.make_task(c, s, j, r, n0, debug=True) for c in ('short', 'long')
                   for s in range(len(C.SIZE_FACTORS)) for j in PROBE_J for r in range(args.probe_reps)]
    _, probe_wall = timed(rs.run_tasks, probe_tasks, probe_path, args.workers)

    # 4. analysis
    print('4. Analysis')
    t_analysis = time.perf_counter()
    df = sus.load_sweep(sweep_path)
    js = [C.J_GRID[j] for j in grid]
    jc = sus.jc_table(df, n_reps=args.reps, grid=js)
    failures = sus.failure_report(df, jc, n_grid=len(grid))
    j_fix = sus.protocol_point(df[df['config'] == 'none'], 'fix')
    j_ref = sus.protocol_point(df[df['config'] == 'none'], 'ref')
    vol = sus.volatility_sample(df, j_fix, n_reps=args.reps) if not np.isnan(j_fix) else None
    h = sus.load_hysteresis(hyst_path)
    hs = sus.hysteresis_sample(h, n_reps=args.hyst_reps)

    reports = [st.main_hypothesis_test({c: jc[jc['config'] == c]['jc'] for c in C.CONFIGS})]
    if vol is not None:
        reports.append(st.volatility_test({c: vol[vol['config'] == c]['sigma'] for c in C.CONFIGS}))
    reports.append(st.hysteresis_test({c: hs[hs['config'] == c]['area'] for c in ('short', 'none')}))
    st.apply_holm(reports)
    st.results_table(reports).to_csv(os.path.join(OUT, 'tests.csv'), index=False)
    jc.to_csv(os.path.join(OUT, 'jc.csv'), index=False)
    analysis_wall = time.perf_counter() - t_analysis

    # 5. figures
    written = mf.make_all(OUT, OUT, None if np.isnan(j_fix) else j_fix, n_reps=args.reps)
    overview(df, jc, h, hs, os.path.join(ROOT, 'docs', 'pilot.png'), args)

    # 6. timing and the plan of the full computation
    probe = pd.read_csv(probe_path)
    sweep_cpu = df['runtime_s'].sum()
    speedup = sweep_cpu / sweep_wall
    per_run = df.groupby('config')['runtime_s'].mean()
    per_size = probe.groupby('size_index')['runtime_s'].mean()
    per_loop = h['runtime_s'].mean()
    n_main = len(C.CONFIGS) * len(C.J_GRID) * C.N_REPS
    cpu_main = len(C.J_GRID) * C.N_REPS * per_run.sum()
    cpu_sens = sum(len(C.J_GRID) * C.N_REPS_SENSITIVITY * (2 * per_size[s] + per_run['none'])
                   for s in range(len(C.SIZE_FACTORS)) if s != C.BASE_SIZE)
    cpu_hyst = len(C.CONFIGS) * C.N_REPS * per_loop
    reserve = 1.05   # replacement runs (prereg, section 7)
    plan = pd.DataFrame([
        ('main (MH and A1)', n_main, cpu_main),
        ('sensitivity, 4 extra sizes', 4 * len(C.CONFIGS) * len(C.J_GRID) * C.N_REPS_SENSITIVITY, cpu_sens),
        ('hysteresis (A2)', len(C.CONFIGS) * C.N_REPS, cpu_hyst),
    ], columns=['experiment', 'runs', 'cpu_s'])
    plan['CPU, h'] = plan['cpu_s'] * reserve / 3600
    plan[f'on this machine, h ({args.workers} processes)'] = plan['cpu_s'] * reserve / speedup / 3600
    plan = plan.drop(columns='cpu_s')
    total_wall = plan.iloc[:, -1].sum()

    probe_fail = probe.assign(failed=probe['failed_at'].notna()).groupby(['config', 'size_index']).agg(
        runs=('failed', 'size'), failed=('failed', 'sum'), time_s=('runtime_s', 'mean'),
        dealer_share=('dealer_share', 'mean'), book_gamma=('dealer_gamma', 'mean')).reset_index()
    probe_fail.insert(2, 'book', [C.SIZE_FACTORS[s] * n0 for s in probe_fail['size_index']])

    write_doc(args, code, grid, n0, df, h, probe, sweep_wall, hyst_wall, probe_wall, analysis_wall, speedup, per_run,
              per_loop, plan, total_wall, failures, probe_fail, j_fix, j_ref, reports, written)
    print(f"\ndone: docs/pilot.md, docs/pilot.png, results/pilot/ ({', '.join(written)})")
    print(f"full computation on this machine: ~{total_wall:.1f} h")


def overview(df, jc, h, hs, path, args):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 2, figsize=(11, 8))
    mf.plot_curves(ax[0, 0], df, jc, 'chi', ylabel='χ(J) = N_ch · Var(|m|)')
    mf.plot_curves(ax[0, 1], df, jc, 'mean_abs_m', ylabel='mean |m| after burn-in')
    mf.plot_jc(ax[1, 0], jc)
    mf.plot_hysteresis(ax[1, 1], h, hs, configs=('short', 'none'))
    fig.suptitle(f'Pipeline pilot (not a result): {args.reps} replications, grid step {args.grid_step}, '
                 f'book {args.book:g} (provisional), model not calibrated', fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def write_doc(args, code, grid, n0, df, h, probe, sweep_wall, hyst_wall, probe_wall, analysis_wall, speedup, per_run,
              per_loop, plan, total_wall, failures, probe_fail, j_fix, j_ref, reports, written):
    timing = pd.DataFrame([
        ('J sweep', len(df), f"{df['runtime_s'].mean():.2f}", f'{sweep_wall:.0f}'),
        ('hysteresis (8900 steps)', len(h), f'{per_loop:.1f}', f'{hyst_wall:.0f}'),
        ('book-size probe', len(probe), f"{probe['runtime_s'].mean():.2f}", f'{probe_wall:.0f}'),
        ('analysis: J_c, tests (10 000 permutations and bootstrap resamples)', '—', '—', f'{analysis_wall:.0f}'),
    ], columns=['stage', 'runs', 's per run (1 process)', 'total, s'])
    per_config = pd.DataFrame({'configuration': per_run.index, 's per run of 1500 steps': per_run.values})
    lines = [
        '# Pipeline pilot (task C-8, milestone M4)', '',
        f'Created by `experiments/pilot.py` on {date.today():%d.%m.%Y}. Code: {code}. '
        f'Machine: {platform.machine()}, {os.cpu_count()} cores, Python {platform.python_version()}.', '',
        '**This is not a result.** The model is not calibrated yet, the book size is provisional '
        f'(n₀ = {n0:g}), there are few replications, the grid is coarse and the seeds come from the debug stream '
        '(they coincide with no run of the full experiment). The aim is to check that the pipeline runs end to '
        'end and to learn how long the full computation will take. These numbers do not go into the report.', '',
        '## What was run', '',
        f'1. J sweep: 3 configurations × {len(grid)} grid points (step {args.grid_step}) × {args.reps} '
        f'replications, {C.STEPS} steps, burn-in {C.BURN_IN}; summaries written with resume.',
        f'2. Hysteresis by the protocol of the prereg: 3 configurations × {args.hyst_reps} replications, 21 levels up '
        f'and 21 down of {C.HYST_STEP} steps each, burn-in {C.HYST_BURN_IN}.',
        f'3. Book-size probe: short and long, n ∈ {{0.25; 0.5; 1; 2; 4}}·n₀, J ∈ {{0.5; 1.0; 1.5}}, '
        f'{args.probe_reps} replications.',
        '4. Analysis: χ(J) and J_c (parabola through three points, edge flag), the rules for replacing failed '
        'runs, J_fix and J_ref by the rules of the prereg, three tests with effect sizes, bootstrap CIs and the '
        'Holm correction.',
        f"5. Figures: {', '.join(written)} in `results/pilot/`, overview in `docs/pilot.png`.", '',
        '## Time', '', md_table(timing), '', md_table(per_config, '{:.2f}'), '',
        f'Parallel speed-up of the sweep: {speedup:.1f}× with {args.workers} processes '
        '(sum of run times / wall-clock time).', '',
        '## Plan of the full computation', '',
        f'Main experiment: 3 × 21 × {C.N_REPS} = {len(C.CONFIGS) * len(C.J_GRID) * C.N_REPS} runs (A1 takes σ '
        f'from the same runs at J_fix). Sensitivity: 4 more book sizes × 3 × 21 × {C.N_REPS_SENSITIVITY} (at the '
        f'base size, the first {C.N_REPS_SENSITIVITY} replications of the main experiment). '
        f'Hysteresis: 3 × {C.N_REPS} long runs. A reserve of 5% for replacing failed runs.', '',
        md_table(plan, '{:.2f}'), '',
        f'In total about {total_wall:.1f} h on this machine. Order: the main experiment and hysteresis right after '
        '`config-v1`, then the sensitivity analysis; if time is short, `--configs` splits the computation between '
        'laptops (the seeds are deterministic, the CSV files are merged).', '',
        '## Failed runs', '', md_table(failures), '',
        'Book-size probe (does the market survive a large dealers\' book):', '', md_table(probe_fail), '',
        '## The pipeline on the pilot data', '',
        f'J_fix by the rule of the prereg (the smallest grid point where mean |m| without dealers ≥ 0.8): {j_fix:g}; '
        f'J_ref (amendment 1: the largest grid point left of the χ peak where χ is at most half its maximum): '
        f'{j_ref:g}. Computed on the uncalibrated model and a coarse grid; the final values come after '
        'calibration.', '',
    ]
    for r in reports:
        lines += [r.to_markdown(), '']
    lines += ['With such a small sample the conclusions of the tests mean nothing: this only checks that every '
              'step of the pipeline works and produces a report in the required form.', '',
              '![Pilot](pilot.png)', '']
    with open(os.path.join(ROOT, 'docs', 'pilot.md'), 'w') as f:
        f.write('\n'.join(lines))


if __name__ == '__main__':
    main()
