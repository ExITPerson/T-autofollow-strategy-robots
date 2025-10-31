import time
import numpy as np
import pandas as pd
import datetime
from datetime import datetime, timezone

import pytz

from tools.indicators import get_historical_data
from utils import settings
from utils.settings import TICKER, INTERVAL, T_TOKEN
from ttech_autofollow import Client

from utils.tools import get_candles


def fetch_candles_paged(ticker=TICKER, interval=INTERVAL, total_bars=60000, client=None):
    if client is None:
        client = Client(T_TOKEN)

    limit = 1000
    data = []
    end_time = None

    while len(data) < total_bars:
        bars_to_fetch = min(limit, total_bars - len(data))

        try:
            candles = get_candles(ticker=ticker, to=int(datetime.now(pytz.timezone('Europe/Moscow')).timestamp()) * 1000, interval=interval, limit=bars_to_fetch)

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
        dt = datetime.fromisoformat(candles_list[0]['time'])
        end_time = (dt.timestamp() * 1000) - 1
        time.sleep(0.2)

    df = pd.DataFrame(data, columns=[
        'time', 'open', 'high', 'low', 'close', 'volume'
    ])
    df['time'] = pd.to_datetime(df['time'])
    df[['open', 'high', 'low', 'close']] = df[['open', 'high', 'low', 'close']].astype(float)
    df = df.drop_duplicates('time').sort_values('time').reset_index(drop=True)
    return df


def get_last_closed_candle():
    df = get_historical_data(total_bars=50000)
    last_candle = df.iloc[-2]
    now = datetime.now(pytz.timezone('Europe/Moscow'))

    if (now - (last_candle['time'].to_pydatetime()).astimezone(pytz.timezone('Europe/Moscow'))).total_seconds() >= 300:
        return last_candle.to_frame().T
    else:
        print("Свеча еще не закрыта. Пропускаем")
        return None



