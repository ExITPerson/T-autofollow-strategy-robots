

from ttech_autofollow import Client, StopOrderType
import datetime
import pytz

from utils.settings import T_TOKEN, bot, TELEGRAM_CHAT_ID, entry_history
from utils.tools import get_figi, get_uid
from utils.tools_autofollow import get_stop_loss


def place_order(ticker, side, qty_eth, stop_price):
    try:
        with Client(T_TOKEN, verify=False) as client:
            # Берем первую стратегию ведущего
            strategy = client.strategy_api.get_autofollow_strategies().strategies[0]

            # Содание сигнала на покупку акций SBER
            client.strategy_api.create_autofollow_signal(
                strategy_id=strategy.strategy_id,
                post_autofollow_signal_request={
                    "instrumentId": get_uid(ticker),  # SBER
                    "direction": "buy" if side == "long" else 'sell',
                    "lots": qty_eth,
                },
            )
            bot.send_message(TELEGRAM_CHAT_ID, f'Открыта {side.upper()} позиция на {qty_eth}')
            client.strategy_api.create_autofollow_stop_signal(
                strategy_id=strategy.strategy_id,
                post_autofollow_stop_signal_request={
                    "instrumentId": get_uid(ticker),  # SBER
                    "stopOrderType": StopOrderType.STOP_LOSS,
                    "direction": "sell" if side == "long" else "buy",
                    "lots": qty_eth,
                    "stop_price": round(stop_price, 2),
                    "expire_date": (datetime.datetime.now(pytz.timezone('Europe/Moscow')) + datetime.timedelta(days=7)).strftime('%Y-%m-%dT%H:%M:%SZ'),
                },
            )
    except Exception as e:
        print(f'Ошибка ордера: {e}')
        bot.send_message(TELEGRAM_CHAT_ID, f'Ошибка ордера: {e} {e.__doc__} {e.args}')

def close_position(ticker, position_type, qty_eth):
    try:
        with Client(T_TOKEN, verify=False) as client:
            # Берем первую стратегию ведущего
            strategy = client.strategy_api.get_autofollow_strategies().strategies[0]

            # Содание сигнала на покупку акций SBER
            response = client.strategy_api.create_autofollow_signal(
                strategy_id=strategy.strategy_id,
                post_autofollow_signal_request={
                    "instrumentId": get_uid(ticker),  # SBER
                    "direction": "sell" if position_type == "long" else "buy",
                    "lots": qty_eth,
                },
            )
            bot.send_message(TELEGRAM_CHAT_ID, f"🔻 Закрыта {position_type.upper()} позиция {qty_eth} ")
            stop_id = get_stop_loss()
            client.strategy_api.delete_autofollow_stop_signal(
                strategy_id=strategy.strategy_id, stop_signal_id=stop_id
            )
    except Exception as e:
        bot.send_message(TELEGRAM_CHAT_ID, f"❗ Ошибка при закрытии позиции: {e}")

def can_enter_again(signal_type):
    now = datetime.datetime.now(pytz.timezone('Europe/Moscow'))
    cooldown = 5 * 60
    return not any((now - t).total_seconds() < cooldown and s == signal_type for t, s in entry_history)
