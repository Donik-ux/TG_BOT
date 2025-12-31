"""
Обработчики заказов и чеков
"""
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database import db
from keyboards.inline import (
    get_main_menu_kb, get_payment_kb, get_back_kb,
    get_admin_order_kb, get_recipient_kb, get_stars_kb
)
from keyboards.reply import get_cancel_kb
from config import STARS_PRICES, VIRTUAL_NUMBERS, PAYMENT_DETAILS, config

router = Router()


class OrderStates(StatesGroup):
    """Состояния для оформления заказа"""
    selecting_recipient = State()
    entering_username = State()
    waiting_receipt = State()


# ==================== ВЫБОР ЗВЁЗД ====================

@router.callback_query(F.data.startswith("stars_"))
async def select_stars(callback: CallbackQuery, state: FSMContext):
    """Выбор количества звёзд"""
    stars = int(callback.data.split("_")[1])
    price = STARS_PRICES.get(stars)
    
    if not price:
        await callback.answer("Ошибка!", show_alert=True)
        return
    
    await state.update_data(stars=stars, price=price)
    
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  ⭐ <b>ПОКУПКА ЗВЁЗД</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"╭─────────────────────╮\n"
        f"│ ⭐ Количество: <b>{stars}</b>\n"
        f"│ 💰 Цена: <b>{price:,} сум</b>\n"
        f"╰─────────────────────╯\n\n"
        f"🎯 <b>Кому отправить?</b>"
    )
    
    await callback.message.edit_text(
        text.replace(",", " "),
        reply_markup=get_recipient_kb(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data == "recipient_self")
async def recipient_self(callback: CallbackQuery, state: FSMContext, bot: Bot):
    """Покупка звёзд себе"""
    data = await state.get_data()
    stars = data.get('stars')
    price = data.get('price')
    
    if not stars or not price:
        await callback.answer("Начните заново!", show_alert=True)
        await state.clear()
        return
    
    recipient_username = callback.from_user.username or f"ID:{callback.from_user.id}"
    
    order_id = await db.create_order(
        user_id=callback.from_user.id,
        order_type="stars",
        product_name=f"{stars} ⭐ → @{recipient_username}",
        quantity=stars,
        price=price
    )
    
    await db.update_order_status(order_id, "waiting_receipt")
    await state.update_data(order_id=order_id, recipient=recipient_username)
    
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  💳 <b>ОПЛАТА</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"╭─── 📦 <b>ЗАКАЗ</b> ───────────╮\n"
        f"│\n"
        f"│  ⭐ {stars} звёзд\n"
        f"│  👤 @{recipient_username}\n"
        f"│  💰 <b>{price:,} сум</b>\n"
        f"│\n"
        f"╰────────────────────╯\n\n"
        f"{PAYMENT_DETAILS}\n\n"
        f"⬇️ <b>После оплаты загрузите чек:</b>"
    )
    
    await callback.message.edit_text(
        text.replace(",", " "),
        reply_markup=get_payment_kb(order_id),
        parse_mode="HTML"
    )
    await state.clear()
    await callback.answer()


@router.callback_query(F.data == "recipient_other")
async def recipient_other(callback: CallbackQuery, state: FSMContext):
    """Покупка звёзд другому"""
    await state.set_state(OrderStates.entering_username)
    
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  🎁 <b>ПОДАРОК</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"📝 Отправьте @username получателя:\n\n"
        f"<i>Например: @username</i>"
    )
    
    await callback.message.edit_text(text, parse_mode="HTML")
    await callback.answer()


@router.message(OrderStates.entering_username, F.text)
async def process_recipient_username(message: Message, state: FSMContext, bot: Bot):
    """Обработка введённого username"""
    username = message.text.strip()
    
    if username.startswith("@"):
        username = username[1:]
    
    if not username or len(username) < 3:
        await message.answer("❌ Неверный username. Попробуйте ещё раз:")
        return
    
    data = await state.get_data()
    stars = data.get('stars')
    price = data.get('price')
    
    if not stars or not price:
        await message.answer("❌ Ошибка! Начните заново: /start")
        await state.clear()
        return
    
    order_id = await db.create_order(
        user_id=message.from_user.id,
        order_type="stars",
        product_name=f"{stars} ⭐ → @{username}",
        quantity=stars,
        price=price
    )
    
    await db.update_order_status(order_id, "waiting_receipt")
    
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  💳 <b>ОПЛАТА</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"╭─── 📦 <b>ЗАКАЗ</b> ───────────╮\n"
        f"│\n"
        f"│  ⭐ {stars} звёзд\n"
        f"│  🎁 @{username}\n"
        f"│  💰 <b>{price:,} сум</b>\n"
        f"│\n"
        f"╰────────────────────╯\n\n"
        f"{PAYMENT_DETAILS}\n\n"
        f"⬇️ <b>После оплаты загрузите чек:</b>"
    )
    
    await message.answer(
        text.replace(",", " "),
        reply_markup=get_payment_kb(order_id),
        parse_mode="HTML"
    )
    await state.clear()


# ==================== ЗАКАЗ НОМЕРА ====================

@router.callback_query(F.data.startswith("confirm_number_"))
async def confirm_number_order(callback: CallbackQuery, state: FSMContext, bot: Bot):
    """Подтверждение заказа виртуального номера"""
    idx = int(callback.data.split("_")[2])
    
    if idx >= len(VIRTUAL_NUMBERS):
        await callback.answer("Ошибка!", show_alert=True)
        return
    
    num = VIRTUAL_NUMBERS[idx]
    product_name = f"{num['country']} • {num['service']}"
    
    order_id = await db.create_order(
        user_id=callback.from_user.id,
        order_type="number",
        product_name=product_name,
        quantity=1,
        price=num['price']
    )
    
    await db.update_order_status(order_id, "waiting_receipt")
    
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  💳 <b>ОПЛАТА</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"╭─── 📦 <b>ЗАКАЗ</b> ───────────╮\n"
        f"│\n"
        f"│  📱 Виртуальный номер\n"
        f"│  🌍 {num['country']}\n"
        f"│  📲 {num['service']}\n"
        f"│  💰 <b>{num['price']:,} сум</b>\n"
        f"│\n"
        f"╰────────────────────╯\n\n"
        f"{PAYMENT_DETAILS}\n\n"
        f"⬇️ <b>После оплаты загрузите чек:</b>"
    )
    
    await callback.message.edit_text(
        text.replace(",", " "),
        reply_markup=get_payment_kb(order_id),
        parse_mode="HTML"
    )
    await callback.answer()


# ==================== ЗАГРУЗКА ЧЕКА ====================

@router.callback_query(F.data.startswith("upload_receipt_"))
async def upload_receipt_start(callback: CallbackQuery, state: FSMContext):
    """Начало загрузки чека"""
    order_id = int(callback.data.split("_")[2])
    
    order = await db.get_order(order_id)
    if not order:
        await callback.answer("Заказ не найден!", show_alert=True)
        return
    
    if order['user_id'] != callback.from_user.id:
        await callback.answer("Это не ваш заказ!", show_alert=True)
        return
    
    await state.set_state(OrderStates.waiting_receipt)
    await state.update_data(order_id=order_id)
    
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  📤 <b>ЗАГРУЗКА ЧЕКА</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"📸 Отправьте фото чека:"
    )
    
    await callback.message.answer(text, reply_markup=get_cancel_kb(), parse_mode="HTML")
    await callback.answer()


@router.message(OrderStates.waiting_receipt, F.photo)
async def receive_receipt(message: Message, state: FSMContext, bot: Bot):
    """Получение фото чека"""
    data = await state.get_data()
    order_id = data.get('order_id')
    
    if not order_id:
        await message.answer("❌ Ошибка! Попробуйте заново.")
        await state.clear()
        return
    
    order = await db.get_order(order_id)
    if not order:
        await message.answer("❌ Заказ не найден!")
        await state.clear()
        return
    
    photo_id = message.photo[-1].file_id
    await db.update_order_receipt(order_id, photo_id)
    
    user = await db.get_user(message.from_user.id)
    username = f"@{user['username']}" if user.get('username') else "нет"
    
    emoji = "⭐" if order['order_type'] == "stars" else "📱"
    
    admin_text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  🆕 <b>НОВЫЙ ЗАКАЗ</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"╭─── 👤 <b>ПОКУПАТЕЛЬ</b> ──────╮\n"
        f"│\n"
        f"│  📛 {message.from_user.first_name or 'User'}\n"
        f"│  📱 {username}\n"
        f"│  🆔 <code>{message.from_user.id}</code>\n"
        f"│\n"
        f"╰────────────────────╯\n\n"
        f"╭─── 📦 <b>ЗАКАЗ</b> ───────────╮\n"
        f"│\n"
        f"│  {emoji} {order['product_name']}\n"
        f"│  💰 <b>{order['price']:,.0f} сум</b>\n"
        f"│\n"
        f"╰────────────────────╯\n\n"
        f"📸 <b>Чек прикреплён выше ⬆️</b>"
    )
    
    for admin_id in config.ADMIN_IDS:
        try:
            await bot.send_photo(chat_id=admin_id, photo=photo_id, caption="📸 Чек")
            admin_msg = await bot.send_message(
                chat_id=admin_id,
                text=admin_text.replace(",", " "),
                reply_markup=get_admin_order_kb(order_id, message.from_user.id),
                parse_mode="HTML"
            )
            await db.update_order_admin_message(order_id, admin_msg.message_id)
        except Exception as e:
            print(f"Ошибка: {e}")
    
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  ✅ <b>ЧЕК ОТПРАВЛЕН</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"⏳ Ожидайте подтверждения...\n\n"
        f"<i>Обычно это занимает 5-15 минут</i>"
    )
    
    await message.answer(text, reply_markup=get_main_menu_kb(), parse_mode="HTML")
    await state.clear()


@router.message(OrderStates.waiting_receipt, F.text == "❌ Отмена")
async def cancel_receipt_upload(message: Message, state: FSMContext):
    """Отмена загрузки чека"""
    await state.clear()
    await message.answer("❌ Отменено", reply_markup=get_main_menu_kb())


@router.message(OrderStates.waiting_receipt)
async def invalid_receipt(message: Message):
    """Неверный формат"""
    await message.answer("⚠️ Отправьте <b>фото</b> чека!", parse_mode="HTML")


# ==================== ОТМЕНА ЗАКАЗА ====================

@router.callback_query(F.data.startswith("cancel_order_"))
async def cancel_order(callback: CallbackQuery):
    """Отмена заказа"""
    order_id = int(callback.data.split("_")[2])
    
    order = await db.get_order(order_id)
    if not order:
        await callback.answer("Заказ не найден!", show_alert=True)
        return
    
    if order['user_id'] != callback.from_user.id:
        await callback.answer("Это не ваш заказ!", show_alert=True)
        return
    
    if order['status'] == 'completed':
        await callback.answer("Нельзя отменить!", show_alert=True)
        return
    
    await db.update_order_status(order_id, "cancelled")
    
    await callback.message.edit_text(
        "❌ <b>Заказ отменён</b>",
        reply_markup=get_main_menu_kb(),
        parse_mode="HTML"
    )
    await callback.answer()
