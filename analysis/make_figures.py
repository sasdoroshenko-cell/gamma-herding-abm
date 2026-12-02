"""
Figures of the results (F4-F9 of the plan) from the summary tables, with one command (task C-11).

    python analysis/make_figures.py                       # results/summary -> report/figures
    python analysis/make_figures.py --summary results/pilot --out results/pilot --j-fix 1.0 --reps 6

F4  chi(J) per configuration: mean over replications and 10-90% band
F5  mean |m| after burn-in as a function of J
F6  J_c of every replication: boxes with points; peaks at the edge of the grid hollow
F7  sigma at J_fix: one-step returns (H1) and 10-step returns (secondary analysis), two panels
F8  hysteresis loops, one panel per configuration: J going up (solid) and down (dashed)
F9  sensitivity: med J_c(short) - med J_c(none) with 95% bootstrap CI at the five book sizes

Next to the figures the script writes captions.md: the caption of every figure, the function that
draws it and the data it uses (the appendix "figure -> script" of the report).

Colours: short gamma and long gamma are the two poles of a diverging pair (red, blue) and 'none'
is the neutral grey between them; every configuration also has its own marker, so the figures
read in black and white. The palette passes the colour-vision checks (CVD separation >= 8.8,
normal vision >= 17.8, contrast >= 3:1 on the white background).
"""
import argparse
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from analysis import susceptibility as sus  # noqa: E402
from experiments import config as C  # noqa: E402

COLORS = {'short': '#e34948', 'none': '#8a8984', 'long': '#2a78d6'}
MARKERS = {'short': 'o', 'none': 's', 'long': '^'}
LABELS = {'short': 'short (короткая гамма)', 'none': 'none (книга пуста)', 'long': 'long (длинная гамма)'}
INK, INK_2, GRID = '#0b0b0b', '#52514e', '#e1e0d9'


def style(ax):
    """Recessive axes: hairline grid, no top/right spines, secondary ink for ticks."""
    ax.grid(color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_color(INK_2)
        ax.spines[side].set_linewidth(0.8)
    ax.tick_params(which='both', colors=INK_2, labelsize=9)
    ax.xaxis.label.set_color(INK)
    ax.yaxis.label.set_color(INK)


def plot_curves(ax, df, jc, value, size_index=C.BASE_SIZE, ylabel=None, band=('none',)):
    """
    F4 (value='chi') and F5 (value='mean_abs_m'): mean curve over replications for every
    configuration; the 10-90% band only for the configurations in `band` (by default 'none', the
    reference spread: three overlapping bands would hide each other).
    """
    curves = sus.mean_curves(df, value, jc, size_index)
    for config in C.CONFIGS:
        c = curves[curves['config'] == config].sort_values('J')
        if c.empty:
            continue
        if config in band:
            ax.fill_between(c['J'], c['q10'], c['q90'], color=COLORS[config], alpha=0.18, lw=0,
                            label=f'{config}: 10–90% репликаций')
        ax.plot(c['J'], c['mean'], color=COLORS[config], lw=1.8, marker=MARKERS[config], ms=4, markevery=2,
                label=LABELS[config])
    ax.set_xlabel('сила локальной связи J')
    ax.set_ylabel(ylabel or value)
    style(ax)
    ax.legend(fontsize=8, frameon=False)


def plot_samples(ax, samples: dict, ylabel, flags: dict = None, seed=0):
    """F6, F7: one box per configuration with every observation as a point; flagged points hollow."""
    rng = np.random.default_rng(seed)
    configs = [c for c in C.CONFIGS if c in samples and len(samples[c])]
    data = [np.asarray(samples[c], dtype=float) for c in configs]
    ax.boxplot(data, positions=range(len(configs)), widths=0.5, showfliers=False,
               medianprops={'color': INK, 'lw': 1.6}, boxprops={'color': INK_2}, whiskerprops={'color': INK_2},
               capprops={'color': INK_2})
    flagged_any = False
    for i, (c, v) in enumerate(zip(configs, data)):
        x = i + rng.uniform(-0.13, 0.13, len(v))
        flag = np.asarray(flags[c], dtype=bool) if flags else np.zeros(len(v), dtype=bool)
        ax.scatter(x[~flag], v[~flag], color=COLORS[c], marker=MARKERS[c], s=16, alpha=0.75, lw=0, zorder=3)
        if flag.any():
            flagged_any = True
            ax.scatter(x[flag], v[flag], facecolors='white', edgecolors=COLORS[c], marker=MARKERS[c], s=26,
                       lw=1.2, zorder=4)
    ax.set_xticks(range(len(configs)), configs)
    ax.set_ylabel(ylabel)
    style(ax)
    ax.grid(False, axis='x')
    if flagged_any:
        ax.scatter([], [], facecolors='white', edgecolors=INK_2, marker='o', s=26, lw=1.2, label='пик на краю сетки')
        ax.legend(fontsize=8, frameon=False, loc='best')


def plot_jc(ax, jc, size_index=C.BASE_SIZE):
    d = jc[jc['size_index'] == size_index]
    samples = {c: d[d['config'] == c]['jc'].to_numpy() for c in C.CONFIGS}
    flags = {c: d[d['config'] == c]['edge'].to_numpy() for c in C.CONFIGS}
    plot_samples(ax, samples, 'J_c репликации', flags)


def plot_hysteresis(ax, df_h, sample, configs=('short', 'none', 'long')):
    """Several configurations on one axis (pilot overview): solid going up, dashed going down."""
    used = df_h.merge(sample[['config', 'rep']], on=['config', 'rep'])
    ups = sorted((c for c in df_h.columns if c.startswith('up_')), key=lambda c: float(c[3:]))
    js = [float(c[3:]) for c in ups]
    for config in configs:
        d = used[used['config'] == config]
        if d.empty:
            continue
        ax.plot(js, d[ups].mean().to_numpy(), color=COLORS[config], lw=1.8, label=f'{config}: J растёт')
        ax.plot(js, d[[f'down_{J:.1f}' for J in js]].mean().to_numpy(), color=COLORS[config], lw=1.8, ls='--',
                label=f'{config}: J убывает')
    ax.set_xlabel('J')
    ax.set_ylabel('среднее |m| на ступени')
    style(ax)
    ax.legend(fontsize=7, frameon=False)


def plot_hysteresis_panels(axes, df_h, sample):
    """F8: one panel per configuration, mean loop over the sample, J up (solid) and down (dashed)."""
    used = df_h.merge(sample[['config', 'rep']], on=['config', 'rep'])
    ups = sorted((c for c in df_h.columns if c.startswith('up_')), key=lambda c: float(c[3:]))
    js = np.array([float(c[3:]) for c in ups])
    for ax, config in zip(axes, C.CONFIGS):
        d = used[used['config'] == config]
        up = d[ups].mean().to_numpy()
        down = d[[f'down_{J:.1f}' for J in js]].mean().to_numpy()
        ax.fill_between(js, up, down, color=COLORS[config], alpha=0.15, lw=0)
        ax.plot(js, up, color=COLORS[config], lw=1.8, marker=MARKERS[config], ms=3.5, markevery=2, label='J растёт')
        ax.plot(js, down, color=COLORS[config], lw=1.8, ls='--', label='J убывает')
        ax.set_title(f'{LABELS[config]}, {len(d)} петель', fontsize=9, color=INK)
        ax.set_xlabel('J')
        style(ax)
    axes[0].set_ylabel('среднее |m| на ступени')
    axes[0].legend(fontsize=8, frameon=False, loc='lower right')


def plot_sensitivity(ax, sens):
    """F9: med J_c(short) - med J_c(none) with 95% CI against the book size (log scale in units of n0)."""
    x = np.log2(sens['книга / n₀'].to_numpy())
    y = sens['ΔJ_c = med short − med none'].to_numpy()
    lo, hi = sens['ДИ, нижняя'].to_numpy(), sens['ДИ, верхняя'].to_numpy()
    ax.axhline(0, color=INK_2, lw=0.9, ls='--')
    ax.errorbar(x, y, yerr=[y - lo, hi - y], fmt=MARKERS['short'], color=COLORS['short'], ms=6, lw=1.6, capsize=4)
    labels = [f'{f:g}·n₀\n{b} стр.\nM = {m:.2f}' for f, b, m in
              zip(sens['книга / n₀'], sens['книга'], sens['M по Фрею, short'])]
    ax.set_xticks(x, labels)
    ax.set_xlabel('размер книги дилеров (под ним — множитель Фрея M для short)')
    ax.set_ylabel('ΔJ_c = med J_c(short) − med J_c(none)')
    style(ax)
    ax.grid(False, axis='x')


CAPTIONS = {
    'F4_chi.png': ('Восприимчивость χ(J) = N_ch·Var(|m|) в основном эксперименте (книга n₀ = {n0} стрэддлов, '
                   '{reps} репликаций на конфигурацию): линии — средние по репликациям, серая полоса — 10–90% '
                   'квантили по репликациям без дилеров (none). short — короткая гамма дилеров, none — книга '
                   'пуста, long — длинная гамма.',
                   'plot_curves', 'results/summary/sweep.csv'),
    'F5_m.png': ('Среднее |m| после burn-in в зависимости от J, основной эксперимент; линии — средние по {reps} '
                 'репликациям, серая полоса — 10–90% квантили без дилеров (none).', 'plot_curves',
                 'results/summary/sweep.csv'),
    'F6_jc.png': ('J_c каждой репликации (argmax χ(J) с уточнением параболой), основной эксперимент, {reps} '
                  'репликаций на конфигурацию; ящик — медиана и квартили; полые маркеры — пики на краю сетки '
                  '(J_c равен краю).', 'plot_jc', 'results/summary/sweep.csv'),
    'F7_sigma.png': ('σ лог-доходностей при J_fix = {jfix:.1f}, основной эксперимент, {reps} прогонов на '
                     'конфигурацию: слева — доходности за один шаг (гипотеза В1), справа — непересекающиеся '
                     '{h}-шаговые доходности (вторичный анализ, раздел 10 prereg); логарифмическая шкала.',
                     'plot_samples',
                     'results/summary/sweep.csv'),
    'F8_hysteresis.png': ('Петли гистерезиса: среднее |m| на ступени при росте J (сплошная линия) и при убывании '
                          '(пунктир), среднее по {reps} петлям на конфигурацию; 200 шагов на ступень, первые 50 не '
                          'учитываются; заливка — площадь петли. Для long — описательно.',
                          'plot_hysteresis_panels', 'results/summary/hysteresis.csv'),
    'F9_sensitivity.png': ('Анализ чувствительности: ΔJ_c = med J_c(short) − med J_c(none) с бутстрэп-ДИ 95% '
                           'при пяти размерах книги дилеров ({sreps} репликаций на конфигурацию и размер); под '
                           'осью — размер книги в стрэддлах и множитель Фрея M = 1/(1 + λΓ_book) для short. '
                           'Отрицательные значения — в направлении главной гипотезы.', 'plot_sensitivity',
                           'results/summary/sweep.csv'),
}


def _save(fig, path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=200)


def make_all(summary_dir, out_dir, j_fix=None, size_index=C.BASE_SIZE, n_reps=C.N_REPS, captions=False):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    written = []
    sweep_path = os.path.join(summary_dir, 'sweep.csv')
    if os.path.exists(sweep_path):
        df = sus.load_sweep(sweep_path)
        grid = sorted(df['J'].unique())
        jc = sus.jc_table(df, n_reps=n_reps, grid=grid, size_index=size_index)
        for name, value, ylabel in (('F4_chi', 'chi', 'χ(J) = N_ch · Var(|m|)'),
                                    ('F5_m', 'mean_abs_m', 'среднее |m| после burn-in')):
            fig, ax = plt.subplots(figsize=(6.4, 3.9))
            plot_curves(ax, df, jc, value, size_index, ylabel)
            _save(fig, os.path.join(out_dir, f'{name}.png'))
            written.append(f'{name}.png')
        fig, ax = plt.subplots(figsize=(5.2, 3.9))
        plot_jc(ax, jc, size_index)
        _save(fig, os.path.join(out_dir, 'F6_jc.png'))
        written.append('F6_jc.png')
        if j_fix is not None:
            horizon_col = f'sigma_{C.SIGMA_HORIZON}'
            panels = [('sigma', 'σ доходностей за один шаг')]
            if horizon_col in df:
                panels.append((horizon_col, f'σ {C.SIGMA_HORIZON}-шаговых доходностей'))
            fig, axes = plt.subplots(1, len(panels), figsize=(4.4 * len(panels), 3.9), squeeze=False)
            for ax, (column, ylabel) in zip(axes[0], panels):
                s = sus.volatility_sample(df, j_fix, size_index, n_reps, column=column)
                plot_samples(ax, {c: s[s['config'] == c][column].to_numpy() for c in C.CONFIGS}, ylabel)
                ax.set_yscale('log')   # a few calm-market outliers would squeeze the rest into a strip
            _save(fig, os.path.join(out_dir, 'F7_sigma.png'))
            written.append('F7_sigma.png')
        if df['size_index'].nunique() == len(C.SIZE_FACTORS):
            from analysis.run_analysis import sensitivity, frey_lambda
            fig, ax = plt.subplots(figsize=(6.4, 4.2))
            plot_sensitivity(ax, sensitivity(df, frey_lambda(df)))
            _save(fig, os.path.join(out_dir, 'F9_sensitivity.png'))
            written.append('F9_sensitivity.png')
    hyst_path = os.path.join(summary_dir, 'hysteresis.csv')
    if os.path.exists(hyst_path):
        h = sus.load_hysteresis(hyst_path)
        fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.6), sharey=True)
        plot_hysteresis_panels(axes, h, sus.hysteresis_sample(h, size_index, n_reps))
        _save(fig, os.path.join(out_dir, 'F8_hysteresis.png'))
        written.append('F8_hysteresis.png')
    plt.close('all')
    if captions:
        write_captions(out_dir, written, j_fix, n_reps)
    return written


def write_captions(out_dir, written, j_fix, n_reps):
    """captions.md: caption, drawing function and data of every figure (appendix 'figure -> script')."""
    lines = ['# Рисунки результатов: подписи и скрипты', '',
             'Все рисунки пересоздаются одной командой `python analysis/make_figures.py` из сводных таблиц '
             'полных прогонов (тег `config-v1`).', '',
             '| Рисунок | Подпись | Функция в analysis/make_figures.py | Данные |', '|---|---|---|---|']
    for name in sorted(written):
        caption, func, data = CAPTIONS[name]
        caption = caption.format(n0=C.N0, reps=n_reps, jfix=j_fix if j_fix is not None else float('nan'),
                                 h=C.SIGMA_HORIZON, sreps=C.N_REPS_SENSITIVITY)
        caption = caption.replace('|', '\\|')   # |m| would split the markdown table cell
        lines.append(f'| `{name}` | {caption} | `{func}` | `{data}` |')
    with open(os.path.join(out_dir, 'captions.md'), 'w') as f:
        f.write('\n'.join(lines) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--summary', default=os.path.join(ROOT, 'results', 'summary'))
    parser.add_argument('--out', default=os.path.join(ROOT, 'report', 'figures'))
    parser.add_argument('--j-fix', type=float, default=C.J_FIX)
    parser.add_argument('--reps', type=int, default=C.N_REPS)
    args = parser.parse_args()
    written = make_all(args.summary, args.out, args.j_fix, n_reps=args.reps, captions=True)
    print('сохранено:', ', '.join(written) + ', captions.md' if written else 'нечего рисовать: нет сводных CSV')


if __name__ == '__main__':
    main()
