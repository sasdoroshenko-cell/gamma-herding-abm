"""Amendment-1 shape calibration using the team's run_sweep engine and debug seeds.

Run python -m calibration.run --stage baseline/grid/select/final.
"""
import argparse
from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess

ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.local-cache/matplotlib'))
os.environ['MPLBACKEND']='Agg'
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[key]='1'
import numpy as np
import pandas as pd
from experiments import config as C
from experiments import run_sweep as rs
from calibration.data import validate_prices
from calibration.moments import moments,loss,reference_points,TARGETS
from frey.feedback import size_book,from_journal

OUT=ROOT/'results/calibration_v2'


def write(name,value):
    (OUT/name).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')


def fingerprint():
    files=list((ROOT/'AgentBasedModel').rglob('*.py'))+list((ROOT/'options').glob('*.py'))
    files += [ROOT/'experiments'/x for x in ('run_sweep.py','measures.py')]
    files += [ROOT/'requirements.txt',ROOT/'calibration/moments.py']
    h=hashlib.sha256()
    for path in sorted(files):
        h.update(str(path.relative_to(ROOT)).encode());h.update(path.read_bytes())
    return h.hexdigest()


def protocol():
    path=OUT/'protocol.json'
    if path.exists():
        p=json.loads(path.read_text())
        if p['source_hash']!=fingerprint():
            raise ValueError('Simulation/measurement source changed: archive results and start a new experiment')
        if p['data_sha256']!=hashlib.sha256((ROOT/'data/raw/gspc_2015_2024.csv').read_bytes()).hexdigest():
            raise ValueError('Reference data changed: do not mix targets in an existing calibration')
        return p
    base=asdict(C.BASE)
    assert (base['a1'],base['a2'],base['v1'])==(.6,30.,.1)
    p=dict(date='2026-12-02',upstream_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
           source_hash=fingerprint(),base=base,steps=1500,burn_in=500,
           grid=dict(mm_softlimit=[20,50,100,150,200],mm_min_quote=[1,2,3,5,10]),
           calibration_reps=list(range(10)),sweep_reps=[70,71,72],validation_reps=list(range(30,60)),
           liquidity_reps=list(range(60,70)),mechanism_reps=list(range(30)),
           J_grid=list(C.J_GRID),seed_rule='experiments.config.seed(..., debug=True), offset +10000000',
           loss='Sum of squared relative deviations of mean run ACF(abs r) lags 1..20 and population excess; sigma excluded',
           selection='Rank 25 grid points at preliminary J_ref; examine up to first three eligible candidates on full J grid; select lowest initial loss satisfying chi peak >= .3 and < 2; recheck selected moments once at updated J_ref, no reranking.',
           reference_status='Computed locally by amendment 1, pending team confirmation; N0/J_REF/J_FIX not frozen.',
           failure_rule='Keep failed runs; reject any grid/sweep candidate with failures or nonfinite shape moments; do not replace calibration seeds.',
           data_sha256=hashlib.sha256((ROOT/'data/raw/gspc_2015_2024.csv').read_bytes()).hexdigest(),
           python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__)
    write('protocol.json',p)
    return p


def overrides(p,changes):
    cfg=dict(p['base'],**changes)
    return rs.format_overrides({k:v for k,v in cfg.items() if k not in ('J','dealer_side','dealer_book')})


def execute(label,p,changes,js,reps,workers,side='none',book=0.):
    folder=OUT/label
    folder.mkdir(parents=True,exist_ok=True)
    tasks=[rs.make_task(side,C.BASE_SIZE,C.j_index(j),rep,book,steps=p['steps'],burn_in=p['burn_in'],debug=True,
                        series_path=str(folder/f'j{C.j_index(j):02d}_r{rep:02d}.npz'),overrides=overrides(p,changes))
           for j in js for rep in reps]
    rs.run_tasks(tasks,str(folder/'runs.csv'),workers=workers)
    requested={t.key for t in tasks}
    rows=[r for r in rs.read_rows(str(folder/'runs.csv')) if tuple(r[k] for k in rs.KEY) in requested]
    out=[]
    for row in rows:
        item=dict(row)
        item['failed']=row['failed_at']!=''
        path=folder/f'j{row["j_index"]:02d}_r{row["rep"]:02d}.npz'
        item['series']=str(path.relative_to(ROOT))
        if not item['failed']:
            try:
                with np.load(path) as z:
                    item.update(moments(z['price'][p['burn_in']:p['steps']]))
            except ValueError as exc:
                item.update(failed=True,error=str(exc))
        out.append(item)
    table=pd.DataFrame(out)
    # CSV reload keeps measurement columns as strings; restore numerical types before grouping.
    for key in ('chi','mean_abs_m','spread','fvs_10','fvs_20','fvs_50','kappa','dealer_share',
                'dealer_share_net_proxy','gross_volume','corr_flow_past_move','dealer_gamma','sigma_10'):
        table[key]=table[key].map(float)
    table.to_csv(folder/'moments.csv',index=False)
    return table


def fit(frame,real):
    if frame.failed.any():
        return None,None
    mean={k:float(pd.to_numeric(frame[k]).mean()) for k in (*TARGETS,'sigma','zero_return_share','acf1')}
    return mean,loss(mean,real)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--stage',choices=['baseline','grid','select','final','mechanism','stability'],required=True)
    ap.add_argument('--workers',type=int,default=4)
    ap.add_argument('--mechanism-j-fix',type=float,help='Explicit later J_fix check; does not change the locked calibration')
    args=ap.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    p=protocol()
    prices=pd.read_csv(ROOT/'data/raw/gspc_2015_2024.csv')
    validate_prices(prices)
    real=moments(prices.close)
    write('real_moments.json',real)
    def run(label,changes,js,reps,side='none',book=0):
        print(label,flush=True)
        return execute(label,p,changes,js,reps,args.workers,side,book)
    if args.stage=='baseline':
        f=run('baseline_sweep',{},p['J_grid'],p['sweep_reps'])
        if f.failed.any():
            raise ValueError('Baseline sweep failed; inspect saved errors')
        ref=reference_points(f)
        write('preliminary_reference.json',ref)
        print(ref,flush=True)
    elif args.stage=='grid':
        ref=json.loads((OUT/'preliminary_reference.json').read_text())
        results=[]
        for soft in p['grid']['mm_softlimit']:
            for quote in p['grid']['mm_min_quote']:
                changes=dict(mm_softlimit=soft,mm_min_quote=quote)
                f=run(f'grid_s{soft}_q{quote}',changes,[ref['J_ref']],p['calibration_reps'])
                mean,score=fit(f,real)
                results.append(dict(**changes,J_ref=ref['J_ref'],failed_runs=int(f.failed.sum()),loss=score,**(mean or {})))
                pd.DataFrame(results).sort_values('loss').to_csv(OUT/'grid.csv',index=False)
                print(results[-1],flush=True)
    elif args.stage=='select':
        grid=pd.read_csv(OUT/'grid.csv').sort_values('loss')
        decisions=[];eligible=[]
        for row in grid.itertuples():
            if row.failed_runs or not np.isfinite(row.loss):
                continue
            changes=dict(mm_softlimit=int(row.mm_softlimit),mm_min_quote=int(row.mm_min_quote))
            f=run(f'sweep_s{changes["mm_softlimit"]}_q{changes["mm_min_quote"]}',changes,p['J_grid'],p['sweep_reps'])
            decision=dict(parameters=changes,initial_loss=float(row.loss),failed_runs=int(f.failed.sum()))
            if not f.failed.any():
                decision['reference']=reference_points(f)
                if decision['reference']['eligible']:
                    eligible.append(decision)
            decisions.append(decision);write('selection_checks.json',decisions)
            if len(eligible)==3:
                break
        if not eligible:
            raise ValueError('No candidate preserves an interior chi peak >= .3')
        winner=eligible[0]
        write('locked_selection.json',winner)
        print(winner,flush=True)
    elif args.stage=='final':
        selected=json.loads((OUT/'locked_selection.json').read_text())
        cfg=selected['parameters'];ref=selected['reference']
        recheck=run('selected_recheck',cfg,[ref['J_ref']],p['calibration_reps'])
        validation=run('validation',cfg,[ref['J_ref']],p['validation_reps'])
        baseline=run('baseline_validation',{},[json.loads((OUT/'preliminary_reference.json').read_text())['J_ref']],p['validation_reps'])
        liquid=run('liquidity',cfg,[ref['J_ref']],p['liquidity_reps'])
        if any(f.failed.any() for f in (recheck,validation,baseline,liquid)):
            raise ValueError('A final run failed; do not omit failures')
        for row in liquid.itertuples():
            with np.load(ROOT/row.series) as z:
                if not all(np.isfinite(z[f'fvs_{q}']).all() for q in C.FVS_VOLUMES):
                    raise ValueError('Incomplete FVS depth samples; no book size issued')
        lambdas=np.column_stack([(pd.to_numeric(liquid[f'fvs_{q}'])-pd.to_numeric(liquid.spread))/q for q in C.FVS_VOLUMES])
        lam=float(lambdas.mean())
        mean,score=fit(validation,real)
        baseline_mean,baseline_loss=fit(baseline,real)
        recheck_mean,recheck_loss=fit(recheck,real)
        # Reference ATM dividend yield at S=100, initial dividend=.05 and r=.0005.
        n0=size_book(lam,mean['sigma'],r=.0005,q=.0005)
        write('selected_config.json',dict(parameters=cfg,market_config=dict(p['base'],**cfg,J=ref['J_ref']),reference=ref,
              real=real,validation=mean,validation_loss=score,baseline=baseline_mean,baseline_loss=baseline_loss,
              recheck=recheck_mean,recheck_loss=recheck_loss,book=n0,
              status='candidate_pending_team_reference_confirmation',source_hash=p['source_hash']))
        print(json.loads((OUT/'selected_config.json').read_text()),flush=True)
    elif args.stage=='stability':
        # A post-selection robustness check, never another opportunity to rank the grid.
        selected=json.loads((OUT/'locked_selection.json').read_text())
        check=dict(date='2026-12-02',purpose='Post-selection peak robustness; no reranking',
                   parameters=selected['parameters'],reps=list(range(70,80)),J_grid=p['J_grid'])
        write('stability_protocol.json',check)
        cfg=selected['parameters']
        f=run(f'sweep_s{cfg["mm_softlimit"]}_q{cfg["mm_min_quote"]}',cfg,p['J_grid'],check['reps'])
        if f.failed.any():
            raise ValueError('Selected model failed robustness sweep; inspect all runs')
        result=reference_points(f)
        write('stability_reference.json',result)
        print(result,flush=True)
    elif args.stage=='mechanism':
        s=json.loads((OUT/'selected_config.json').read_text());cfg=s['parameters'];ref=s['reference']
        jfix=ref['J_fix'] if args.mechanism_j_fix is None else args.mechanism_j_fix
        if jfix is None:
            raise ValueError('No J_fix; team review required')
        suffix='' if args.mechanism_j_fix is None else f'_j{C.j_index(jfix):02d}'
        for side in C.CONFIGS:
            label=f'mechanism{suffix}_{side}'
            f=run(label,cfg,[jfix],p['mechanism_reps'],side,s['book']['n0'])
            predictions=[]
            for row in f.itertuples():
                record=dict(seed=row.seed,side=side,failed=bool(row.failed))
                if not row.failed:
                    try:
                        stats,series=from_journal(ROOT/row.series,s['book']['lambda_fvs'])
                        record.update(stats)
                        np.savez_compressed(OUT/label/f'frey_{row.rep:02d}.npz',**series)
                    except ValueError as exc:
                        record.update(status='invalid_journal',error=str(exc))
                predictions.append(record)
            write(f'frey{suffix}_{side}.json',predictions)


if __name__=='__main__':
    main()
