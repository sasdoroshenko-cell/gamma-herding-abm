"""
Statistics of the full runs (task C-10; docs/prereg.md, sections 5-7, 10 and 11).

Reads results/summary/sweep.csv and results/summary/hysteresis.csv and writes docs/results.md and
results/summary/tests.csv:

1. failed runs, replaced replications and peaks at the edge of the grid (prereg, section 7);
2. the three tests of the prereg with effect sizes, 95% bootstrap CIs and the Holm correction:
   main hypothesis (J_c), H1 (sigma at J_fix), H2 (loop area);
3. assumptions: spread and skewness of every sample, Fligner-Killeen test of equal spread;
4. secondary analysis of H1 (10-step sigma, outside the Holm family; prereg, section 10);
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
    lines = [f'**{name}** (Флигнер–Киллин, равенство разброса: p = {d.attrs.get("fligner_p", float("nan")):.3g})', '',
             md_table(d.rename(columns={'sample': 'конфигурация', 'median': 'медиана', 'iqr': 'IQR',
                                        'mean': 'среднее', 'sd': 'SD', 'skewness': 'асимметрия'})), '']
    return lines


def frey_lambda(df: pd.DataFrame) -> float:
    """lambda for the Frey multiplier: median (FVS(50) - spread) / 50 in the runs without dealers at n0."""
    none = df[(df['size_index'] == C.BASE_SIZE) & (df['config'] == 'none') & ~df['failed']]
    return float(((none['fvs_50'] - none['spread']) / 50).median())


def sensitivity(df: pd.DataFrame, lam: float) -> pd.DataFrame:
    rows = []
    for s, factor in enumerate(C.SIZE_FACTORS):
        jc = sus.jc_table(df, n_reps=C.N_REPS_SENSITIVITY, size_index=s)
        g = by_config(jc, 'jc')
        rng = np.random.default_rng([C.ANALYSIS_SEED, 10, s])
        diff = st.bootstrap_ci(st.median_difference, [g['short'], g['none']], rng=rng)
        jt = st.jonckheere_terpstra([g['short'], g['none'], g['long']], rng=rng)
        runs = df[(df['size_index'] == s) & ~df['failed']]
        row = {'книга / n₀': factor, 'книга': int(factor * C.N0)}
        for side in ('short', 'long'):
            gamma = runs[runs['config'] == side]['dealer_gamma'].median()
            row[f'M по Фрею, {side}'] = 1 / (1 + lam * gamma)
        row.update({'med J_c short': np.median(g['short']), 'med J_c none': np.median(g['none']),
                    'med J_c long': np.median(g['long']),
                    'ΔJ_c = med short − med none': diff.estimate, 'ДИ 95%': f'[{diff.low:.3f}; {diff.high:.3f}]',
                    'ДИ, нижняя': diff.low, 'ДИ, верхняя': diff.high,
                    'p (JT)': jt.p_perm, 'пики на краю s/n/l': '/'.join(str(int(jc[jc.config == c]['edge'].sum())) for c in ORDER),
                    'прервано': int(df[df['size_index'] == s]['failed'].sum())})
        rows.append(row)
    return pd.DataFrame(rows)


def mechanism(df: pd.DataFrame) -> pd.DataFrame:
    base = df[(df['size_index'] == C.BASE_SIZE) & ~df['failed']]
    rows = []
    for c in ORDER:
        g = base[base['config'] == c]
        rows.append({'конфигурация': c,
                     'κ при J_fix': g[np.abs(g['J'] - C.J_FIX) < 1e-9]['kappa'].median(),
                     'κ по всей сетке': g['kappa'].median(),
                     'corr(поток дилеров, Δp_{t−1})': g['corr_flow_past_move'].median(),
                     'доля дилеров в обороте': g['dealer_share'].median(),
                     'гамма книги': g['dealer_gamma'].median()})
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


def kappa_ratios(df: pd.DataFrame, lam: float) -> pd.DataFrame:
    """
    kappa(short) / kappa(none) and kappa(long) / kappa(none) at n0 (ratios of medians over runs) with
    95% bootstrap CIs, at J_fix and over the whole grid, next to the Frey multiplier M predicted from
    lambda and the median book gamma: the direct check that dealers scale the chartists' price channel by M.
    """
    base = df[(df['size_index'] == C.BASE_SIZE) & ~df['failed']]
    rng = np.random.default_rng([C.ANALYSIS_SEED, 20])
    rows = []
    for where, sel in (('J = J_fix', base[np.abs(base['J'] - C.J_FIX) < 1e-9]), ('вся сетка J', base)):
        k0 = sel[sel['config'] == 'none']['kappa'].to_numpy()
        for side in ('short', 'long'):
            k = sel[sel['config'] == side]['kappa'].to_numpy()
            boot = [np.median(rng.choice(k, len(k))) / np.median(rng.choice(k0, len(k0))) for _ in range(C.N_BOOT)]
            lo, hi = np.percentile(boot, [100 * (1 - C.CI_LEVEL) / 2, 100 * (1 + C.CI_LEVEL) / 2])
            gamma = base[base['config'] == side]['dealer_gamma'].median()
            rows.append({'где': where, 'конфигурация': side, 'прогонов': len(k),
                         'κ / κ(none)': np.median(k) / np.median(k0), 'ДИ 95%': f'[{lo:.2f}; {hi:.2f}]',
                         'M по Фрею': 1 / (1 + lam * gamma)})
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
    main_no_edge.key = 'Г без пиков на краю (разведочно)'

    jc_groups = by_config(jc, 'jc')
    se, mds = min_detectable_shift(jc_groups['none'], jc_groups['short'])
    table = st.results_table(reports)
    table.to_csv(os.path.join(SUMMARY, 'tests.csv'), index=False)

    lam = frey_lambda(df)
    sens = sensitivity(df, lam)
    sens.to_csv(os.path.join(SUMMARY, 'sensitivity.csv'), index=False)
    mech = mechanism(df)
    ratios = kappa_ratios(df, lam)
    ratios.to_csv(os.path.join(SUMMARY, 'kappa_ratios.csv'), index=False)

    failures = sus.failure_report(df, None)
    hyst_fail = h.groupby('config').agg(петель=('failed', 'size'), прервано=('failed', 'sum')).reset_index()
    edges = jc.groupby('config').agg(репликаций=('edge', 'size'), пиков_на_краю=('edge', 'sum'),
                                     из_них_у_упавшего_соседа=('neighbour_failed', 'sum')).reset_index()

    lines = [
        '# Результаты полных прогонов', '',
        f'Создано скриптом `analysis/run_analysis.py` {date.today():%d.%m.%Y}. Код: {code}. '
        f'Данные: `results/summary/sweep.csv` ({len(df)} прогонов), `results/summary/hysteresis.csv` ({len(h)} петель), '
        f'модель {df["model"].iloc[0]} (тег `config-v1`: a1 = {C.BASE.a1:g}, a2 = {C.BASE.a2:g}, '
        f'mm_min_quote = {C.BASE.mm_min_quote}, n₀ = {C.N0}, J_fix = {C.J_FIX:g}, J_ref = {C.J_REF:g}). '
        f'Машина: {platform.machine()}.', '',
        f'Тесты: перестановочные p по {C.N_PERM} перестановкам, бутстрэп-ДИ 95% по {C.N_BOOT} повторам, '
        f'α = {C.ALPHA}, поправка Холма на три основных теста.', '',
        '## 1. Прерванные прогоны', '',
        'Развёртки по J (раздел 7 prereg: прогон с пустым стаканом записывается, точка исключается из χ(J); '
        'репликация с более чем 3 прерванными точками заменяется):', '',
        md_table(failures), '',
        'Петли гистерезиса (прерванная петля заменяется следующим сидом):', '', md_table(hyst_fail), '',
        'Пики χ(J) на краю сетки в основном эксперименте (J_c берётся равным краю, флаг):', '', md_table(edges), '',
        '## 2. Основные тесты с поправкой Холма', '',
    ]
    for r in reports:
        lines += [r.to_markdown(), '']
    lines += [f'Чувствительность главного теста: стандартная ошибка med J_c(none) − med J_c(short) по бутстрэпу '
              f'{se:.3f}; минимальный сдвиг медиан, который односторонний тест при α = {C.ALPHA} обнаруживает с '
              f'мощностью 80% (нормальное приближение), — {mds:.3f}.', '',
              'Сводная таблица (`results/summary/tests.csv`):', '', md_table(table), '',
              '## 3. Предпосылки', '',
              'Наблюдения независимы по построению: каждый прогон — свой сид, у конфигураций непересекающиеся потоки '
              'сидов. Шкала порядковая. Сходство формы распределений:', '']
    lines += describe(by_config(jc, 'jc'), 'J_c (главная гипотеза)')
    lines += describe(by_config(vol, 'sigma'), f'σ при J = {C.J_FIX:g} (В1)')
    lines += describe(by_config(loops, 'area'), 'площадь петли A (В2)')
    lines += ['## 4. Вторичный анализ В1 (раздел 10 prereg, вне поправки Холма)', '', secondary.to_markdown(), '',
              '## 5. Разведочные анализы (в поправку Холма не входят)', '',
              '### Главный тест без репликаций с пиком на краю сетки', '', main_no_edge.to_markdown(), '',
              '### Анализ чувствительности по размеру книги', '',
              f'По {C.N_REPS_SENSITIVITY} репликаций на конфигурацию и размер (на n₀ — первые '
              f'{C.N_REPS_SENSITIVITY} валидных репликаций основного эксперимента). ΔJ_c с бутстрэп-ДИ, тест '
              f'Джонкхира–Терпстры. M по Фрею = 1/(1 + λ·Γ_book), λ = {lam:.5f} — медиана (FVS(50) − спред)/50 '
              'в прогонах none при n₀, Γ_book — медианная гамма книги в прогонах этого размера.', '',
              md_table(sens.drop(columns=['ДИ, нижняя', 'ДИ, верхняя'])), '',
              '### Механизм на полных данных (проверка A-10, основной эксперимент)', '',
              'κ — сила ценового канала в поле чартиста; corr — корреляция потока дилеров с изменением цены '
              'на предыдущем шаге (> 0 при short, < 0 при long).', '', md_table(mech), '',
              'Отношение ценового канала к none с бутстрэп-ДИ 95% (отношение медиан по прогонам) и множитель Фрея '
              f'M = 1/(1 + λΓ_book) при λ = {lam:.5f} и медианной гамме книги при n₀ '
              '(`results/summary/kappa_ratios.csv`):', '', md_table(ratios), '']
    with open(os.path.join(ROOT, 'docs', 'results.md'), 'w') as f:
        f.write('\n'.join(lines))
    print('\n\n'.join(r.to_markdown() for r in reports))
    print('\n' + secondary.to_markdown())
    print('\n' + main_no_edge.to_markdown())
    print('\n' + sens.to_string(index=False))
    print('\n' + mech.to_string(index=False))
    print('\n' + ratios.to_string(index=False))
    print('\nсохранено: docs/results.md, results/summary/tests.csv, sensitivity.csv, kappa_ratios.csv')


if __name__ == '__main__':
    main()
