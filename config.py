"""
Конфигурация бота
"""
import os
from dataclasses import dataclass
from typing import List


@dataclass
class Config:
    # Токен бота (получить у @BotFather)
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "7975118887:AAE7cbEgzzHTiCmWvPh8EblbqymW4gi1xkQ")
    
    # ID администраторов (продавцов)
    ADMIN_IDS: List[int] = None
    
    # Путь к базе данных SQLite
    DATABASE_PATH: str = "bot_database.db"
    
    def __post_init__(self):
        if self.ADMIN_IDS is None:
            # Укажите ID администраторов через запятую в переменной окружения
            admin_ids_str = os.getenv("ADMIN_IDS", "7836344818")
            if admin_ids_str:
                self.ADMIN_IDS = [int(x.strip()) for x in admin_ids_str.split(",")]
            else:
                self.ADMIN_IDS = [7836344818]


# Цены на звёзды (в UZS)
# 50 звёзд = 12,500 сум, каждые +50 звёзд = +12,500 сум
STAR_PRICE_PER_50 = 12500

# Доступные количества звёзд (от 50 до 1000 с шагом 50)
STARS_AMOUNTS = [50, 100, 150, 200, 250, 300, 350, 400, 450, 500, 550, 600, 650, 700, 750, 800, 850, 900, 950, 1000]

# Расчёт цен: 50 = 12500, 100 = 25000, 150 = 37500 и т.д.
STARS_PRICES = {amount: (amount // 50) * STAR_PRICE_PER_50 for amount in STARS_AMOUNTS}

# Виртуальные номера (страна, сервис, цена в UZS)
VIRTUAL_NUMBERS = [
    {"country": "🇺🇿 Узбекистан", "service": "Telegram", "price": 30000},
    {"country": "🇮🇳 India", "service": "Telegram", "price": 20000},
    {"country": "🇲🇲 Myanmar", "service": "Telegram", "price": 18000},
]

# Реквизиты для оплаты
PAYMENT_DETAILS = """
💳 <b>Реквизиты для оплаты:</b>

🏦 Карта Visa: <code>4916 9903 2939 1731</code>
👤 Получатель: Ахмаджонов Д.
⚠️ После оплаты обязательно отправьте фото чека!
"""
config = Config()
