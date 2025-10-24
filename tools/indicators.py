import time
import numpy as np
import pandas as pd
from datetime import datetime, timezone, timedelta
from scipy.stats import zscore

from utils import settings
from utils.tools import get_candles


def get_historical_data(ticker, interval, total_bars=100000):

    limit = 1000
    data = []
    end_time = datetime.now(timezone.utc)
    try:
        while len(data) < total_bars:
            bars_to_fetch = min(limit, total_bars - len(data))

            try:
                candles = get_candles(ticker=ticker, to=end_time, interval="5", limit=limit)
            except Exception as e:
                print(f'Ошибка T-Invest API: {e}')
                break

            if not candles:
                break

            candles_list = []
            for candle in candles:
                candles_list.append({
                    "time": candle.time.isoformat(),
                    "open": candle.open.units + candle.open.nano / 1e9,
                    "high": candle.high.units + candle.high.nano / 1e9,
                    "low": candle.low.units + candle.low.nano / 1e9,
                    "close": candle.close.units + candle.close.nano / 1e9,
                    "volume": candle.volume,
                })

            data = candles_list + data
            end_time = datetime.strptime(candles_list[-1]['time'], '%Y-%m-%dT%H:%M:%S%z') - timedelta(minutes=1)
            time.sleep(0.2)

        df = pd.DataFrame(data, columns=[
            'time', 'open', 'high', 'low', 'close', 'volume'
        ])
        df['time'] = pd.to_datetime(df['time'], unit='ms')
        df[['open', 'high', 'low', 'close']] = df[['open', 'high', 'low', 'close']].astype(float)
        df = df.drop_duplicates('timestamp').sort_values('timestamp').reset_index(drop=True)
        return df
    except Exception as e:
        print(e)

def compute_rsi(df, period=450):
    try:
        delta = df['close'].diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)
        avg_gain = gain.rolling(period, min_periods=1).mean()
        avg_loss = loss.rolling(period, min_periods=1).mean()
        rs = avg_gain / avg_loss
        df['RSI'] = 100 - (100 / (1 + rs))
        df['RSI'] = df['RSI'].fillna(method='bfill')
        return df
    except Exception as e:
        print(e)

def compute_csc(df, min_cluster, bull_quant, bear_quant):
    try:
        bull_thr = df['CSI'].quantile(bull_quant)
        bear_thr = df['CSI'].quantile(bear_quant)

        df['sentiment'] = np.where(df['CSI'] >= bull_thr, 'bull',
                            np.where(df['CSI'] <= bear_thr, 'bear', 'neutral'))
        df['cluster_id'] = pd.Series(dtype='object')
        curr_type, curr_start, length = None, None, 0

        for i, s in df['sentiment'].items():
            if s == curr_type and s in ['bull', 'bear']:
                length += 1
            else:
                if curr_type in ['bull', 'bear'] and length >= min_cluster:
                    df.loc[curr_start:i-1, 'cluster_id'] = f"{curr_type}_{curr_start}"
                if s in ['bull', 'bear']:
                    curr_type, curr_start, length = s, i, 1
                else:
                    curr_type, length = None, 0

        if curr_type in ['bull', 'bear'] and length >= min_cluster:
            df.loc[curr_start:df.index[-1], 'cluster_id'] = f"{curr_type}_{curr_start}"

        return df
    except Exception as e:
        print(e)

def compute_bollinger(df):
    try:
        df['ma'] = df['close'].rolling(settings.bb_period).mean()
        df['std'] = df['close'].rolling(settings.bb_period).std()
        df['upper'] = df['ma'] + settings.bb_std * df['std']
        df['lower'] = df['ma'] - settings.bb_std * df['std']
        return df
    except Exception as e:
        print(e)

def get_csi(df):
    try:
        body = (df['close'] - df['open']).abs()
        rng = (df['high'] - df['low']).replace(0, np.nan)
        body_ratio = body / rng
        direction = np.where(df['close'] > df['open'], 1, -1)
        vol_score = df['volume'] / df['volume'].rolling(50).max()
        range_z = zscore(df['high'] - df['low']).clip(-3, 3)

        tr = pd.DataFrame({
            'hl': df['high'] - df['low'],
            'hc': (df['high'] - df['close'].shift(1)).abs(),
            'lc': (df['low'] - df['close'].shift(1)).abs()
        }).max(axis=1)

        atr = tr.rolling(14).mean().bfill()
        df['CSI'] = direction * (0.5 * body_ratio + 0.3 * vol_score + 0.2 * range_z) / atr
        return df
    except Exception as e:
        print(e)




