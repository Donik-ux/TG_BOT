"""
Inline клавиатуры бота
"""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from config import STARS_PRICES, VIRTUAL_NUMBERS


def get_main_menu_kb() -> InlineKeyboardMarkup:
    """Главное меню"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="⭐ Купить звёзды", callback_data="buy_stars"),
        InlineKeyboardButton(text="📱 Купить номер", callback_data="buy_number")
    )
    builder.row(
        InlineKeyboardButton(text="👤 Профиль", callback_data="profile"),
        InlineKeyboardButton(text="📜 История", callback_data="history")
    )
    builder.row(
        InlineKeyboardButton(text="🏆 Топ покупателей", callback_data="top_buyers")
    )
    return builder.as_markup()


def get_stars_kb() -> InlineKeyboardMarkup:
    """Клавиатура выбора количества звёзд"""
    builder = InlineKeyboardBuilder()
    
    buttons = []
    for stars, price in STARS_PRICES.items():
        price_k = price // 1000
        buttons.append(
            InlineKeyboardButton(
                text=f"⭐ {stars} • {price_k}k",
                callback_data=f"stars_{stars}"
            )
        )
    
    # По 4 кнопки в ряд для компактности
    for i in range(0, len(buttons), 4):
        row = buttons[i:i+4]
        builder.row(*row)
    
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_menu")
    )
    return builder.as_markup()


def get_recipient_kb() -> InlineKeyboardMarkup:
    """Клавиатура выбора получателя звёзд"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🙋 Купить себе", callback_data="recipient_self")
    )
    builder.row(
        InlineKeyboardButton(text="🎁 Купить другому", callback_data="recipient_other")
    )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="buy_stars")
    )
    return builder.as_markup()


def get_numbers_kb() -> InlineKeyboardMarkup:
    """Клавиатура выбора виртуального номера"""
    builder = InlineKeyboardBuilder()
    for idx, num in enumerate(VIRTUAL_NUMBERS):
        builder.row(
            InlineKeyboardButton(
                text=f"{num['country']} | {num['service']} — {num['price']:,} сум".replace(",", " "),
                callback_data=f"number_{idx}"
            )
        )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_menu")
    )
    return builder.as_markup()


def get_confirm_order_kb(order_type: str, product_id: str) -> InlineKeyboardMarkup:
    """Подтверждение заказа"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="✅ Подтвердить заказ",
            callback_data=f"confirm_{order_type}_{product_id}"
        )
    )
    builder.row(
        InlineKeyboardButton(text="❌ Отмена", callback_data="back_to_menu")
    )
    return builder.as_markup()


def get_payment_kb(order_id: int) -> InlineKeyboardMarkup:
    """Клавиатура после оплаты"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="📤 Загрузить чек",
            callback_data=f"upload_receipt_{order_id}"
        )
    )
    builder.row(
        InlineKeyboardButton(text="❌ Отменить заказ", callback_data=f"cancel_order_{order_id}")
    )
    return builder.as_markup()


def get_top_period_kb() -> InlineKeyboardMarkup:
    """Выбор периода для топа"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📅 За день", callback_data="top_day")
    )
    builder.row(
        InlineKeyboardButton(text="📆 За неделю", callback_data="top_week")
    )
    builder.row(
        InlineKeyboardButton(text="🗓 За год", callback_data="top_year")
    )
    builder.row(
        InlineKeyboardButton(text="🏆 За всё время", callback_data="top_all")
    )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_menu")
    )
    return builder.as_markup()


def get_back_kb() -> InlineKeyboardMarkup:
    """Кнопка назад"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_menu")
    )
    return builder.as_markup()


def get_profile_kb() -> InlineKeyboardMarkup:
    """Клавиатура профиля"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📜 История покупок", callback_data="history")
    )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_menu")
    )
    return builder.as_markup()


# ==================== АДМИН КЛАВИАТУРЫ ====================

def get_admin_menu_kb() -> InlineKeyboardMarkup:
    """Админ меню"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📋 Ожидающие заказы", callback_data="admin_pending")
    )
    builder.row(
        InlineKeyboardButton(text="📊 Статистика", callback_data="admin_stats"),
        InlineKeyboardButton(text="👥 Пользователи", callback_data="admin_users")
    )
    return builder.as_markup()


def get_admin_orders_list_kb(orders: list) -> InlineKeyboardMarkup:
    """Список заказов с кнопками"""
    builder = InlineKeyboardBuilder()
    for order in orders[:10]:
        emoji = "⭐" if order['order_type'] == "stars" else "📱"
        name = order.get('first_name', 'User')[:10]
        builder.row(
            InlineKeyboardButton(
                text=f"#{order['id']} {emoji} {name} • {order['price']//1000}k",
                callback_data=f"admin_view_{order['id']}_{order['user_id']}"
            )
        )
    builder.row(
        InlineKeyboardButton(text="🔄 Обновить", callback_data="admin_pending"),
        InlineKeyboardButton(text="◀️ Назад", callback_data="admin_back")
    )
    return builder.as_markup()


def get_admin_view_order_kb(order_id: int, user_id: int) -> InlineKeyboardMarkup:
    """Просмотр заказа с кнопками"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Подтвердить", callback_data=f"admin_confirm_{order_id}_{user_id}"),
        InlineKeyboardButton(text="❌ Отклонить", callback_data=f"admin_reject_{order_id}_{user_id}")
    )
    builder.row(
        InlineKeyboardButton(text="◀️ К списку", callback_data="admin_pending")
    )
    return builder.as_markup()


def get_admin_order_kb(order_id: int, user_id: int) -> InlineKeyboardMarkup:
    """Клавиатура для обработки заказа админом"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="✅ Подтвердить чек",
            callback_data=f"admin_confirm_{order_id}_{user_id}"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="❌ Отклонить чек",
            callback_data=f"admin_reject_{order_id}_{user_id}"
        )
    )
    return builder.as_markup()


def get_admin_send_product_kb(order_id: int, user_id: int) -> InlineKeyboardMarkup:
    """Клавиатура для отправки товара"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="📨 Отправить товар",
            callback_data=f"admin_send_{order_id}_{user_id}"
        )
    )
    return builder.as_markup()
