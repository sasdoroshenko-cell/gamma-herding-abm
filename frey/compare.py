"""F10 adapter for full run_sweep output; never substitutes debug runs for full evidence.

Run python -m frey.compare --summary results/summary/sweep.csv --series results/series
    --j-index INDEX --n0 N --baseline-lambda VALUE --out results/frey
Requires the first 30 valid runs per side/size and their enriched NPZ journals.
"""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from experiments import config as C
from frey.feedback import from_journal


def ratio_ci(a,b,rng,n_boot=10000):
    a,b=np.asarray(a,float),np.asarray(b,float)
    if not len(a) or not len(b) or not np.isfinite(a).all() or not np.isfinite(b).all() or np.any(a<=0) or np.any(b<=0):
        raise ValueError('Positive finite run sigmas required')
    ratios=np.median(rng.choice(a,(n_boot,len(a))),axis=1)/np.median(rng.choice(b,(n_boot,len(b))),axis=1)
    return float(np.median(a)/np.median(b)),*map(float,np.percentile(ratios,[2.5,97.5]))


def compare(frame,series_folder,j_index,n0,baseline_lambda,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    frame=frame.loc[frame.j_index==j_index].copy()
    if frame.empty or frame.model.nunique()!=1 or frame.duplicated(['config','size_index','rep']).any():
        raise ValueError('Need one model and unique run keys')
    if (frame.seed>=C.DEBUG_SEED_OFFSET).any():
        raise ValueError('F10 requires full experiment seeds, not debug runs')
    failures=frame.loc[frame.failed_at.notna()]
    failures.to_csv(out/'failed_runs.csv',index=False)
    rows=[];rng=np.random.default_rng(C.ANALYSIS_SEED)
    for size in range(len(C.SIZE_FACTORS)):
        groups={}
        for side in C.CONFIGS:
            g=frame.loc[(frame['config']==side)&(frame.size_index==size)&frame.failed_at.isna()].sort_values('rep').head(30)
            if len(g)<30:
                raise ValueError(f'{side}, size {size}: only {len(g)}/30 valid runs; no complete F10')
            if not np.isfinite(g.sigma).all() or (g.sigma<=0).any():
                raise ValueError('Invalid sigma in successful run')
            groups[side]=g
        for side in ('short','long'):
            predictions=[];invalid=[]
            for r in groups[side].itertuples():
                path=Path(series_folder)/f'{side}_s{size}_j{j_index:02d}_r{r.rep:02d}.npz'
                stats,_=from_journal(path,baseline_lambda)
                if stats['status']!='ok':
                    invalid.append(r.rep)
                else:
                    predictions.append(stats['predicted_ratio_mean_M'])
            observed,low,high=ratio_ci(groups[side].sigma,groups['none'].sigma,rng)
            rows.append(dict(size_index=size,book=C.SIZE_FACTORS[size]*n0,side=side,
                             observed_ratio=observed,ci_low=low,ci_high=high,
                             predicted_ratio=np.nan if invalid else float(np.median(predictions)),
                             invalid_prediction_runs=len(invalid),invalid_reps=json.dumps(invalid)))
    result=pd.DataFrame(rows);result.to_csv(out/'comparison.csv',index=False)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(8,5),constrained_layout=True)
    for side,color in [('short','#dc2626'),('long','#2563eb')]:
        g=result.loc[result.side==side]
        ax.errorbar(g.book,g.observed_ratio,yerr=[g.observed_ratio-g.ci_low,g.ci_high-g.observed_ratio],
                    marker='o',color=color,label=f'{side}: observed, 95% CI')
        ax.plot(g.book,g.predicted_ratio,'--',color=color,label=f'{side}: local Frey heuristic')
    ax.axhline(1,color='gray',lw=.8);ax.set(xlabel='Total straddle book',ylabel='Sigma ratio vs none',title='F10: Frey prediction vs full experiments')
    ax.legend(fontsize=8);ax.grid(alpha=.2)
    if result.invalid_prediction_runs.sum():
        fig.suptitle('Some predictions undefined; all observed ratios retained')
    fig.savefig(out/'F10_frey.png',dpi=180);plt.close(fig)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--summary',type=Path,required=True);p.add_argument('--series',type=Path,required=True)
    p.add_argument('--j-index',type=int,required=True);p.add_argument('--n0',type=float,required=True)
    p.add_argument('--baseline-lambda',type=float,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    print(compare(pd.read_csv(a.summary),a.series,a.j_index,a.n0,a.baseline_lambda,a.out).to_string(index=False))


if __name__=='__main__':
    main()
