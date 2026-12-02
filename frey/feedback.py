"""Discrete local feedback diagnostics, not a solution of Frey's nonlinear PDE.

Units: price/lot for lambda, lots/price for signed aggregate gamma.
"""
import argparse
import json
from pathlib import Path
import numpy as np
from options import straddle_gamma


def impact(fvs, spread, quantities=(10,20,50)):
    fvs, spread = np.asarray(fvs,float), np.asarray(spread,float)
    if fvs.shape[-1] != len(quantities) or not np.isfinite(fvs).all() or not np.isfinite(spread).all():
        raise ValueError('Missing depth/spread: no silent removal of invalid samples')
    return np.mean((fvs - np.expand_dims(spread,-1))/np.asarray(quantities),axis=-1)


def multiplier(lam, gamma):
    lam,gamma=np.broadcast_arrays(np.asarray(lam,float),np.asarray(gamma,float))
    if not np.isfinite(lam).all() or not np.isfinite(gamma).all() or np.any(lam<0):
        raise ValueError('Invalid impact or gamma')
    den=1+lam*gamma
    if np.any(den<=0):
        raise ValueError('Local feedback singular/unstable: 1 + lambda*Gamma <= 0')
    return 1/den


def size_book(lam, sigma, r=.0005, q=.0005):
    if not np.isfinite([lam,sigma,r,q]).all() or lam<=0 or sigma<=0:
        raise ValueError('Finite positive lambda and sigma required')
    vol=max(float(sigma),.003)
    gamma=straddle_gamma(100.,100.,32.5,r,q,vol)
    raw=.2/(lam*gamma)
    n0=int(12*np.floor(raw/12+.5))
    if n0<12:
        raise ValueError('Rounded book below one straddle per dealer')
    return dict(n0=n0,unrounded=raw,lambda_fvs=float(lam),sigma_model=float(sigma),
                sigma_used=vol,S=100.,K=100.,T=32.5,r=r,q=q,gamma_straddle=gamma,
                target_strength=.2,achieved_strength=lam*n0*gamma)


def from_journal(journal, baseline_lambda=None):
    """Read enriched run_sweep NPZ. Gamma is already the sum of all dealers' signed books.

    With baseline_lambda: use the externally measured NONE impact for predictions.
    Otherwise use contemporaneous impact as a descriptive within-run diagnostic.
    FVS is observed every 10 steps; carry each sample forward, never interpolate using future books.
    Any invalid sample or unstable step invalidates the run's aggregate prediction.
    """
    with np.load(journal) as z:
        if bool(z['failed']):
            raise ValueError('Failed run: no complete prediction')
        start=int(z['burn_in'])
        gamma=np.asarray(z['dealer_gamma'],float)[start:]
        steps=np.arange(start,start+len(gamma))
        sampled=impact(np.column_stack([z[f'fvs_{q}'] for q in (10,20,50)]),z['fvs_spread'])
        sample_steps=z['fvs_steps']
        indexes=np.searchsorted(sample_steps,steps,side='right')-1
        if np.any(indexes<0):
            raise ValueError('No lagged liquidity sample for some steps')
        measured=sampled[indexes]
        lam=measured if baseline_lambda is None else np.full(len(gamma),baseline_lambda)
        if not len(gamma) or not np.isfinite(gamma).all() or not np.isfinite(lam).all() or np.any(lam<0):
            raise ValueError('Missing/invalid gamma or impact')
        den=1+lam*gamma
        invalid=den<=0
        m=np.full(len(gamma),np.nan)
        m[~invalid]=1/den[~invalid]
        summary=dict(status='invalid_local_feedback' if invalid.any() else 'ok',
                     invalid_steps=int(invalid.sum()),steps=len(gamma),
                     impact_mode='contemporaneous_diagnostic' if baseline_lambda is None else 'external_none_prediction',
                     predicted_ratio_mean_M=None if invalid.any() else float(m.mean()),
                     predicted_ratio_rms_M=None if invalid.any() else float(np.sqrt(np.mean(m*m))),
                     assumption='Mean M is a local heuristic; RMS M assumes exogenous zero-mean shocks independent of M.')
        return summary,dict(step=steps,lambda_measured=measured,lambda_used=lam,gamma=gamma,M=m,invalid=invalid)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('journal',type=Path)
    parser.add_argument('--baseline-lambda',type=float)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    result,series=from_journal(args.journal,args.baseline_lambda)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
    np.savez_compressed(args.out.with_suffix('.npz'),**series)
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
