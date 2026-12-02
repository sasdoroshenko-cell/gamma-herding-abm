"""Shape-only calibration; match the population excess convention in run_summary.

"""
import numpy as np

TARGETS = ('acf_abs_mean_1_20', 'kurtosis')


def log_returns(prices):
    p = np.asarray(prices, dtype=float)
    if p.ndim != 1 or len(p) < 52 or not np.isfinite(p).all() or np.any(p <= 0):
        raise ValueError('Need at least 52 finite positive prices')
    return np.diff(np.log(p))


def acf(x, lags=50):
    x = np.asarray(x, dtype=float)
    if len(x) <= lags or not np.isfinite(x).all():
        raise ValueError('Invalid or too short ACF input')
    x = x - x.mean()
    denominator = x @ x
    if denominator <= 0:
        raise ValueError('ACF undefined for a constant series')
    return np.array([1.] + [x[:-k] @ x[k:] / denominator for k in range(1, lags+1)])


def moments(prices):
    r = log_returns(prices)
    return dict(n_returns=len(r), sigma=float(r.std(ddof=1)),
                kurtosis=float(np.mean((r-r.mean())**4)/r.var()**2-3),
                acf_abs_mean_1_20=float(acf(abs(r))[1:21].mean()),
                zero_return_share=float(np.mean(r == 0)), acf1=float(acf(r)[1]))


def loss(model, real):
    a = np.array([model[k] for k in TARGETS])
    b = np.array([real[k] for k in TARGETS])
    if not np.isfinite(a).all() or not np.isfinite(b).all() or np.any(abs(b) < 1e-8):
        raise ValueError('Nonfinite moments or near-zero target')
    return float(np.sum(((a-b)/abs(b))**2))


def reference_points(frame):
    """Amendment 1: LEFT of mean-chi peak, chi <= half maximum, fallback J=0."""
    mean = frame.groupby('J')[['chi', 'mean_abs_m']].mean().sort_index()
    if not np.isfinite(mean.to_numpy()).all():
        raise ValueError('Incomplete reference sweep')
    peak = float(mean.chi.idxmax())
    low = mean.index[(mean.index < peak) & (mean.chi <= .5*mean.chi.max())]
    high = mean.index[mean.mean_abs_m >= .8]
    return dict(J_ref=float(max(low)) if len(low) else 0.,
                J_fix=float(min(high)) if len(high) else None,
                chi_peak=peak, eligible=.3 <= peak < float(mean.index.max()))
