"""
Вспомогательные функции
"""
from datetime import datetime
from typing import Optional


def format_price(price: float) -> str:
    """Форматирование цены с разделителями"""
    return f"{price:,.0f}".replace(",", " ") + " сум"


def format_datetime(dt: Optional[str]) -> str:
    """Форматирование даты и времени"""
    if not dt:
        return "—"
    try:
        if isinstance(dt, str):
            dt_obj = datetime.fromisoformat(dt.replace("Z", "+00:00"))
        else:
            dt_obj = dt
        return dt_obj.strftime("%d.%m.%Y %H:%M")
    except Exception:
        return str(dt)[:16] if dt else "—"


def format_date(dt: Optional[str]) -> str:
    """Форматирование только даты"""
    if not dt:
        return "—"
    try:
        if isinstance(dt, str):
            return dt[:10]
        return dt.strftime("%d.%m.%Y")
    except Exception:
        return "—"


def get_order_status_text(status: str) -> str:
    """Получение текста статуса заказа"""
    statuses = {
        "pending": "⏳ Ожидает проверки",
        "waiting_receipt": "📤 Ожидает чек",
        "completed": "✅ Выполнен",
        "rejected": "❌ Отклонён",
        "cancelled": "🚫 Отменён"
    }
    return statuses.get(status, status)


def get_order_type_emoji(order_type: str) -> str:
    """Получение эмодзи для типа заказа"""
    emojis = {
        "stars": "⭐",
        "number": "📱"
    }
    return emojis.get(order_type, "📦")


def escape_html(text: str) -> str:
    """Экранирование HTML символов"""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def truncate_text(text: str, max_length: int = 100) -> str:
    """Обрезка текста с многоточием"""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."
