"""Rebuild B's figures and audit tables from the saved amendment-1 runs.

Run python -m calibration.report.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from calibration.run import ROOT, OUT
from calibration.moments import acf, log_returns, TARGETS
import matplotlib.pyplot as plt


def load_runs(label):
    frame=pd.read_csv(OUT/label/'moments.csv').sort_values(['j_index','rep'])
    arrays=[]
    for row in frame.itertuples():
        if row.failed:
            raise ValueError(f'Failed run in {label}; do not silently omit it')
        with np.load(ROOT/row.series) as z:
            arrays.append(log_returns(z['price'][row.burn_in:row.steps]))
    return frame,arrays


def main():
    s=json.loads((OUT/'selected_config.json').read_text())
    doc=ROOT/'docs'
    real=log_returns(pd.read_csv(ROOT/'data/raw/gspc_2015_2024.csv').close)
    vf,sim=load_runs('validation');bf,base=load_runs('baseline_validation')
    a=np.stack([acf(abs(r)) for r in sim])
    b=np.stack([acf(abs(r)) for r in base])
    ar=acf(abs(real));lags=np.arange(1,51)
    table=pd.DataFrame(dict(lag=lags,real=ar[1:],baseline=b[:,1:].mean(0),
                           selected=a[:,1:].mean(0),p05=np.quantile(a[:,1:],.05,axis=0),
                           p95=np.quantile(a[:,1:],.95,axis=0)))
    table.to_csv(doc/'calibration_acf.csv',index=False)
    fig,ax=plt.subplots(figsize=(8,4.7),constrained_layout=True)
    ax.plot(lags,ar[1:],color='black',lw=2,label='S&P 500: daily, 2015–2024')
    ax.plot(lags,b[:,1:].mean(0),color='#777777',ls='--',label='Baseline: 30 debug runs')
    ax.plot(lags,a[:,1:].mean(0),color='#2563eb',label='Calibrated: 30 held-out debug runs')
    ax.fill_between(lags,table.p05,table.p95,color='#2563eb',alpha=.15,label='Run dispersion: 5–95%, not a CI')
    ax.axvline(20.5,ls=':',color='gray');ax.axhline(0,color='gray',lw=.6)
    ax.set(xlabel='Lag (daily observations / model steps)',ylabel='ACF(|log return|)',title='F1 · Volatility clustering; fitted lags 1–20')
    ax.legend(fontsize=8);ax.grid(alpha=.15)
    fig.savefig(doc/'F1_calibration_acf.png',dpi=180);plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(11,4.5),constrained_layout=True)
    pooled=np.concatenate(sim)
    z=np.concatenate([(r-r.mean())/r.std(ddof=1) for r in sim])
    zr=(real-real.mean())/real.std(ddof=1)
    for ax,x,y,xlabel in [(axes[0],real,pooled,'Raw log return'),(axes[1],zr,z,'Return / own sample standard deviation')]:
        bounds=(min(x.min(),y.min()),max(x.max(),y.max()))
        bins=np.linspace(*bounds,101)
        ax.hist(x,bins=bins,density=True,histtype='step',color='black',lw=1.5,label='S&P 500')
        ax.hist(y,bins=bins,density=True,histtype='step',color='#2563eb',lw=1.5,label='Calibrated, 30 runs')
        ax.set(yscale='log',xlabel=xlabel,ylabel='Density (log scale)');ax.grid(alpha=.15);ax.legend(fontsize=8)
    axes[0].set_title('Level mismatch is retained')
    axes[1].set_title('Shape comparison; each run standardized separately')
    fig.suptitle('F2 · Returns: real daily data vs model steps')
    fig.savefig(doc/'F2_calibration_distribution.png',dpi=180);plt.close(fig)
    grid=pd.read_csv(OUT/'grid.csv')
    pivot=grid.pivot(index='mm_softlimit',columns='mm_min_quote',values='loss')
    fig,ax=plt.subplots(figsize=(6,4.8),constrained_layout=True)
    img=ax.imshow(pivot.values,origin='lower',aspect='auto',cmap='viridis_r')
    for i in range(5):
        for j in range(5):
            ax.text(j,i,f'{pivot.iloc[i,j]:.2f}',ha='center',va='center',color='white' if pivot.iloc[i,j]>.8 else 'black')
    ax.set(xticks=range(5),xticklabels=pivot.columns,yticks=range(5),yticklabels=pivot.index,
           xlabel='mm_min_quote',ylabel='mm_softlimit',title='Shape loss: 5 × 5 grid, 10 debug seeds per point')
    fig.colorbar(img,ax=ax,label='Relative squared error (two moments)')
    fig.savefig(doc/'calibration_grid.png',dpi=180);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4.7),constrained_layout=True)
    choices=json.loads((OUT/'selection_checks.json').read_text())
    for label,title in [('baseline_sweep','Baseline')]+[(f'sweep_s{x["parameters"]["mm_softlimit"]}_q{x["parameters"]["mm_min_quote"]}',str(x['parameters'])) for x in choices]:
        f=pd.read_csv(OUT/label/'moments.csv')
        g=f.groupby('J').chi.mean()
        ax.plot(g.index,g.values,'o-',ms=3,label=f'{title}; n={f.rep.nunique()} per J')
    ax.axvspan(0,.3,color='red',alpha=.06);ax.set(xlabel='J',ylabel='Mean susceptibility χ',title='Constraint check on separate debug seeds')
    ax.legend(fontsize=7);ax.grid(alpha=.15)
    fig.savefig(doc/'calibration_chi.png',dpi=180);plt.close(fig)
    rows=[]
    for label,f in [('baseline',bf),('selected',vf)]:
        for name in (*TARGETS,'sigma','acf1','zero_return_share'):
            values=f[name].to_numpy(float)
            rows.append(dict(model=label,moment=name,n=len(values),mean=values.mean(),sd=values.std(ddof=1),
                             min=values.min(),median=np.median(values),max=values.max(),real=s['real'][name]))
    pd.DataFrame(rows).to_csv(doc/'calibration_moments.csv',index=False)
    # One compact audit table retains every debug run, including failed runs and all seeds.
    audits=[]
    for path in sorted(OUT.glob('*/moments.csv')):
        f=pd.read_csv(path);f.insert(0,'stage',path.parent.name);audits.append(f)
    pd.concat(audits,ignore_index=True).to_csv(OUT/'audit_runs.csv',index=False)
    liquid=pd.read_csv(OUT/'liquidity/moments.csv')
    lrows=[]
    for r in liquid.itertuples():
        for q in (10,20,50):
            lrows.append(dict(seed=r.seed,Q=q,spread=r.spread,FVS=getattr(r,f'fvs_{q}'),
                              lambda_fvs=(getattr(r,f'fvs_{q}')-r.spread)/q))
    pd.DataFrame(lrows).to_csv(doc/'calibration_lambda.csv',index=False)
    mech=[]
    for path in sorted(OUT.glob('mechanism*/moments.csv')):
        f=pd.read_csv(path);valid=f.loc[~f.failed]
        side=f['config'].iloc[0]
        mech.append(dict(J=float(f.J.iloc[0]),side=side,runs=len(f),failures=int(f.failed.sum()),
                         kappa_median=valid.kappa.median(),corr_median=valid.corr_flow_past_move.median(),
                         dealer_share_mean=valid.dealer_share.mean(),dealer_share_median=valid.dealer_share.median(),
                         dealer_share_net_proxy_mean=valid.dealer_share_net_proxy.mean()))
    pd.DataFrame(mech).to_csv(doc/'calibration_mechanism.csv',index=False)
    print(pd.DataFrame(rows).to_string(index=False))
    print(pd.DataFrame(mech).to_string(index=False))
    print('Saved F1/F2, grid, chi and audit tables.')


if __name__=='__main__':
    main()
