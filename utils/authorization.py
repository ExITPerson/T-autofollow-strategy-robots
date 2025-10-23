from ttech_autofollow import Client
import os
from dotenv import load_dotenv

load_dotenv(override=True)

class TinkoffAutoFollowIntegration:

    client = Client(os.getenv('T-TOKEN'))
    strategy = next(
        (my_strategy for my_strategy in client.strategy_api.get_autofollow_strategies().strategies if
         os.getenv('ID_STRATEGY') == my_strategy.strategy_id), None)

    def get_client(self):
        """ Получение клиента по токену Т-Инвестиций """
        return self.client

    def get_strategy(self):
        """ Получение стратегии на которой будет производиться торговля"""
        return self.strategy

    def get_instrument(self, ticker):
        """ Получение информации об акции по тикеру """
        instrument = next(
            (instrument for instrument in self.client.instrument_api.get_autofollow_instruments().instruments if
             instrument.ticker == ticker), None)
        return instrument

