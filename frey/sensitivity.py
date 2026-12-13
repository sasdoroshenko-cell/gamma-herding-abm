"""Exploratory F10 check. Run python -m frey.sensitivity after python -m frey.summary."""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1] / 'results' / 'summary'


def pooled_ratios(frame, draws=10000, seed=20261213):
    counts = frame.groupby(['size_index', 'config']).size()
    expected = pd.MultiIndex.from_product([range(5), ['none', 'short', 'long']])
    if (len(counts) != 15 or not counts.reindex(expected).eq(30).all()
            or not frame.seed.is_unique or not frame.J.eq(1).all()
            or not np.isfinite(frame.sigma).all() or not frame.sigma.gt(0).all()):
        raise ValueError('Expected 450 distinct valid F10 runs at J=1')
    rng = np.random.default_rng(seed)

    def bootstrap(x):
        return np.median(rng.choice(x, (draws, len(x))), axis=1)

    control = frame.loc[frame.config == 'none', 'sigma'].to_numpy()
    denominator = bootstrap(control)
    rows = []
    for (size, side), group in frame.groupby(['size_index', 'config']):
        if side == 'none':
            continue
        x = group.sigma.to_numpy()
        low, high = np.quantile(bootstrap(x) / denominator, [.025, .975])
        rows.append(dict(size_index=size, config=side, n_none=len(control),
                         ratio=np.median(x) / np.median(control), low=low, high=high))
    return pd.DataFrame(rows)


if __name__ == '__main__':
    pooled_ratios(pd.read_csv(ROOT / 'frey_runs.csv')).to_csv(ROOT / 'frey_pooled.csv', index=False)
