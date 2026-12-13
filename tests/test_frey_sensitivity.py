import pandas as pd
import pytest

from frey.sensitivity import ROOT, pooled_ratios


def test_common_control():
    frame = pd.read_csv(ROOT / 'frey_runs.csv')
    result = pooled_ratios(frame, draws=500)
    assert len(result) == 10 and result.n_none.eq(150).all()
    point = result.query("size_index == 3 and config == 'short'").iloc[0]
    assert point.ratio == pytest.approx(0.82994352)
    with pytest.raises(ValueError):
        pooled_ratios(frame.iloc[1:])
    with pytest.raises(ValueError):
        pooled_ratios(frame.assign(seed=1))
