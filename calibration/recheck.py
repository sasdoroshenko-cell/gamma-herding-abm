"""One fixed-parameter recheck after A supplies the final J_ref; no grid reselection.

Run python -m calibration.recheck --j-ref VALUE --workers 4.
"""
import argparse
import json
import numpy as np
from experiments import config as C
from calibration import run as cal
from frey.feedback import size_book


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--j-ref',required=True,type=float);ap.add_argument('--workers',default=4,type=int)
    args=ap.parse_args();C.j_index(args.j_ref)
    p=cal.protocol();selected=json.loads((cal.OUT/'selected_config.json').read_text())
    request=dict(J_ref=args.j_ref,parameters=selected['parameters'],purpose='One team-reference recheck; fixed parameters, no reranking')
    lock=cal.OUT/'team_reference_request.json'
    if lock.exists() and json.loads(lock.read_text())!=request:
        raise ValueError('A different final reference was already checked; review and journal another change explicitly')
    cal.write('team_reference_request.json',request)
    shape=cal.execute('team_shape_recheck',p,selected['parameters'],[args.j_ref],p['calibration_reps'],args.workers)
    liquid=cal.execute('team_liquidity_recheck',p,selected['parameters'],[args.j_ref],p['liquidity_reps'],args.workers)
    if shape.failed.any() or liquid.failed.any():
        raise ValueError('Team-reference recheck failed; inspect records, do not omit failures')
    for r in liquid.itertuples():
        with np.load(cal.ROOT/r.series) as z:
            if not all(np.isfinite(z[f'fvs_{q}']).all() for q in C.FVS_VOLUMES):
                raise ValueError('Incomplete FVS samples')
    lam=float(np.column_stack([(liquid[f'fvs_{q}']-liquid.spread)/q for q in C.FVS_VOLUMES]).mean())
    mean,score=cal.fit(shape,selected['real'])
    result=dict(**request,moments=mean,loss=score,book=size_book(lam,mean['sigma']),
                status='Rechecked at supplied team reference; send book to C and journal before freezing config-v1')
    cal.write('team_reference_result.json',result)
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
