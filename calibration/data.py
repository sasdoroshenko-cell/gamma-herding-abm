"""Yahoo S&P 500 daily close snapshot."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import urllib.request
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
URL = ('https://query1.finance.yahoo.com/v8/finance/chart/%5EGSPC'
       '?period1=1420156800&period2=1735689600&interval=1d')


def parse_yahoo(payload):
    obj = json.loads(payload)
    if obj['chart'].get('error'):
        raise ValueError(obj['chart']['error'])
    result = obj['chart']['result'][0]
    if result['meta']['symbol'] != '^GSPC':
        raise ValueError('Unexpected symbol')
    dates = [datetime.fromtimestamp(t, ZoneInfo('America/New_York')).date().isoformat()
             for t in result['timestamp']]
    values = result['indicators']['quote'][0]['close']
    frame = pd.DataFrame({'date': dates, 'close': values})
    frame = frame.loc[frame.date.between('2015-01-02', '2024-12-31')].reset_index(drop=True)
    validate_prices(frame)
    if frame.date.iloc[0] != '2015-01-02' or frame.date.iloc[-1] != '2024-12-31':
        raise ValueError('The requested period is incomplete')
    if len(frame) < 2400:
        raise ValueError('Unexpectedly few daily observations')
    return frame


def validate_prices(frame):
    if len(frame) < 2 or frame.date.duplicated().any() or not frame.date.is_monotonic_increasing:
        raise ValueError('Dates must be unique and strictly increasing')
    p = np.asarray(frame.close, dtype=float)
    if not np.isfinite(p).all() or (p <= 0).any():
        raise ValueError('Missing, nonfinite or nonpositive close: no silent interpolation/drop')


def prepare(raw_path=None):
    folder = ROOT / 'data' / 'raw'
    folder.mkdir(parents=True, exist_ok=True)
    if raw_path:
        payload = Path(raw_path).read_bytes()
    else:
        request = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(request, timeout=60) as response:
            payload = response.read()
    frame = parse_yahoo(payload)
    (folder / 'gspc_yahoo.json').write_bytes(payload)
    path = folder / 'gspc_2015_2024.csv'
    frame.to_csv(path, index=False)
    meta = dict(instrument='S&P 500 price index', symbol='^GSPC', source='Yahoo Finance',
                source_url=URL, landing_page='https://finance.yahoo.com/quote/%5EGSPC/history/',
                retrieved_at_utc=datetime.now(timezone.utc).isoformat(),
                first_date=frame.date.iloc[0], last_date=frame.date.iloc[-1], n_prices=len(frame),
                field='close (not total return; no dividends added)', frequency='daily trading observations',
                raw_sha256=hashlib.sha256(payload).hexdigest(),
                csv_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                missing_policy='reject nonfinite prices; no filling of holidays/weekends')
    (folder / 'metadata.json').write_text(json.dumps(meta, indent=2))
    return meta


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-json', type=Path, help='Import an already downloaded raw Yahoo response')
    args = parser.parse_args()
    print(json.dumps(prepare(args.from_json), indent=2))


if __name__ == '__main__':
    main()
