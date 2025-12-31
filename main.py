"""
Главный файл запуска Telegram бота
Бот для продажи Telegram Stars и виртуальных номеров
"""
import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties

from config import config
from database import db
from handlers import user_router, admin_router, orders_router


# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    stream=sys.stdout
)
logger = logging.getLogger(__name__)


async def on_startup(bot: Bot):
    """Действия при запуске бота"""
    # Создаём таблицы в БД
    await db.create_tables()
    logger.info("База данных инициализирована")
    
    # Уведомляем админов о запуске
    for admin_id in config.ADMIN_IDS:
        try:
            await bot.send_message(
                chat_id=admin_id,
                text="🚀 <b>Бот запущен!</b>\n\nИспользуйте /admin для доступа к панели.",
                parse_mode="HTML"
            )
        except Exception as e:
            logger.warning(f"Не удалось уведомить админа {admin_id}: {e}")
    
    logger.info("Бот успешно запущен!")


async def on_shutdown(bot: Bot):
    """Действия при остановке бота"""
    logger.info("Бот остановлен")


async def main():
    """Главная функция запуска"""
    # Проверка токена
    if config.BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        logger.error("❌ Укажите токен бота в config.py или переменной окружения BOT_TOKEN!")
        return
    
    # Проверка админов
    if not config.ADMIN_IDS:
        logger.warning("⚠️ Не указаны ID администраторов! Укажите их в переменной ADMIN_IDS.")
    
    # Создаём бота и диспетчер
    bot = Bot(
        token=config.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    
    # Используем MemoryStorage для FSM
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    
    # Регистрируем роутеры
    dp.include_router(user_router)
    dp.include_router(orders_router)
    dp.include_router(admin_router)
    
    # Регистрируем события запуска и остановки
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)
    
    # Удаляем вебхук и запускаем polling
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        logger.info("Запуск polling...")
        await dp.start_polling(
            bot, 
            allowed_updates=dp.resolve_used_update_types(),
            handle_signals=False
        )
    except Exception as e:
        logger.error(f"Ошибка polling: {e}")
        raise
    finally:
        await bot.session.close()


if __name__ == "__main__":
    import time
    restart_delay = 5
    
    while True:
        try:
            asyncio.run(main())
        except KeyboardInterrupt:
            logger.info("Бот остановлен пользователем")
            break
        except SystemExit:
            logger.info("Бот остановлен системой")
            break
        except Exception as e:
            logger.error(f"Критическая ошибка: {e}")
            logger.info(f"Перезапуск бота через {restart_delay} секунд...")
            time.sleep(restart_delay)
            logger.info("Перезапуск...")
            continue
