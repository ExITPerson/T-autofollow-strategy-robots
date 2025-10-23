from python_autofollow import Client

class TinkoffAutoFollowIntegration:

    def __init__(self, token, id_strategy):
        self.client = Client(token)
        self.strategy = next((my_strategy for my_strategy in client.strategy_api.get_autofollow_strategies().strategies if id_strategy == my_strategy.strategy_id), None)
