from utils import settings
from ttech_autofollow import Client

from utils.settings import T_TOKEN, TICKER


def get_created_at_position():
    with Client(settings.T_TOKEN) as client:
        strategy = next(
                (my_strategy for my_strategy in client.strategy_api.get_autofollow_strategies().strategies if
                 settings.ID_STRATEGY == my_strategy.strategy_id), None)

        response = client.strategy_api.get_autofollow_portfolio_position(
            strategy_id=strategy.strategy_id,
        )
        for position in response.positions:
            if position.ticker == settings.TICKER:
                return position.to_dict()


def get_stop_loss():
    with Client(T_TOKEN) as client:
        list_strategies = client.strategy_api.get_autofollow_strategies()
        # выводим список отложенных сигналов для каждой стратегии ведущего
        for strategy in list_strategies.strategies:
            print(f"Стратегия {strategy.title} (id: {strategy.strategy_id})")
            response = client.strategy_api.get_autofollow_stop_signals(
                strategy_id=strategy.strategy_id
            )
            for signal in response.stop_signals:
                if signal.ticker == TICKER:
                    return signal.stop_signal_id
