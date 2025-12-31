"""
Обработчики для администратора
"""
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command

from database import db
from keyboards.inline import (
    get_admin_menu_kb, get_main_menu_kb, 
    get_admin_orders_list_kb, get_admin_view_order_kb
)
from config import config

router = Router()


def is_admin(user_id: int) -> bool:
    """Проверка админа"""
    return user_id in config.ADMIN_IDS


# ==================== АДМИН ПАНЕЛЬ ====================

@router.message(Command("admin"))
async def cmd_admin(message: Message):
    """Панель администратора"""
    if not is_admin(message.from_user.id):
        await message.answer("⛔ Доступ запрещён")
        return
    
    stats = await db.get_stats()
    
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  🔐 <b>АДМИН ПАНЕЛЬ</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"📊 <b>Статистика:</b>\n"
        f"├ 👥 Пользователей: {stats['users_count']}\n"
        f"├ 📦 Заказов: {stats['orders_count']}\n"
        f"├ ✅ Выполнено: {stats['completed_orders']}\n"
        f"├ ⏳ Ожидают: <b>{stats['pending_orders']}</b>\n"
        f"└ 💰 Продажи: {stats['total_sales']:,.0f} сум"
    )
    
    await message.answer(text.replace(",", " "), reply_markup=get_admin_menu_kb(), parse_mode="HTML")


@router.callback_query(F.data == "admin_back")
async def admin_back(callback: CallbackQuery):
    """Назад в админ меню"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа!", show_alert=True)
        return
    
    stats = await db.get_stats()
    
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  🔐 <b>АДМИН ПАНЕЛЬ</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"📊 <b>Статистика:</b>\n"
        f"├ 👥 Пользователей: {stats['users_count']}\n"
        f"├ 📦 Заказов: {stats['orders_count']}\n"
        f"├ ✅ Выполнено: {stats['completed_orders']}\n"
        f"├ ⏳ Ожидают: <b>{stats['pending_orders']}</b>\n"
        f"└ 💰 Продажи: {stats['total_sales']:,.0f} сум"
    )
    
    await callback.message.edit_text(text.replace(",", " "), reply_markup=get_admin_menu_kb(), parse_mode="HTML")
    await callback.answer()


# ==================== ОЖИДАЮЩИЕ ЗАКАЗЫ ====================

@router.callback_query(F.data == "admin_pending")
async def admin_pending_orders(callback: CallbackQuery):
    """Список ожидающих заказов"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа!", show_alert=True)
        return
    
    orders = await db.get_pending_orders()
    
    if not orders:
        text = (
            f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
            f"┃  📋 <b>ЗАКАЗЫ</b>\n"
            f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
            f"📭 Нет ожидающих заказов"
        )
        await callback.message.edit_text(text, reply_markup=get_admin_menu_kb(), parse_mode="HTML")
        await callback.answer()
        return
    
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  📋 <b>ОЖИДАЮЩИЕ ЗАКАЗЫ</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"📦 Заказов: <b>{len(orders)}</b>\n\n"
        f"⬇️ Выберите заказ:"
    )
    
    await callback.message.edit_text(
        text,
        reply_markup=get_admin_orders_list_kb(orders),
        parse_mode="HTML"
    )
    await callback.answer()


# ==================== ПРОСМОТР ЗАКАЗА ====================

@router.callback_query(F.data.startswith("admin_view_"))
async def admin_view_order(callback: CallbackQuery, bot: Bot):
    """Просмотр заказа с чеком"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа!", show_alert=True)
        return
    
    parts = callback.data.split("_")
    order_id = int(parts[2])
    user_id = int(parts[3])
    
    order = await db.get_order(order_id)
    if not order:
        await callback.answer("Заказ не найден!", show_alert=True)
        return
    
    user = await db.get_user(user_id)
    username = f"@{user['username']}" if user and user.get('username') else "нет"
    first_name = user['first_name'] if user else "User"
    
    emoji = "⭐" if order['order_type'] == "stars" else "📱"
    
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  📦 <b>ЗАКАЗ #{order_id}</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"👤 <b>Покупатель:</b>\n"
        f"├ Имя: {first_name}\n"
        f"├ Username: {username}\n"
        f"└ ID: <code>{user_id}</code>\n\n"
        f"📦 <b>Заказ:</b>\n"
        f"├ {emoji} {order['product_name']}\n"
        f"└ 💰 <b>{order['price']:,.0f} сум</b>"
    )
    
    # Если есть чек - отправляем фото
    if order.get('receipt_photo_id'):
        try:
            await callback.message.delete()
            await bot.send_photo(
                chat_id=callback.from_user.id,
                photo=order['receipt_photo_id'],
                caption=text.replace(",", " "),
                reply_markup=get_admin_view_order_kb(order_id, user_id),
                parse_mode="HTML"
            )
        except Exception:
            await callback.message.edit_text(
                text.replace(",", " ") + "\n\n📸 Чек прикреплён",
                reply_markup=get_admin_view_order_kb(order_id, user_id),
                parse_mode="HTML"
            )
    else:
        await callback.message.edit_text(
            text.replace(",", " ") + "\n\n⚠️ Чек не загружен",
            reply_markup=get_admin_view_order_kb(order_id, user_id),
            parse_mode="HTML"
        )
    
    await callback.answer()


# ==================== ПОДТВЕРЖДЕНИЕ ЧЕКА ====================

@router.callback_query(F.data.startswith("admin_confirm_"))
async def admin_confirm_order(callback: CallbackQuery, bot: Bot):
    """Подтверждение чека"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа!", show_alert=True)
        return
    
    parts = callback.data.split("_")
    order_id = int(parts[2])
    user_id = int(parts[3])
    
    order = await db.get_order(order_id)
    if not order:
        await callback.answer("Заказ не найден!", show_alert=True)
        return
    
    try:
        user_text = (
            f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
            f"┃  ✅ <b>ЧЕК ПОДТВЕРЖДЁН</b>\n"
            f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
            f"💖 <b>Спасибо за покупку!</b>"
        )
        
        await bot.send_message(
            chat_id=user_id,
            text=user_text,
            reply_markup=get_main_menu_kb(),
            parse_mode="HTML"
        )
        
        await db.update_order_status(order_id, "completed")
        
        await db.add_purchase_history(
            user_id=user_id,
            order_id=order_id,
            order_type=order['order_type'],
            product_name=order['product_name'],
            price=order['price']
        )
        
        stars = order['quantity'] if order['order_type'] == 'stars' else 0
        await db.update_user_stats(user_id, order['price'], stars)
        
        # Возвращаемся к списку
        try:
            await callback.message.delete()
        except:
            pass
        
        orders = await db.get_pending_orders()
        if orders:
            text = (
                f"✅ <b>Заказ #{order_id} подтверждён!</b>\n\n"
                f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
                f"┃  📋 <b>ОЖИДАЮЩИЕ ЗАКАЗЫ</b>\n"
                f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
                f"📦 Заказов: <b>{len(orders)}</b>"
            )
            await bot.send_message(
                chat_id=callback.from_user.id,
                text=text,
                reply_markup=get_admin_orders_list_kb(orders),
                parse_mode="HTML"
            )
        else:
            await bot.send_message(
                chat_id=callback.from_user.id,
                text=f"✅ <b>Заказ #{order_id} подтверждён!</b>\n\n📭 Больше нет ожидающих заказов",
                reply_markup=get_admin_menu_kb(),
                parse_mode="HTML"
            )
        
    except Exception as e:
        await callback.answer(f"Ошибка: {e}", show_alert=True)
    
    await callback.answer()


# ==================== ОТКЛОНЕНИЕ ЧЕКА ====================

@router.callback_query(F.data.startswith("admin_reject_"))
async def admin_reject_order(callback: CallbackQuery, bot: Bot):
    """Отклонение чека"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа!", show_alert=True)
        return
    
    parts = callback.data.split("_")
    order_id = int(parts[2])
    user_id = int(parts[3])
    
    order = await db.get_order(order_id)
    if not order:
        await callback.answer("Заказ не найден!", show_alert=True)
        return
    
    await db.update_order_status(order_id, "rejected")
    
    try:
        text = (
            f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
            f"┃  ❌ <b>ЧЕК ОТКЛОНЁН</b>\n"
            f"┗━━━━━━━━━━━━━━━━━━━━━┛"
        )
        
        await bot.send_message(
            chat_id=user_id,
            text=text,
            reply_markup=get_main_menu_kb(),
            parse_mode="HTML"
        )
    except Exception:
        pass
    
    # Возвращаемся к списку
    try:
        await callback.message.delete()
    except:
        pass
    
    orders = await db.get_pending_orders()
    if orders:
        text = (
            f"❌ <b>Заказ #{order_id} отклонён!</b>\n\n"
            f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
            f"┃  📋 <b>ОЖИДАЮЩИЕ ЗАКАЗЫ</b>\n"
            f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
            f"📦 Заказов: <b>{len(orders)}</b>"
        )
        await bot.send_message(
            chat_id=callback.from_user.id,
            text=text,
            reply_markup=get_admin_orders_list_kb(orders),
            parse_mode="HTML"
        )
    else:
        await bot.send_message(
            chat_id=callback.from_user.id,
            text=f"❌ <b>Заказ #{order_id} отклонён!</b>\n\n📭 Больше нет ожидающих заказов",
            reply_markup=get_admin_menu_kb(),
            parse_mode="HTML"
        )
    
    await callback.answer()


# ==================== СТАТИСТИКА ====================

@router.callback_query(F.data == "admin_stats")
async def admin_stats(callback: CallbackQuery):
    """Статистика"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа!", show_alert=True)
        return
    
    stats = await db.get_stats()
    
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  📊 <b>СТАТИСТИКА</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"👥 Пользователей: <b>{stats['users_count']}</b>\n"
        f"📦 Всего заказов: <b>{stats['orders_count']}</b>\n"
        f"✅ Выполнено: <b>{stats['completed_orders']}</b>\n"
        f"⏳ Ожидают: <b>{stats['pending_orders']}</b>\n\n"
        f"💰 <b>Общие продажи:</b>\n"
        f"<code>{stats['total_sales']:,.0f} сум</code>"
    )
    
    await callback.message.edit_text(
        text.replace(",", " "),
        reply_markup=get_admin_menu_kb(),
        parse_mode="HTML"
    )
    await callback.answer()


# ==================== ПОЛЬЗОВАТЕЛИ ====================

@router.callback_query(F.data == "admin_users")
async def admin_users_list(callback: CallbackQuery):
    """Список пользователей"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа!", show_alert=True)
        return
    
    count = await db.get_all_users_count()
    top_users = await db.get_top_buyers(period='all', limit=10)
    
    text = (
        f"┏━━━━━━━━━━━━━━━━━━━━━┓\n"
        f"┃  👥 <b>ПОЛЬЗОВАТЕЛИ</b>\n"
        f"┗━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f"📊 Всего: <b>{count}</b>\n\n"
    )
    
    if top_users:
        text += "🏆 <b>Топ по звёздам:</b>\n\n"
        for i, user in enumerate(top_users, 1):
            name = user.get('first_name') or user.get('username') or "User"
            text += f"{i}. {name} — ⭐ {user['total_stars']}\n"
    
    await callback.message.edit_text(
        text,
        reply_markup=get_admin_menu_kb(),
        parse_mode="HTML"
    )
    await callback.answer()
