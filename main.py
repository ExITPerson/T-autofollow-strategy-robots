import datetime
import time
import traceback
import pytz

import pandas as pd

from services.order_service import fetch_candles_paged, get_last_closed_candle
from tools.indicators import compute_bollinger, get_csi, compute_csc, compute_rsi, get_historical_data
from tools.signal import check_signal_row
from utils import settings
from utils.order import can_enter_again, place_order, close_position
from ttech_autofollow import Client

from utils.settings import bot, TELEGRAM_CHAT_ID, STOP_LOSS_PCT, TICKER, TRADE_QTY_ETH, entry_history, open_positions, \
    EXIT_AFTER_BARS
from utils.tools_autofollow import get_created_at_position




bot.send_message(TELEGRAM_CHAT_ID, "📈 Бот запущен")
df = get_historical_data()
last_checked_minute = None

while True:
    print(datetime.datetime.now(pytz.timezone('Europe/Moscow')))
    try:
        now = datetime.datetime.now(pytz.timezone('Europe/Moscow'))
        now_time = now.time()
        if now.minute % 5 == 0 and now.second < 10:
            if last_checked_minute == now.minute:
                time.sleep(1)
                continue
            last_checked_minute = now.minute

            new_df = get_last_closed_candle()
            if new_df is None:
                continue

            df = pd.concat([df, new_df.tail(1)]).drop_duplicates('time').reset_index(drop=True)
            if len(df) > settings.config['total_bars']:
                df = df.tail(settings.config['total_bars'])

            df = compute_bollinger(df)
            df = get_csi(df)
            df = compute_csc(df)
            df = compute_rsi(df)
            df['signal'] = [None] + [check_signal_row(df.iloc[i], df.iloc[i - 1]) for i in range(1, len(df))]

            trade_time_u = datetime.time(7, 10)
            trade_end_u = datetime.time(9, 40)
            trade_start_day = datetime.time(10,10)
            trade_end_day = datetime.time(18, 20)
            trade_start_night = datetime.time(19, 10)
            trade_end_night = datetime.time(23, 40)

            if (trade_time_u <= now_time <= trade_end_u or
                    trade_start_day <= now_time <= trade_end_day or
                    trade_start_night <= now_time <= trade_end_night):
                latest = df.iloc[-2]
                signal = latest['signal']

                if signal in ['buy', 'sell'] and can_enter_again(signal):
                    print(signal)
                    entry_price = latest['close']
                    stop_price = entry_price * (1 - STOP_LOSS_PCT) if signal == 'buy' else entry_price * (1 + STOP_LOSS_PCT)
                    position_type = 'long' if signal == 'buy' else 'short'
                    entry_time = datetime.datetime.now()

                    place_order(TICKER, position_type, TRADE_QTY_ETH, stop_price)
                    entry_history.append((entry_time, signal))
                    open_positions.append({
                        'type': position_type,
                        'entry_price': entry_price,
                        'stop_price': stop_price,
                        'entry_time': entry_time
                    })
                    bot.send_message(
                        TELEGRAM_CHAT_ID,
                        f"Открытие позиции: {open_positions['type'].upper()} по {entry_price:.2f} ({signal})"
                    )
                positions_to_remove = []
                current_price = latest['close']
                updated_positions = []
                for pos in open_positions[:]:
                    entry_time = pos['entry_time']
                    entry_time_naive = entry_time.replace(tzinfo=None)
                    elapsed = (datetime.datetime.now(pytz.timezone('Europe/Moscow')) - entry_time_naive).total_seconds()
                    position_data = get_created_at_position()
                    position_size = float(position_data['lots']) if position_data else 0

                    # Проверка на срабатывание стоп-лосса
                    hit_stop = (
                        (pos['type'] == 'long' and current_price <= pos['stop_price']) or
                        (pos['type'] == 'short' and current_price >= pos['stop_price'])
                    )

                    if hit_stop or elapsed >= (EXIT_AFTER_BARS * 5):
                        # Проверка: позиция ещё существует на бирже
                        if position_size > 0:
                            exit_price = pos['stop_price'] if hit_stop else current_price
                            pnl = (
                                (exit_price - pos['entry_price']) / pos['entry_price'] * 100
                                if pos['type'] == 'long'
                                else (pos['entry_price'] - exit_price) / pos['entry_price'] * 100
                            )
                            reason = "стоп-лосс" if hit_stop else "по времени"
                            close_position(TICKER, pos['type'], TRADE_QTY_ETH)
                            bot.send_message(
                                TELEGRAM_CHAT_ID,
                                f"❌ Закрытие позиции: {pos['type'].upper()} по {exit_price:.2f} ({reason})\nPnL: {pnl:.2f}%"
                            )
                        else:
                            # Позиция уже закрыта вручную/стопом вне кода
                            bot.send_message(
                                TELEGRAM_CHAT_ID,
                                f"ℹ️ Позиция {pos['type'].upper()} уже закрыта на бирже. Удаляю из списка."
                            )

                        positions_to_remove.append(pos)

            # Удаление обработанных/закрытых позиций
                for p in positions_to_remove:
                    if p in open_positions:
                        open_positions.remove(p)

            else:
                # bot.send_message(TELEGRAM_CHAT_ID, f"Не торговое время {now_time}")
                continue

    except Exception as e:
        print(e.args)
        err_text = ''.join(traceback.format_exception(None, e, e.__traceback__))
        bot.send_message(TELEGRAM_CHAT_ID, f"❗️ Ошибка:\n{err_text}")
        bot.send_message(TELEGRAM_CHAT_ID, f"❗ Ошибка: {e} {e.__doc__} {e.args}")

    time.sleep(3)