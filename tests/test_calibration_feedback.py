"""Independent checks for amendment-1 calibration and discrete feedback diagnostics."""
from dataclasses import replace
from types import SimpleNamespace
import numpy as np
import pandas as pd
import pytest
from scipy.stats import kurtosis
from statsmodels.tsa.stattools import acf as reference_acf
from AgentBasedModel.agents import ExchangeAgent, Random
from experiments import run_sweep as rs
from experiments.measures import dealer_stats
from calibration.moments import moments,acf,loss,reference_points
from frey.feedback import impact,multiplier,size_book,from_journal


def test_shape_conventions_match_independent_libraries_and_ignore_scale():
    r=np.random.default_rng(42).standard_t(5,1000)*.001
    prices=100*np.exp(np.r_[0,np.cumsum(r)])
    m=moments(prices)
    assert m['kurtosis']==pytest.approx(kurtosis(r,fisher=True,bias=True))
    assert acf(abs(r))==pytest.approx(reference_acf(abs(r),nlags=50,fft=False))
    assert loss(m,dict(m,sigma=m['sigma']*10))==0
    with pytest.raises(ValueError):
        moments(np.r_[prices[:-1],0])


def test_amended_reference_is_left_half_peak_not_magnetisation():
    frame=pd.DataFrame(dict(J=[0,.1,.2,.3,.4],chi=[1,2,3,7,5],mean_abs_m=[.4,.5,.6,.7,.9]))
    ref=reference_points(frame)
    assert ref==dict(J_ref=.2,J_fix=.4,chi_peak=.3,eligible=True)
    frame['chi']=[4,5,7,6,3]
    assert reference_points(frame)['J_ref']==0
    assert not reference_points(frame)['eligible']


def test_turnover_counts_opposing_executions_before_netting():
    import random
    random.seed(3)
    exchange=ExchangeAgent()
    trader=Random(exchange,10000)
    trader._buy_market(3);trader._sell_market(3)
    assert exchange.pop_flow()['Random']==0
    assert exchange.pop_gross_flow()['Random']==6
    assert exchange.pop_gross_flow()=={}
    info=SimpleNamespace(flows=[{'Dealer':0,'Random':2}],
                         gross_flows=[{'Dealer':8,'Random':2}],prices=[100])
    stats=dealer_stats(SimpleNamespace(simulator=SimpleNamespace(info=info),dealers=[]),0,1)
    assert stats['dealer_share']==.8
    assert stats['dealer_share_net_proxy']==0


def test_integer_overrides_and_saved_journal(tmp_path):
    assert isinstance(rs.parse_overrides('n_random=12')['n_random'],int)
    with pytest.raises(ValueError):
        rs.parse_overrides('n_random=12.5')
    path=tmp_path/'one.npz'
    task=rs.make_task('none',2,2,80,0,steps=160,burn_in=60,debug=True,series_path=str(path))
    row=rs.simulate(task)
    assert row['failed_at']==''
    with np.load(path) as z:
        assert len(z['price'])==len(z['dealer_gamma'])==len(z['gross_volume'])==160
        assert np.array_equal(z['fvs_steps'],np.arange(60,160,10))
        assert z['dealer_gross_volume'].sum()==0
        assert np.mean(z['fvs_20'])==pytest.approx(row['fvs_20'])


def test_frey_analytic_gain_and_invalid_regime():
    assert impact([[1.2,1.4,2.]], [1.])==pytest.approx([.02])
    assert multiplier(.02,-10)==pytest.approx(1.25)
    assert multiplier(.02,10)==pytest.approx(1/1.2)
    with pytest.raises(ValueError):
        multiplier(.02,-50)
    with pytest.raises(ValueError):
        impact([[np.nan,1,1]],[1])
    book=size_book(.001,.001)
    assert book['T']==32.5 and book['sigma_used']==.003 and book['n0']%12==0
    assert book['achieved_strength']==pytest.approx(.2,abs=.003)


def test_frey_journal_alignment_and_no_silent_unstable_step_drop(tmp_path):
    path=tmp_path/'journal.npz'
    contents=dict(failed=False,burn_in=2,dealer_gamma=[0,0,-10,-10,-10,-10],
                  fvs_steps=[2,4],fvs_spread=[1.,1.],fvs_10=[1.2,1.4],fvs_20=[1.4,1.8],fvs_50=[2.,3.])
    np.savez(path,**contents)
    report,series=from_journal(path,.02)
    assert report['predicted_ratio_mean_M']==pytest.approx(1.25)
    assert report['predicted_ratio_rms_M']==pytest.approx(1.25)
    assert series['lambda_measured']==pytest.approx([.02,.02,.04,.04])
    # Exact constant-M synthetic shocks: standard deviation scales by M.
    shock=np.random.default_rng(1).normal(size=1000)
    assert (shock*1.25).std()/shock.std()==pytest.approx(report['predicted_ratio_rms_M'])
    contents['dealer_gamma']=[0,0,-10,-50,-10,-10]
    np.savez(path,**contents)
    report,_=from_journal(path,.02)
    assert report['status']=='invalid_local_feedback' and report['invalid_steps']==1
    assert report['predicted_ratio_mean_M'] is None


def test_f10_uses_full_seed_stream_and_retains_invalid_predictions(tmp_path,monkeypatch):
    from frey.compare import compare
    from experiments import config as C
    monkeypatch.setattr(C,'SIZE_FACTORS',(1.,))
    rows=[]
    for side,gamma,gain in [('none',0,1),('short',-10,1.25),('long',10,1/1.2)]:
        for rep in range(30):
            rows.append(dict(config=side,model='test',size_index=0,j_index=11,rep=rep,
                             seed=C.seed(side,0,11,rep),failed_at=np.nan,sigma=gain))
            if side!='none':
                np.savez(tmp_path/f'{side}_s0_j11_r{rep:02d}.npz',failed=False,burn_in=0,
                         dealer_gamma=[gamma,gamma],fvs_steps=[0],fvs_spread=[1.],
                         fvs_10=[1.2],fvs_20=[1.4],fvs_50=[2.])
    frame=pd.DataFrame(rows)
    result=compare(frame,tmp_path,11,120,.02,tmp_path/'out')
    assert result.observed_ratio.to_numpy()==pytest.approx(result.predicted_ratio.to_numpy())
    # One singular prediction must not remove its observed sigma or its group.
    path=tmp_path/'short_s0_j11_r00.npz'
    with np.load(path) as z:
        values=dict(z)
    values['dealer_gamma']=[-50,-10];np.savez(path,**values)
    result=compare(frame,tmp_path,11,120,.02,tmp_path/'out')
    assert result.iloc[0].invalid_prediction_runs==1
    assert np.isnan(result.iloc[0].predicted_ratio)
    assert result.iloc[0].observed_ratio==pytest.approx(1.25)
    frame.seed+=C.DEBUG_SEED_OFFSET
    with pytest.raises(ValueError,match='full experiment seeds'):
        compare(frame,tmp_path,11,120,.02,tmp_path/'out')


def test_f10_refuses_insufficient_valid_replications(tmp_path):
    from frey.compare import compare
    frame=pd.DataFrame([dict(config='short',model='test',size_index=0,j_index=11,rep=0,
                             seed=1001100,failed_at=np.nan,sigma=.001)])
    with pytest.raises(ValueError,match='no complete F10'):
        compare(frame,tmp_path,11,120,.02,tmp_path/'out')


def test_calibration_resume_analyses_only_requested_seed_subset(tmp_path,monkeypatch):
    from dataclasses import asdict
    from calibration import run as cal
    monkeypatch.setattr(cal,'OUT',tmp_path)
    monkeypatch.setattr(cal,'ROOT',tmp_path)
    p=dict(base=asdict(rs.C.BASE),steps=160,burn_in=60)
    both=cal.execute('cache',p,{},[0.],[70,71],1)
    assert len(both)==2
    one=cal.execute('cache',p,{},[0.],[70],1)
    assert one.rep.tolist()==[70]
    assert len(rs.read_rows(str(tmp_path/'cache/runs.csv')))==2
    assert np.isfinite(one.chi.iloc[0])
