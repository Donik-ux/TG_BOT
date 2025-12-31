"""
Модуль обработчиков
"""
from handlers.user import router as user_router
from handlers.admin import router as admin_router
from handlers.orders import router as orders_router

__all__ = ['user_router', 'admin_router', 'orders_router']
