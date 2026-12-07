"""Independent checks of the summary-based F10 estimand, sample rules and failures."""
import numpy as np
import pandas as pd
import pytest

from experiments import config as C
from frey.summary import select_runs, summarize


def synthetic_sweep():
    rows = []
    for size, factor in enumerate(C.SIZE_FACTORS):
        for side, sign in [('short', -1), ('none', 0), ('long', 1)]:
            gamma = sign * 25 * factor
            gain = 1 / (1 + C.LAMBDA * gamma)
            for rep in range(60 if size == C.BASE_SIZE else 30):
                rows.append(dict(config=side, size_index=size, j_index=C.j_index(C.J_FIX),
                                 rep=rep, J=C.J_FIX, book=C.book_size(side,size,C.N0),
                                 steps=C.STEPS, burn_in=C.BURN_IN,
                                 seed=C.seed(side,size,C.j_index(C.J_FIX),rep),
                                 model=C.model_id(C.BASE), failed_at=np.nan,
                                 sigma=.001*gain if rep<30 else 9.,
                                 dealer_gamma=gamma if rep<30 else sign*9999))
    return pd.DataFrame(rows)


def test_constant_gamma_and_constant_sigma_ratio_match_analytic_frey():
    result, selected, failures = summarize(synthetic_sweep(), n_boot=100)
    assert len(result)==10 and len(selected)==450 and failures.empty
    assert selected.rep.max()==29  # no contamination from the other 30 main replications
    assert result.observed_ratio.to_numpy()==pytest.approx(result.frey_M.to_numpy())
    assert result.ci_low.to_numpy()==pytest.approx(result.observed_ratio.to_numpy())
    assert result.ci_high.to_numpy()==pytest.approx(result.observed_ratio.to_numpy())


def test_median_gamma_plugin_is_not_average_of_multipliers():
    frame=synthetic_sweep()
    chosen=(frame['config']=='short') & frame.size_index.eq(0)
    gamma=np.r_[np.full(15,-10.),np.full(15,-100.)]
    frame.loc[chosen,'dealer_gamma']=gamma
    result,_,_=summarize(frame,n_boot=100)
    row=result.loc[(result['config']=='short') & result.size_index.eq(0)].iloc[0]
    assert row.frey_M==pytest.approx(1/(1+C.LAMBDA*np.median(gamma)))
    assert abs(row.frey_M-np.mean(1/(1+C.LAMBDA*gamma)))>1e-4


def test_failures_kept_and_replacement_order_is_at_j_fix():
    frame=synthetic_sweep()
    key=(frame['config']=='short') & frame.size_index.eq(2) & frame.rep.eq(0)
    frame.loc[key,'failed_at']=999
    selected, failures=select_runs(frame)
    reps=selected.loc[(selected['config']=='short') & selected.size_index.eq(2),'rep']
    assert reps.tolist()==list(range(1,31)) and len(failures)==1
    # A failure elsewhere in the J curve does not disqualify a valid J_fix observation.
    extra=frame.loc[key].copy()
    extra['j_index']=0;extra['J']=0.;extra['seed']=C.seed('short',2,0,0)
    frame.loc[key,'failed_at']=np.nan
    selected, failures=select_runs(pd.concat([frame,extra],ignore_index=True))
    assert len(failures)==1
    assert selected.loc[(selected['config']=='short') & selected.size_index.eq(2),'rep'].min()==0


@pytest.mark.parametrize('kind',['debug','duplicate','missing','bad_sigma','bad_gamma','bad_book','other_model'])
def test_incompatible_or_incomplete_inputs_are_rejected(kind):
    frame=synthetic_sweep()
    if kind=='debug': frame.loc[0,'seed']+=C.DEBUG_SEED_OFFSET
    if kind=='duplicate': frame=pd.concat([frame,frame.iloc[[0]]],ignore_index=True)
    if kind=='missing': frame=frame.iloc[1:]
    if kind=='bad_sigma': frame.loc[0,'sigma']=np.nan
    if kind=='bad_gamma': frame.loc[0,'dealer_gamma']=np.nan
    if kind=='bad_book': frame.loc[0,'book']+=1
    if kind=='other_model': frame['model']='other'
    with pytest.raises(ValueError):
        select_runs(frame)


def test_singular_gamma_does_not_remove_observed_ratio():
    frame=synthetic_sweep()
    frame.loc[0,'dealer_gamma']=-1/C.LAMBDA
    result, selected, _=summarize(frame,n_boot=100)
    row=result.iloc[0]
    assert row.invalid_prediction_runs==1 and np.isnan(row.frey_M)
    assert np.isfinite(row.observed_ratio) and len(selected)==450


def test_real_data_uses_30_runs_and_reports_all_three_failures():
    from frey.summary import ROOT
    frame=pd.read_csv(ROOT/'results/summary/sweep.csv')
    result, selected, failures=summarize(frame,n_boot=100)
    assert len(selected)==450 and len(failures)==3
    assert not failures.J.eq(C.J_FIX).any()
    for row in result.itertuples():
        a=selected.loc[(selected['config']==row.config)&selected.size_index.eq(row.size_index)]
        b=selected.loc[(selected['config']=='none')&selected.size_index.eq(row.size_index)]
        assert row.observed_ratio==pytest.approx(np.median(a.sigma)/np.median(b.sigma))
        assert row.frey_M==pytest.approx(1/(1+C.LAMBDA*np.median(a.dealer_gamma)))
