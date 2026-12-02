"""Replay full experiment rows to obtain enriched F10 journals at every book size.

The upstream sweep saves series only for the base book. This explicit replay preserves its
seed, parameters and selected valid replications, and verifies every original scalar result.
"""
import argparse
from pathlib import Path
import math
from experiments import run_sweep as rs, config as C


def export(summary, folder, j_index, workers=4):
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
    rows=[r for r in rs.read_rows(summary) if r['j_index']==j_index]
    if not rows or any(r['seed']>=C.DEBUG_SEED_OFFSET for r in rows):
        raise ValueError('Expected full experiment rows at the final J_fix')
    selected=[]
    for size in range(len(C.SIZE_FACTORS)):
        for side in ('short','long'):
            valid=sorted([r for r in rows if r['size_index']==size and r['config']==side and r['failed_at']==''],key=lambda r:r['rep'])[:30]
            if len(valid)!=30:
                raise ValueError(f'{side}, size {size}: insufficient valid runs; no complete F10')
            selected.extend(valid)
    tasks=[]
    for r in selected:
        path=folder/f'{r["config"]}_s{r["size_index"]}_j{j_index:02d}_r{r["rep"]:02d}.npz'
        t=rs.Task(**{k:r[k] for k in ('config','size_index','j_index','rep','J','book','steps','burn_in','seed','overrides')},series_path=str(path))
        if t.model!=r['model']:
            raise ValueError('Current BASE differs from the original experiment; restore its frozen config')
        tasks.append(t)
    path=folder/'replayed.csv'
    rs.run_tasks(tasks,str(path),workers=workers)
    original={tuple(r[k] for k in rs.KEY):r for r in selected}
    for actual in rs.read_rows(path):
        key=tuple(actual[k] for k in rs.KEY)
        expected=original[key]
        if actual['failed_at']!=expected['failed_at']:
            raise ValueError(f'Replay changed failure status: {key}')
        for field in ('sigma','chi','kappa','spread','fvs_10','fvs_20','fvs_50','dealer_gamma'):
            a,b=float(actual[field]),float(expected[field])
            if not ((math.isnan(a) and math.isnan(b)) or math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-12)):
                raise ValueError(f'Replay changed {field}: {key}; do not use these journals')
    print(f'Verified {len(selected)} replayed full runs; journals in {folder}')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--summary',required=True);p.add_argument('--out',required=True)
    p.add_argument('--j-index',required=True,type=int);p.add_argument('--workers',default=4,type=int)
    a=p.parse_args();export(a.summary,a.out,a.j_index,a.workers)


if __name__=='__main__':
    main()
