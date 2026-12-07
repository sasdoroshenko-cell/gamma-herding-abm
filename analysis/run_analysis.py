"""
Statistics of the full runs (task C-10; docs/prereg.md, sections 5-7, 10 and 11).

Reads results/summary/sweep.csv and results/summary/hysteresis.csv and writes docs/results.md and
results/summary/tests.csv:

1. failed runs, replaced replications and peaks at the edge of the grid (prereg, section 7);
2. the three tests of the prereg with effect sizes, 95% bootstrap CIs and the Holm correction:
   main hypothesis MH (J_c), auxiliary hypotheses A1 (sigma at J_fix) and A2 (loop area);
3. assumptions: spread and skewness of every sample, Fligner-Killeen test of equal spread;
4. secondary analysis of A1 (10-step sigma, outside the Holm family; prereg, section 10);
5. exploratory: the main test without edge peaks; sensitivity analysis over the five book sizes;
   the mechanism on the full data (price channel kappa, hedge direction, Frey multiplier).

Usage (from the repository root, with .venv active):
    python analysis/run_analysis.py
"""
import os
import platform
import sys
from datetime import date

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from analysis import stats_tests as st  # noqa: E402
from analysis import susceptibility as sus  # noqa: E402
from experiments import config as C  # noqa: E402
from experiments.pilot import git_state, md_table  # noqa: E402

SUMMARY = os.path.join(ROOT, 'results', 'summary')
ORDER = ('short', 'none', 'long')


def by_config(frame, column):
    return {c: frame[frame['config'] == c][column].to_numpy() for c in ORDER if (frame['config'] == c).any()}


def describe(samples: dict, name: str) -> list:
    d = st.describe_samples(samples)
    lines = [f'**{name}** (Fligner–Killeen test of equal spread: p = {d.attrs.get("fligner_p", float("nan")):.3g})', '',
             md_table(d.rename(columns={'sample': 'configuration', 'iqr': 'IQR', 'sd': 'SD'})), '']
    return lines


def q50_lambda(df: pd.DataFrame) -> float:
    """
    Check of lambda on the full data with Q = 50 only: median (FVS(50) - spread) / 50 in the runs without
    dealers at n0. Lower than the prereg value C.LAMBDA, which averages over Q = 10, 20, 50: the book is
    deeper away from the best quotes, so the price shift per lot falls with Q (see lambda_table).
    """
    none = df[(df['size_index'] == C.BASE_SIZE) & (df['config'] == 'none') & ~df['failed']]
    return float(((none['fvs_50'] - none['spread']) / 50).median())


def lambda_table(df: pd.DataFrame) -> pd.DataFrame:
    """
    (FVS(Q) - spread) / Q in the full-data runs without dealers at n0, by Q, at J = J_ref and over the whole
    grid: the prereg rule (mean over Q = 10, 20, 50) on the full data, and the Q = 50 median used as a check.
    """
    none = df[(df['size_index'] == C.BASE_SIZE) & (df['config'] == 'none') & ~df['failed']]
    rows = []
    for where, sel in ((f'J = J_ref = {C.J_REF:g}', none[np.abs(none['J'] - C.J_REF) < 1e-9]), ('whole J grid', none)):
        lam = {q: (sel[f'fvs_{q}'] - sel['spread']) / q for q in C.FVS_VOLUMES}
        row = {'where': where, 'runs': len(sel)}
        row.update({f'mean λ, Q = {q}': v.mean() for q, v in lam.items()})
        row['mean over Q (prereg rule)'] = float(np.mean([v.mean() for v in lam.values()]))
        row['median λ, Q = 50'] = float(lam[50].median())
        rows.append(row)
    return pd.DataFrame(rows)


def sensitivity(df: pd.DataFrame, lam: float = C.LAMBDA) -> pd.DataFrame:
    rows = []
    for s, factor in enumerate(C.SIZE_FACTORS):
        jc = sus.jc_table(df, n_reps=C.N_REPS_SENSITIVITY, size_index=s)
        g = by_config(jc, 'jc')
        rng = np.random.default_rng([C.ANALYSIS_SEED, 10, s])
        diff = st.bootstrap_ci(st.median_difference, [g['short'], g['none']], rng=rng)
        jt = st.jonckheere_terpstra([g['short'], g['none'], g['long']], rng=rng)
        runs = df[(df['size_index'] == s) & ~df['failed']]
        row = {'book / n₀': factor, 'book': int(factor * C.N0)}
        for side in ('short', 'long'):
            gamma = runs[runs['config'] == side]['dealer_gamma'].median()
            row[f'Frey M, {side}'] = 1 / (1 + lam * gamma)
        row.update({'med J_c short': np.median(g['short']), 'med J_c none': np.median(g['none']),
                    'med J_c long': np.median(g['long']),
                    'ΔJ_c = med short − med none': diff.estimate, '95% CI': f'[{diff.low:.3f}; {diff.high:.3f}]',
                    'CI low': diff.low, 'CI high': diff.high,
                    'p (JT)': jt.p_perm, 'edge peaks s/n/l': '/'.join(str(int(jc[jc.config == c]['edge'].sum())) for c in ORDER),
                    'failed runs': int(df[df['size_index'] == s]['failed'].sum())})
        rows.append(row)
    return pd.DataFrame(rows)


def mechanism(df: pd.DataFrame) -> pd.DataFrame:
    base = df[(df['size_index'] == C.BASE_SIZE) & ~df['failed']]
    rows = []
    for c in ORDER:
        g = base[base['config'] == c]
        rows.append({'configuration': c,
                     'κ at J_fix': g[np.abs(g['J'] - C.J_FIX) < 1e-9]['kappa'].median(),
                     'κ over the whole grid': g['kappa'].median(),
                     'corr(dealer flow, Δp_{t−1})': g['corr_flow_past_move'].median(),
                     'dealer share of volume': g['dealer_share'].median(),
                     'book gamma': g['dealer_gamma'].median()})
    return pd.DataFrame(rows)


def min_detectable_shift(x, y, power: float = 0.8) -> tuple:
    """
    Standard error of med(x) - med(y) by the bootstrap and the smallest shift of medians that a
    one-sided test at level alpha detects with the given power under the normal approximation:
    (z_{1-alpha} + z_{power}) * SE.
    """
    from scipy.stats import norm
    rng = np.random.default_rng([C.ANALYSIS_SEED, 30])
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    boot = [np.median(rng.choice(x, len(x))) - np.median(rng.choice(y, len(y))) for _ in range(C.N_BOOT)]
    se = float(np.std(boot, ddof=1))
    return se, (norm.ppf(1 - C.ALPHA) + norm.ppf(power)) * se


def kappa_ratios(df: pd.DataFrame, lam: float = C.LAMBDA, lam_check: float = None) -> pd.DataFrame:
    """
    kappa(short) / kappa(none) and kappa(long) / kappa(none) at n0 (ratios of medians over runs) with
    95% bootstrap CIs, at J_fix and over the whole grid, next to the Frey multiplier M predicted from
    lambda and the median book gamma: the direct check that dealers scale the chartists' price channel by M.
    """
    base = df[(df['size_index'] == C.BASE_SIZE) & ~df['failed']]
    rng = np.random.default_rng([C.ANALYSIS_SEED, 20])
    rows = []
    for where, sel in (('J = J_fix', base[np.abs(base['J'] - C.J_FIX) < 1e-9]), ('whole J grid', base)):
        k0 = sel[sel['config'] == 'none']['kappa'].to_numpy()
        for side in ('short', 'long'):
            k = sel[sel['config'] == side]['kappa'].to_numpy()
            boot = [np.median(rng.choice(k, len(k))) / np.median(rng.choice(k0, len(k0))) for _ in range(C.N_BOOT)]
            lo, hi = np.percentile(boot, [100 * (1 - C.CI_LEVEL) / 2, 100 * (1 + C.CI_LEVEL) / 2])
            gamma = base[base['config'] == side]['dealer_gamma'].median()
            rows.append({'where': where, 'configuration': side, 'runs': len(k),
                         'κ / κ(none)': np.median(k) / np.median(k0), '95% CI': f'[{lo:.2f}; {hi:.2f}]',
                         'Frey M': 1 / (1 + lam * gamma)})
            if lam_check is not None:
                rows[-1]['Frey M, λ from Q = 50 (check)'] = 1 / (1 + lam_check * gamma)
    return pd.DataFrame(rows)


def main():
    code = git_state()
    df = sus.load_sweep(os.path.join(SUMMARY, 'sweep.csv'))
    h = sus.load_hysteresis(os.path.join(SUMMARY, 'hysteresis.csv'))
    main_df = df[df['size_index'] == C.BASE_SIZE]

    # samples of the three hypotheses
    jc = sus.jc_table(df, n_reps=C.N_REPS)
    vol = sus.volatility_sample(df, C.J_FIX)
    vol10 = sus.volatility_sample(df, C.J_FIX, column=f'sigma_{C.SIGMA_HORIZON}')
    loops = sus.hysteresis_sample(h)

    reports = st.apply_holm([st.main_hypothesis_test(by_config(jc, 'jc')),
                             st.volatility_test(by_config(vol, 'sigma')),
                             st.hysteresis_test(by_config(loops, 'area'))])
    secondary = st.volatility_test(by_config(vol10, f'sigma_{C.SIGMA_HORIZON}'), horizon=C.SIGMA_HORIZON)
    no_edge = jc[~jc['edge']]
    main_no_edge = st.main_hypothesis_test(by_config(no_edge, 'jc'))
    main_no_edge.key = 'MH without edge peaks (exploratory)'

    jc_groups = by_config(jc, 'jc')
    se, mds = min_detectable_shift(jc_groups['none'], jc_groups['short'])
    table = st.results_table(reports)
    table.to_csv(os.path.join(SUMMARY, 'tests.csv'), index=False)

    lam, lam_q50 = C.LAMBDA, q50_lambda(df)
    lambdas = lambda_table(df)
    lambdas.to_csv(os.path.join(SUMMARY, 'lambda.csv'), index=False)
    sens = sensitivity(df, lam)
    sens.to_csv(os.path.join(SUMMARY, 'sensitivity.csv'), index=False)
    mech = mechanism(df)
    ratios = kappa_ratios(df, lam, lam_q50)
    ratios.to_csv(os.path.join(SUMMARY, 'kappa_ratios.csv'), index=False)

    failures = sus.failure_report(df, None)
    hyst_fail = h.groupby('config').agg(loops=('failed', 'size'), failed=('failed', 'sum')).reset_index()
    edges = jc.groupby('config').agg(replications=('edge', 'size'), edge_peaks=('edge', 'sum'),
                                     next_to_a_failed_run=('neighbour_failed', 'sum')).reset_index()

    lines = [
        '# Results of the full runs', '',
        f'Generated by `analysis/run_analysis.py` on {date.today():%d.%m.%Y}. Code: {code}. '
        f'Data: `results/summary/sweep.csv` ({len(df)} runs), `results/summary/hysteresis.csv` ({len(h)} loops), '
        f'model {df["model"].iloc[0]} (tag `config-v1`: a1 = {C.BASE.a1:g}, a2 = {C.BASE.a2:g}, '
        f'mm_min_quote = {C.BASE.mm_min_quote}, n₀ = {C.N0}, J_fix = {C.J_FIX:g}, J_ref = {C.J_REF:g}). '
        f'Machine: {platform.machine()}.', '',
        f'Tests: permutation p-values from {C.N_PERM} permutations, 95% bootstrap CIs from {C.N_BOOT} resamples, '
        f'α = {C.ALPHA}, Holm correction over the three main tests (MH, A1, A2).', '',
        '## 1. Failed runs', '',
        'J sweeps (prereg, section 7: a run with an empty order book is recorded and its point is left out of '
        'χ(J); a replication with more than 3 failed points is replaced):', '',
        md_table(failures), '',
        'Hysteresis loops (a failed loop is replaced by the next seed):', '', md_table(hyst_fail), '',
        'Peaks of χ(J) at the edge of the grid in the main experiment (J_c set to the edge, flagged):', '',
        md_table(edges), '',
        '## 2. Main tests with the Holm correction', '',
    ]
    for r in reports:
        lines += [r.to_markdown(), '']
    lines += [f'Sensitivity of the main test: bootstrap standard error of med J_c(none) − med J_c(short) '
              f'{se:.3f}; the smallest shift of medians that a one-sided test at α = {C.ALPHA} detects with 80% '
              f'power (normal approximation) is {mds:.3f}.', '',
              'Summary table (`results/summary/tests.csv`):', '', md_table(table), '',
              '## 3. Assumptions', '',
              'The observations are independent by construction: every run has its own seed, and the configurations '
              'have disjoint seed streams. The scale is ordinal. Similarity of the shapes of the distributions:', '']
    lines += describe(by_config(jc, 'jc'), 'J_c (MH)')
    lines += describe(by_config(vol, 'sigma'), f'σ at J = {C.J_FIX:g} (A1)')
    lines += describe(by_config(loops, 'area'), 'loop area A (A2)')
    lines += ['## 4. Secondary analysis of A1 (prereg, section 10; outside the Holm family)', '', secondary.to_markdown(), '',
              '## 5. Exploratory analyses (not part of the Holm family)', '',
              '### Main test without the replications whose peak lies at the edge of the grid', '',
              main_no_edge.to_markdown(), '',
              '### Sensitivity analysis over the book size', '',
              f'{C.N_REPS_SENSITIVITY} replications per configuration and size (at n₀, the first '
              f'{C.N_REPS_SENSITIVITY} valid replications of the main experiment). ΔJ_c with a bootstrap CI, '
              f'Jonckheere–Terpstra test. Frey M = 1/(1 + λ·Γ_book) with λ = {lam:.4f} (prereg rule, see '
              '"λ for the Frey multiplier" below), Γ_book the median book gamma in the runs of that size.', '',
              md_table(sens.drop(columns=['CI low', 'CI high'])), '',
              '### The mechanism in the full data (check A-10, main experiment)', '',
              'κ is the strength of the price channel in the chartist field; corr is the correlation of the dealers\' '
              'flow with the price change on the previous step (> 0 for short, < 0 for long).', '', md_table(mech), '',
              'Ratio of the price channel to none with a 95% bootstrap CI (ratio of medians over runs) and the Frey '
              f'multiplier M = 1/(1 + λΓ_book) at λ = {lam:.4f} (prereg rule) and the median book gamma at n₀; the '
              f'last column uses the Q = 50 check λ = {lam_q50:.4f} (`results/summary/kappa_ratios.csv`):', '',
              md_table(ratios), '',
              '### λ for the Frey multiplier', '',
              f'Every Frey multiplier above uses λ = {lam:.4f}, the value of the prereg rule (section 3): the mean of '
              '(FVS(Q) − spread)/Q over Q = 10, 20, 50 in 10 calibration runs without dealers at J_ref '
              '(docs/calibration.md); n₀ was computed with it. The same rule applied to the full-data runs without '
              'dealers at n₀ gives a close value, while the median with Q = 50 alone is lower, because the book is '
              'deeper away from the best quotes and the price shift per lot falls with Q '
              f'(`results/summary/lambda.csv`); with λ = {lam_q50:.4f} the multipliers would be closer to one.', '',
              md_table(lambdas), '']
    with open(os.path.join(ROOT, 'docs', 'results.md'), 'w') as f:
        f.write('\n'.join(lines))
    print('\n\n'.join(r.to_markdown() for r in reports))
    print('\n' + secondary.to_markdown())
    print('\n' + main_no_edge.to_markdown())
    print('\n' + sens.to_string(index=False))
    print('\n' + mech.to_string(index=False))
    print('\n' + ratios.to_string(index=False))
    print('\nsaved: docs/results.md, results/summary/tests.csv, sensitivity.csv, kappa_ratios.csv')


if __name__ == '__main__':
    main()
