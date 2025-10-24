import numpy as np

from utils import settings


def check_signal_row(row, prev_row):
    try:
        if np.isnan(row['lower']) or np.isnan(prev_row['CSI']) or np.isnan(row['CSI']):
            return None
        cluster = row['cluster_id']
        if not isinstance(cluster, str):
            return None

        long_cond = (
            row['close'] < row['lower'] and
            row['CSI'] > 0 and row['CSI'] > prev_row['CSI'] and
            cluster.startswith('bull') and row['RSI'] < settings.config['rsi']
        )
        short_cond = (
            row['close'] > row['upper'] and
            row['CSI'] < 0 and row['CSI'] < prev_row['CSI'] and
            cluster.startswith('bear') and row['RSI'] > (100 - settings.config['rsi'])
        )

        if long_cond:
            return 'buy'
        elif short_cond:
            return 'sell'
        return None
    except Exception as e:
        print(e)
