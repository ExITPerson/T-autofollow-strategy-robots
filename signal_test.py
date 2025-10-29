import pandas as pd

from tools.indicators import get_historical_data, compute_rsi, compute_bollinger, get_csi, compute_csc
from tools.signal import check_signal_row
from utils.settings import TICKER, INTERVAL, STOP_LOSS_PCT

if __name__ == '__main__':

    df = get_historical_data(TICKER, INTERVAL, 100000)
    df = compute_rsi(df)
    df = compute_bollinger(df)
    df = get_csi(df)
    df = compute_csc(df)

    signals = [None]
    for i in range(1, len(df)):
        signals.append(check_signal_row(df.iloc[i], df.iloc[i - 1]))
    df['signal'] = signals

    in_position = False
    entry_price = None
    entry_index = None
    position_type = None

    completed_trades = []

    for i in range(1, len(df)):
        row = df.iloc[i]
        signal = row['signal']

        # === Вход в позицию ===
        if not in_position and signal in ['buy', 'sell']:
            in_position = True
            entry_index = i
            entry_price = row['close']
            position_type = 'long' if signal == 'buy' else 'short'
            stop_price = (
                entry_price * (1 - STOP_LOSS_PCT) if position_type == 'long'
                else entry_price * (1 + STOP_LOSS_PCT)
            )

        # === Выход из позиции ===
        elif in_position:
            exit_index = entry_index + 15
            exit_row = df.iloc[i]
            low, high = exit_row['low'], exit_row['high']
            hit_stop = (
                low <= stop_price if position_type == 'long'
                else high >= stop_price
            )

            if hit_stop or i >= exit_index:
                exit_price = (stop_price if hit_stop else exit_row['close'])
                pnl = (
                    (exit_price - entry_price) / entry_price * 100
                    if position_type == 'long'
                    else (entry_price - exit_price) / entry_price * 100
                ) - 0.1
                completed_trades.append({
                    'entry_time': df.iloc[entry_index]['time'],
                    'exit_time': df.iloc[i]['time'],
                    'position_type': position_type,
                    'entry_price': entry_price,
                    'exit_price': exit_price,
                    'pnl_%': pnl,
                    'reason': 'stop_loss' if hit_stop else 'time_exit',
                })
                in_position = False

    # === Сохраняем сделки ===
    trades_df = pd.DataFrame(completed_trades)
    trades_df.to_csv('trades_complete.csv', sep=';', index=False)
    trades_df.to_excel()

    print("Последние сделки:")
    print(trades_df.tail(10))

    total_pnl = trades_df['pnl_%'].sum()
    print(f"\nОбщий PnL по стратегии: {total_pnl:.2f}% по позиции '{TICKER} за период {completed_trades[0]['entry_time']} - {completed_trades[-1]['entry_time']}")

