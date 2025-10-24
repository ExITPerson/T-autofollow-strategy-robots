from ttech_autofollow import Client
from utils.settings import T_TOKEN, ID_STRATEGY


class TinkoffAutoFollowIntegration:
    client = Client(T_TOKEN)

    @classmethod
    def get_client(cls):
        """ Получение клиента для стратегий по токену Т-Инвестиций """
        return cls.client

    @classmethod
    def get_strategy(cls):
        """ Получение стратегии на которой будет производиться торговля"""
        try:
            strategy = next(
                (my_strategy for my_strategy in cls.client.strategy_api.get_autofollow_strategies().strategies if
                 ID_STRATEGY == my_strategy.strategy_id), None)
            return strategy
        except Exception as e:
            print(e)

    @classmethod
    def get_instrument(cls, ticker):
        """ Получение информации об акции по тикеру """
        instrument = next(
            (instrument for instrument in cls.client.instrument_api.get_autofollow_instruments().instruments if
             instrument.ticker == ticker), None)
        return instrument

    @classmethod
    def get_client_t_invest(cls):
        from tinkoff.invest import Client
        client = Client(T_TOKEN)
        return client

