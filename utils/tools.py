import sys
import time

sys.path.append(r'C:\Users\eliab\my_prj\T-invest-autofollow-strategy\tools')

from datetime import timedelta, datetime, timezone

from tinkoff.invest import CandleInterval, Client

from utils import settings


def get_uid(ticker):
    with Client(settings.T_TOKEN) as client:
        instruments_response = client.instruments.shares()  # Получаем акции
        for instrument in instruments_response.instruments:

            if instrument.ticker == ticker:  # Замените на нужный тикер
                return instrument.uid

def get_figi(ticker):
    with Client(settings.T_TOKEN) as client:
        instruments_response = client.instruments.shares()  # Получаем акции
        for instrument in instruments_response.instruments:

            if instrument.ticker == ticker:  # Замените на нужный тикер
                return instrument.figi


def get_candles(ticker: str, to:int or datetime, interval: str, limit: int) -> list:
    try:
        with Client(settings.T_TOKEN) as client:
            response = client.market_data.get_candles(
                figi=get_figi(ticker),
                to=datetime.fromtimestamp(to / 1000),
                interval=CandleInterval.CANDLE_INTERVAL_5_MIN,
                limit=limit
            )

            candles = response.candles
            return candles
    except Exception as e:
        print(f'{e} haaaaaaae')
