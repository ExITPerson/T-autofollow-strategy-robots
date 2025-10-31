from collections import deque
import telebot

T_TOKEN = 't.kzAnxzpMXTzZ2C8WNKuq8vBbiGBW2wZa4aeg7LOBPjsDhBfNsc0k3-pj6PeqYZUAL6dY4zMONpte1KFD5S_oxw' #Токен тинькофф

ID_STRATEGY = '7567c90c-d35d-430a-a27e-52353bb6ed14' #ID Стратегии

TICKER = 'NKNC' #Тикер торгуемой бумаги
INTERVAL = '1' #Интервал свечей 5

bb_period = 25 #Период для расчёта полос Боллинджера (количество свечей для скользящей средней) (Автор: 40) 25
bb_std = 2.5 #Коэффициент стандартного отклонения для построения полос (Автор: 1) 3

STOP_LOSS_PCT = 0.003 #Стоп-лосс в процентах (Автор: 0.004)

TRADE_QTY_ETH = 1 #Кол-во лотов, которое покупается/продается
EXIT_AFTER_BARS = 4 # Кол-во свечей для выхода (Автор: 3) 8

TELEGRAM_CHAT_ID = '7635386386' # Чат ид, куда отправляются уведомления
bot = telebot.TeleBot('8213321975:AAG96PD-fdi-vnjo4MD25Y_GBt2O7cm6OAE') #Подключение к боту

config = {
    'min_cluster': 1, #Автор: 3 (4)
    'bull_quant': 0.75, # Автор 0,75
    'bear_quant': 0.25, # Автор 0,25
    'rsi': 60, # Автор: 60
    'total_bars': 60000
}

entry_history = deque(maxlen=100)
open_positions = []