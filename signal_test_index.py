import pandas as pd
from openpyxl.styles import PatternFill

from tools.indicators import get_historical_data, compute_rsi, compute_bollinger, get_csi, compute_csc
from tools.signal import check_signal_row
from utils.settings import TICKER, INTERVAL, STOP_LOSS_PCT


if __name__ == '__main__':
    TICKRS = ['VSMO', 'UNAC', 'CNRU', 'VKCO', 'MGNT', 'KZOSP', 'WUSH', 'UGLD', 'LNZL', 'SELG', 'PRFN', 'CARM', 'RUAL', 'NKHP', 'ALRS', 'DIAS', 'TATN', 'RTKM', 'PRMD', 'TGKN', 'TRNFP', 'RAGR', 'GCHE', 'UWGN', 'SNGSP', 'FIXR', 'NKNC', 'VRSB', 'MBNK', 'MOEX', 'KAZTP', 'SNGS', 'TGKBP', 'PIKK', 'ROSN', 'EUTR', 'MRKU', 'ENPG', 'T', 'MRKV', 'CNTL', 'VSEH', 'SVAV', 'KMAZ', 'KZOS', 'ELFV', 'HEAD', 'ETLN', 'SMLT', 'SBER', 'GECO', 'GAZP', 'BSPB', 'LSNG', 'RENI', 'POSI', 'KROT', 'SIBN', 'KLSB', 'CHMK', 'MRKZ', 'APTK', 'HYDR', 'LNZLP', 'SFIN', 'RASP', 'GMKN', 'UPRO', 'MSNG', 'AFKS', 'PLZL', 'LEAS', 'CNTLP', 'LIFE', 'DATA', 'IRKT', 'TTLK', 'SVCB', 'GEMC', 'PHOR', 'HNFG', 'TATNP', 'MAGN', 'VTBR', 'BANEP', 'OKEY', 'MRKP', 'FLOT', 'ABIO', 'DVEC', 'ZAYM', 'MTSS', 'OZPH', 'FEES', 'PMSB', 'RBCM', 'MSRS', 'IRAO', 'NSVZ', 'BLNG', 'X5', 'NVTK', 'UNKL']

    statistic = []

    for TICK in TICKRS:
        df = get_historical_data(TICK, INTERVAL, 60000)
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
                    exit_price = stop_price if hit_stop else exit_row['close']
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
                        'reason': 'stop_loss' if hit_stop else 'time_exit'
                    })
                    in_position = False

        # === Сохраняем сделки ===
        trades_df = pd.DataFrame(completed_trades)

        trades_df.to_csv(f'reports/ticker_reports/{TICK}_trades_complete.csv', sep=';', index=False)

        trades_df['entry_time'] = pd.to_datetime(trades_df['entry_time'])
        trades_df['exit_time'] = pd.to_datetime(trades_df['exit_time'])

        start_date = pd.to_datetime('2025-04-29').tz_localize('UTC')
        end_date = pd.to_datetime('2025-10-29').tz_localize('UTC')

        filtered_trades = trades_df[(trades_df['entry_time'] >= start_date) & (trades_df['entry_time'] <= end_date)]

        total_pnl = filtered_trades['pnl_%'].sum()

        trade = filtered_trades.to_dict('records')

        static = {"PNL": total_pnl, "TICKER": TICK, "start_time": trade[0]['entry_time'], 'end_time': trade[-1]['entry_time']}
        # total_pnl = trades_df['pnl_%'].sum()
        # if static['PNL'] > 10:
        print(f"\nОбщий PnL по стратегии: {total_pnl:.2f}% по позиции '{TICK} за период {trade[0]['entry_time']} - {trade[-1]['entry_time']}")

        statistic.append(static)

    static_df = pd.DataFrame(statistic)
    static_df.to_csv(f'reports/indicators_reports/csv/per-25_std-2.5_stop-3_exit-8_cluster-1_bull-65_bear-35_rsi-60_min-1.csv', sep=';', index=False)

    for col in static_df.select_dtypes(include=['datetime64[ns, UTC]', 'datetime64[ns, tz]']).columns:
        static_df[col] = static_df[col].dt.tz_localize(None)

    excel_path = 'reports/indicators_reports/excel/per-25_std-2.5_stop-3_exit-8_cluster-1_bull-65_bear-35_rsi-60_min-1.xlsx'
    with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
        static_df.to_excel(writer, index=False, sheet_name='Summary')
        workbook = writer.book
        worksheet = writer.sheets['Summary']

        # Пример: подсветить столбец 'total_pnl' зелёным, если значение > 0
        green_fill = PatternFill(start_color='C6EFCE', end_color='C6EFCE', fill_type='solid')
        col_idx = static_df.columns.get_loc('PNL') + 1

        for row in range(2, len(static_df) + 2):
            cell_value = worksheet.cell(row=row, column=col_idx).value
            if cell_value and cell_value > 10:
                worksheet.cell(row=row, column=col_idx).fill = green_fill
