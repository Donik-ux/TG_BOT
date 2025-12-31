"""
Модуль работы с базой данных SQLite
"""
import sqlite3
import aiosqlite
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from config import config


class Database:
    def __init__(self, db_path: str = config.DATABASE_PATH):
        self.db_path = db_path
    
    async def create_tables(self):
        """Создание всех таблиц"""
        async with aiosqlite.connect(self.db_path) as db:
            # Таблица пользователей
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    telegram_id INTEGER UNIQUE NOT NULL,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    balance REAL DEFAULT 0,
                    total_purchases REAL DEFAULT 0,
                    total_stars INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Таблица заказов
            await db.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    order_type TEXT NOT NULL,
                    product_name TEXT NOT NULL,
                    quantity INTEGER DEFAULT 1,
                    price REAL NOT NULL,
                    status TEXT DEFAULT 'pending',
                    receipt_photo_id TEXT,
                    admin_message_id INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completed_at TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(telegram_id)
                )
            """)
            
            # Таблица истории покупок
            await db.execute("""
                CREATE TABLE IF NOT EXISTS purchase_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    order_id INTEGER NOT NULL,
                    order_type TEXT NOT NULL,
                    product_name TEXT NOT NULL,
                    price REAL NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(telegram_id),
                    FOREIGN KEY (order_id) REFERENCES orders(id)
                )
            """)
            
            await db.commit()
    
    # ==================== ПОЛЬЗОВАТЕЛИ ====================
    
    async def add_user(self, telegram_id: int, username: str = None, 
                       first_name: str = None, last_name: str = None) -> bool:
        """Добавление нового пользователя"""
        async with aiosqlite.connect(self.db_path) as db:
            try:
                await db.execute("""
                    INSERT OR IGNORE INTO users (telegram_id, username, first_name, last_name)
                    VALUES (?, ?, ?, ?)
                """, (telegram_id, username, first_name, last_name))
                await db.commit()
                return True
            except Exception:
                return False
    
    async def get_user(self, telegram_id: int) -> Optional[Dict[str, Any]]:
        """Получение пользователя по telegram_id"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM users WHERE telegram_id = ?", (telegram_id,)
            ) as cursor:
                row = await cursor.fetchone()
                if row:
                    return dict(row)
                return None
    
    async def update_user_balance(self, telegram_id: int, amount: float):
        """Обновление баланса пользователя"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                UPDATE users SET balance = balance + ? WHERE telegram_id = ?
            """, (amount, telegram_id))
            await db.commit()
    
    async def update_user_stats(self, telegram_id: int, purchase_amount: float, stars: int = 0):
        """Обновление статистики покупок пользователя"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                UPDATE users 
                SET total_purchases = total_purchases + ?,
                    total_stars = total_stars + ?
                WHERE telegram_id = ?
            """, (purchase_amount, stars, telegram_id))
            await db.commit()
    
    async def get_all_users_count(self) -> int:
        """Получение количества всех пользователей"""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT COUNT(*) FROM users") as cursor:
                row = await cursor.fetchone()
                return row[0] if row else 0
    
    # ==================== ЗАКАЗЫ ====================
    
    async def create_order(self, user_id: int, order_type: str, product_name: str,
                          quantity: int, price: float) -> int:
        """Создание нового заказа"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                INSERT INTO orders (user_id, order_type, product_name, quantity, price)
                VALUES (?, ?, ?, ?, ?)
            """, (user_id, order_type, product_name, quantity, price))
            await db.commit()
            return cursor.lastrowid
    
    async def get_order(self, order_id: int) -> Optional[Dict[str, Any]]:
        """Получение заказа по ID"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM orders WHERE id = ?", (order_id,)
            ) as cursor:
                row = await cursor.fetchone()
                if row:
                    return dict(row)
                return None
    
    async def get_user_orders(self, user_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """Получение заказов пользователя"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("""
                SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC LIMIT ?
            """, (user_id, limit)) as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
    
    async def get_pending_orders(self) -> List[Dict[str, Any]]:
        """Получение всех ожидающих заказов"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("""
                SELECT o.*, u.username, u.first_name 
                FROM orders o
                JOIN users u ON o.user_id = u.telegram_id
                WHERE o.status = 'pending' OR o.status = 'waiting_receipt'
                ORDER BY o.created_at DESC
            """) as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
    
    async def update_order_status(self, order_id: int, status: str):
        """Обновление статуса заказа"""
        async with aiosqlite.connect(self.db_path) as db:
            if status == 'completed':
                await db.execute("""
                    UPDATE orders SET status = ?, completed_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (status, order_id))
            else:
                await db.execute("""
                    UPDATE orders SET status = ? WHERE id = ?
                """, (status, order_id))
            await db.commit()
    
    async def update_order_receipt(self, order_id: int, photo_id: str):
        """Добавление фото чека к заказу"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                UPDATE orders SET receipt_photo_id = ?, status = 'pending'
                WHERE id = ?
            """, (photo_id, order_id))
            await db.commit()
    
    async def update_order_admin_message(self, order_id: int, message_id: int):
        """Сохранение ID сообщения админу"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                UPDATE orders SET admin_message_id = ? WHERE id = ?
            """, (message_id, order_id))
            await db.commit()
    
    async def get_last_pending_order(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Получение последнего ожидающего заказа пользователя"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("""
                SELECT * FROM orders 
                WHERE user_id = ? AND (status = 'waiting_receipt' OR status = 'pending')
                ORDER BY created_at DESC LIMIT 1
            """, (user_id,)) as cursor:
                row = await cursor.fetchone()
                if row:
                    return dict(row)
                return None
    
    # ==================== ИСТОРИЯ ПОКУПОК ====================
    
    async def add_purchase_history(self, user_id: int, order_id: int, 
                                   order_type: str, product_name: str, price: float):
        """Добавление записи в историю покупок"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO purchase_history (user_id, order_id, order_type, product_name, price)
                VALUES (?, ?, ?, ?, ?)
            """, (user_id, order_id, order_type, product_name, price))
            await db.commit()
    
    async def get_purchase_history(self, user_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """Получение истории покупок пользователя"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("""
                SELECT * FROM purchase_history 
                WHERE user_id = ? 
                ORDER BY created_at DESC LIMIT ?
            """, (user_id, limit)) as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
    
    # ==================== РЕЙТИНГИ ====================
    
    async def get_top_buyers(self, period: str = 'all', limit: int = 10) -> List[Dict[str, Any]]:
        """
        Получение топа покупателей
        period: 'day', 'week', 'year', 'all'
        """
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            
            if period == 'day':
                date_filter = datetime.now() - timedelta(days=1)
            elif period == 'week':
                date_filter = datetime.now() - timedelta(weeks=1)
            elif period == 'year':
                date_filter = datetime.now() - timedelta(days=365)
            else:
                date_filter = None
            
            if date_filter:
                query = """
                    SELECT u.telegram_id, u.username, u.first_name,
                           COALESCE(SUM(ph.price), 0) as period_purchases,
                           u.total_stars
                    FROM users u
                    LEFT JOIN purchase_history ph ON u.telegram_id = ph.user_id 
                        AND ph.created_at >= ?
                    GROUP BY u.telegram_id
                    HAVING period_purchases > 0
                    ORDER BY period_purchases DESC
                    LIMIT ?
                """
                async with db.execute(query, (date_filter.isoformat(), limit)) as cursor:
                    rows = await cursor.fetchall()
            else:
                query = """
                    SELECT telegram_id, username, first_name, 
                           total_purchases as period_purchases, total_stars
                    FROM users
                    WHERE total_purchases > 0
                    ORDER BY total_purchases DESC
                    LIMIT ?
                """
                async with db.execute(query, (limit,)) as cursor:
                    rows = await cursor.fetchall()
            
            return [dict(row) for row in rows]
    
    # ==================== СТАТИСТИКА ДЛЯ АДМИНА ====================
    
    async def get_stats(self) -> Dict[str, Any]:
        """Получение общей статистики"""
        async with aiosqlite.connect(self.db_path) as db:
            # Общее количество пользователей
            async with db.execute("SELECT COUNT(*) FROM users") as cursor:
                users_count = (await cursor.fetchone())[0]
            
            # Общее количество заказов
            async with db.execute("SELECT COUNT(*) FROM orders") as cursor:
                orders_count = (await cursor.fetchone())[0]
            
            # Выполненные заказы
            async with db.execute(
                "SELECT COUNT(*) FROM orders WHERE status = 'completed'"
            ) as cursor:
                completed_orders = (await cursor.fetchone())[0]
            
            # Ожидающие заказы
            async with db.execute(
                "SELECT COUNT(*) FROM orders WHERE status = 'pending'"
            ) as cursor:
                pending_orders = (await cursor.fetchone())[0]
            
            # Общая сумма продаж
            async with db.execute(
                "SELECT COALESCE(SUM(price), 0) FROM orders WHERE status = 'completed'"
            ) as cursor:
                total_sales = (await cursor.fetchone())[0]
            
            return {
                "users_count": users_count,
                "orders_count": orders_count,
                "completed_orders": completed_orders,
                "pending_orders": pending_orders,
                "total_sales": total_sales
            }


# Глобальный экземпляр базы данных
db = Database()
