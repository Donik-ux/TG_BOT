"""
Обработчики для обычных пользователей
"""
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext

from database import db
from keyboards.inline import (
    get_main_menu_kb, get_stars_kb, get_numbers_kb,
    get_confirm_order_kb, get_top_period_kb, get_back_kb,
    get_profile_kb
)
from config import STARS_PRICES, VIRTUAL_NUMBERS

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    """Обработка команды /start"""
    await state.clear()
    
    await db.add_user(
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name
    )
    
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  🌟 <b>STAR SHOP</b> 🌟\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"👋 Привет, <b>{message.from_user.first_name}</b>!\n\n"
        f"╭─────────────────────╮\n"
        f"│ ⭐ Telegram Stars\n"
        f"│ 📱 Виртуальные номера\n"
        f"│ 💳 Оплата в UZS\n"
        f"╰─────────────────────╯\n\n"
        f"⬇️ <b>Выберите действие:</b>"
    )
    
    await message.answer(text, reply_markup=get_main_menu_kb(), parse_mode="HTML")


@router.message(Command("menu"))
async def cmd_menu(message: Message, state: FSMContext):
    """Главное меню"""
    await state.clear()
    
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  📋 <b>ГЛАВНОЕ МЕНЮ</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"⬇️ <b>Выберите действие:</b>"
    )
    
    await message.answer(text, reply_markup=get_main_menu_kb(), parse_mode="HTML")


@router.callback_query(F.data == "back_to_menu")
async def back_to_menu(callback: CallbackQuery, state: FSMContext):
    """Возврат в главное меню"""
    await state.clear()
    
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  📋 <b>ГЛАВНОЕ МЕНЮ</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"⬇️ <b>Выберите действие:</b>"
    )
    
    await callback.message.edit_text(text, reply_markup=get_main_menu_kb(), parse_mode="HTML")
    await callback.answer()


# ==================== ПРОФИЛЬ ====================

@router.callback_query(F.data == "profile")
async def show_profile(callback: CallbackQuery):
    """Показать профиль пользователя"""
    user = await db.get_user(callback.from_user.id)
    
    if not user:
        await callback.answer("Профиль не найден!", show_alert=True)
        return
    
    username = f"@{user['username']}" if user['username'] else "не указан"
    
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  👤 <b>МОЙ ПРОФИЛЬ</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"┌─────────────────────┐\n"
        f"│ 🆔 <code>{user['telegram_id']}</code>\n"
        f"│ 📛 {username}\n"
        f"│ 👤 {user['first_name'] or 'Не указано'}\n"
        f"└─────────────────────┘\n\n"
        f"╭─── 💰 <b>СТАТИСТИКА</b> ───╮\n"
        f"│\n"
        f"│  💵 Баланс: <b>{user['balance']:,.0f}</b> сум\n"
        f"│  🛒 Покупок: <b>{user['total_purchases']:,.0f}</b> сум\n"
        f"│  ⭐ Звёзд: <b>{user['total_stars']}</b>\n"
        f"│\n"
        f"╰────────────────────╯\n\n"
        f"📅 Регистрация: {user['created_at'][:10]}"
    )
    
    await callback.message.edit_text(
        text.replace(",", " "),
        reply_markup=get_profile_kb(),
        parse_mode="HTML"
    )
    await callback.answer()


# ==================== ПОКУПКА ЗВЁЗД ====================

@router.callback_query(F.data == "buy_stars")
async def buy_stars_menu(callback: CallbackQuery):
    """Меню покупки звёзд"""
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  ⭐ <b>TELEGRAM STARS</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"💎 Выберите количество звёзд:\n\n"
        f"<i>💡 50 ⭐ = 12 500 сум</i>"
    )
    
    await callback.message.edit_text(text, reply_markup=get_stars_kb(), parse_mode="HTML")
    await callback.answer()


# ==================== ПОКУПКА НОМЕРОВ ====================

@router.callback_query(F.data == "buy_number")
async def buy_number_menu(callback: CallbackQuery):
    """Меню покупки виртуальных номеров"""
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  📱 <b>ВИРТУАЛЬНЫЕ НОМЕРА</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"🌍 Выберите страну и сервис:"
    )
    
    await callback.message.edit_text(text, reply_markup=get_numbers_kb(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("number_"))
async def select_number(callback: CallbackQuery):
    """Выбор виртуального номера"""
    idx = int(callback.data.split("_")[1])
    
    if idx >= len(VIRTUAL_NUMBERS):
        await callback.answer("Ошибка выбора!", show_alert=True)
        return
    
    num = VIRTUAL_NUMBERS[idx]
    
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  📱 <b>ВИРТУАЛЬНЫЙ НОМЕР</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"╭─────────────────────╮\n"
        f"│ 🌍 {num['country']}\n"
        f"│ 📲 {num['service']}\n"
        f"│ 💰 <b>{num['price']:,} сум</b>\n"
        f"╰─────────────────────╯\n\n"
        f"✅ Подтвердите заказ:"
    )
    
    await callback.message.edit_text(
        text.replace(",", " "),
        reply_markup=get_confirm_order_kb("number", str(idx)),
        parse_mode="HTML"
    )
    await callback.answer()


# ==================== ИСТОРИЯ ПОКУПОК ====================

@router.callback_query(F.data == "history")
async def show_history(callback: CallbackQuery):
    """Показать историю покупок"""
    history = await db.get_purchase_history(callback.from_user.id, limit=10)
    
    if not history:
        text = (
            f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
            f"┃  📜 <b>ИСТОРИЯ ПОКУПОК</b>\n"
            f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
            f"📭 У вас пока нет покупок"
        )
        await callback.message.edit_text(text, reply_markup=get_back_kb(), parse_mode="HTML")
        await callback.answer()
        return
    
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  📜 <b>ИСТОРИЯ ПОКУПОК</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
    )
    
    for i, item in enumerate(history, 1):
        emoji = "⭐" if item['order_type'] == "stars" else "📱"
        text += (
            f"┌─ <b>#{i}</b> ──────────────┐\n"
            f"│ {emoji} {item['product_name']}\n"
            f"│ 💰 {item['price']:,.0f} сум\n"
            f"│ 📅 {item['created_at'][:10]}\n"
            f"└─────────────────────┘\n\n"
        )
    
    await callback.message.edit_text(
        text.replace(",", " "),
        reply_markup=get_back_kb(),
        parse_mode="HTML"
    )
    await callback.answer()


# ==================== ТОП ПОКУПАТЕЛЕЙ ====================

@router.callback_query(F.data == "top_buyers")
async def top_buyers_menu(callback: CallbackQuery):
    """Меню выбора периода топа"""
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  🏆 <b>ТОП ПОКУПАТЕЛЕЙ</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"📊 Выберите период:"
    )
    
    await callback.message.edit_text(text, reply_markup=get_top_period_kb(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("top_"))
async def show_top(callback: CallbackQuery):
    """Показать топ покупателей"""
    period = callback.data.split("_")[1]
    
    period_names = {
        "day": "ЗА ДЕНЬ",
        "week": "ЗА НЕДЕЛЮ",
        "year": "ЗА ГОД",
        "all": "ВСЁ ВРЕМЯ"
    }
    
    top = await db.get_top_buyers(period=period, limit=10)
    
    if not top:
        text = (
            f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
            f"┃  🏆 <b>ТОП {period_names.get(period, '')}</b>\n"
            f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
            f"📭 Пока нет данных"
        )
        await callback.message.edit_text(text, reply_markup=get_back_kb(), parse_mode="HTML")
        await callback.answer()
        return
    
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  🏆 <b>ТОП {period_names.get(period, '')}</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
    )
    
    medals = ["🥇", "🥈", "🥉"]
    
    for i, user in enumerate(top):
        medal = medals[i] if i < 3 else f"#{i+1}"
        name = user['first_name'] or user['username'] or f"User"
        text += f"{medal} <b>{name}</b> — ⭐ {user['total_stars']}\n"
    
    await callback.message.edit_text(
        text.replace(",", " "),
        reply_markup=get_back_kb(),
        parse_mode="HTML"
    )
    await callback.answer()
