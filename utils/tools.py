import sys
sys.path.append(r'C:\Users\eliab\my_prj\T-invest-autofollow-strategy\tools')

from datetime import timedelta, datetime, timezone

from tinkoff.invest import CandleInterval, Client

from utils import settings


def get_figi(ticker):
    with Client(settings.T_TOKEN) as client:
        instruments_response = client.instruments.shares()  # Получаем акции
        for instrument in instruments_response.instruments:

            if instrument.ticker == ticker:  # Замените на нужный тикер
                return instrument.figi

def get_candles(ticker: str, to: datetime, interval: str, limit: int) -> list:
    try:
        from_ = to - timedelta(minutes=1000)

        with Client(settings.T_TOKEN) as client:
            response = client.market_data.get_candles(
                figi=get_figi(ticker),
                from_=from_,
                to=datetime.strptime('2025-10-24T20:49:00+00:00', '%Y-%m-%dT%H:%M:%S%z'),
                interval=CandleInterval.CANDLE_INTERVAL_5_MIN,
                limit=limit
            )

            candles = response.candles
            return candles
    except Exception as e:
        print(e)