"""
KinoBot – Ma'lumotlar bazasi moduli (SQLite + aiosqlite)
Barcha CRUD operatsiyalar shu yerda
"""

import aiosqlite
import logging
from datetime import datetime, timedelta
from config import DATABASE_PATH, ADMIN_IDS

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────
#  INIT – Jadvallarni yaratish
# ─────────────────────────────────────────────
async def init_db():
    """Ma'lumotlar bazasini va jadvallarni yaratadi"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.executescript("""
            PRAGMA journal_mode=WAL;

            -- Foydalanuvchilar
            CREATE TABLE IF NOT EXISTS users (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id     INTEGER UNIQUE NOT NULL,
                username    TEXT,
                full_name   TEXT,
                joined_at   TEXT DEFAULT (datetime('now','localtime')),
                last_active TEXT DEFAULT (datetime('now','localtime'))
            );

            -- Kinolar
            CREATE TABLE IF NOT EXISTS movies (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                file_id     TEXT NOT NULL,
                code        TEXT UNIQUE NOT NULL,
                name        TEXT NOT NULL,
                description TEXT DEFAULT '',
                added_at    TEXT DEFAULT (datetime('now','localtime')),
                added_by    INTEGER
            );

            -- Majburiy kanallar
            CREATE TABLE IF NOT EXISTS channels (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                username    TEXT UNIQUE NOT NULL,
                added_at    TEXT DEFAULT (datetime('now','localtime'))
            );

            -- Asosiy kanal
            CREATE TABLE IF NOT EXISTS main_channel (
                id          INTEGER PRIMARY KEY CHECK (id = 1),
                username    TEXT NOT NULL
            );

            -- Adminlar
            CREATE TABLE IF NOT EXISTS admins (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id     INTEGER UNIQUE NOT NULL,
                added_at    TEXT DEFAULT (datetime('now','localtime'))
            );

            -- Broadcast tarixi
            CREATE TABLE IF NOT EXISTS broadcasts (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                sent_count  INTEGER DEFAULT 0,
                failed_count INTEGER DEFAULT 0,
                sent_at     TEXT DEFAULT (datetime('now','localtime'))
            );
        """)

        # Config dagi adminlarni bazaga qo'shish
        for admin_id in ADMIN_IDS:
            await db.execute(
                "INSERT OR IGNORE INTO admins (user_id) VALUES (?)",
                (admin_id,)
            )
        await db.commit()
    logger.info("✅ Ma'lumotlar bazasi tayyor.")


# ─────────────────────────────────────────────
#  USERS
# ─────────────────────────────────────────────
async def add_or_update_user(user_id: int, username: str, full_name: str):
    """Foydalanuvchini qo'shadi yoki oxirgi faolligini yangilaydi"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("""
            INSERT INTO users (user_id, username, full_name)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                username    = excluded.username,
                full_name   = excluded.full_name,
                last_active = datetime('now','localtime')
        """, (user_id, username, full_name))
        await db.commit()


async def get_all_user_ids() -> list[int]:
    """Barcha foydalanuvchi ID larini qaytaradi"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute("SELECT user_id FROM users")
        rows = await cursor.fetchall()
    return [row[0] for row in rows]


async def get_total_users() -> int:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute("SELECT COUNT(*) FROM users")
        row = await cursor.fetchone()
    return row[0] if row else 0


async def get_month_new_users() -> int:
    """So'nggi 30 kundagi yangi foydalanuvchilar soni"""
    since = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d %H:%M:%S")
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute(
            "SELECT COUNT(*) FROM users WHERE joined_at >= ?", (since,)
        )
        row = await cursor.fetchone()
    return row[0] if row else 0


async def get_active_users_30d() -> int:
    """So'nggi 30 kunda faol foydalanuvchilar"""
    since = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d %H:%M:%S")
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute(
            "SELECT COUNT(*) FROM users WHERE last_active >= ?", (since,)
        )
        row = await cursor.fetchone()
    return row[0] if row else 0


# ─────────────────────────────────────────────
#  MOVIES
# ─────────────────────────────────────────────
async def add_movie(file_id: str, code: str, name: str, description: str, added_by: int) -> bool:
    """Kino qo'shadi. Agar kod mavjud bo'lsa False qaytaradi."""
    try:
        async with aiosqlite.connect(DATABASE_PATH) as db:
            await db.execute(
                "INSERT INTO movies (file_id, code, name, description, added_by) VALUES (?, ?, ?, ?, ?)",
                (file_id, code.strip().lower(), name.strip(), description.strip(), added_by)
            )
            await db.commit()
        return True
    except aiosqlite.IntegrityError:
        return False


async def get_movie_by_code(code: str) -> dict | None:
    """Kod bo'yicha kino topadi"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM movies WHERE code = ?", (code.strip().lower(),)
        )
        row = await cursor.fetchone()
    return dict(row) if row else None


async def search_movies_by_name(query: str) -> list[dict]:
    """Nom bo'yicha kinolarni qidiradi (partial match)"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM movies WHERE LOWER(name) LIKE ? LIMIT 10",
            (f"%{query.strip().lower()}%",)
        )
        rows = await cursor.fetchall()
    return [dict(r) for r in rows]


async def get_total_movies() -> int:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute("SELECT COUNT(*) FROM movies")
        row = await cursor.fetchone()
    return row[0] if row else 0


async def delete_movie_by_code(code: str) -> bool:
    """Kinoni kod bo'yicha o'chiradi. Topilsa True, topilmasa False qaytaradi."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute(
            "DELETE FROM movies WHERE code = ? RETURNING id", (code.strip().lower(),)
        )
        deleted = await cursor.fetchone()
        await db.commit()
    return deleted is not None


async def delete_movie(code: str) -> bool:
    """main.py dagi AttributeError ni bartaraf etish uchun alias funksiya"""
    return await delete_movie_by_code(code)


async def code_exists(code: str) -> bool:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute(
            "SELECT 1 FROM movies WHERE code = ?", (code.strip().lower(),)
        )
        row = await cursor.fetchone()
    return row is not None


# ─────────────────────────────────────────────
#  CHANNELS (Majburiy kanallar)
# ─────────────────────────────────────────────
async def get_required_channels() -> list[str]:
    """Barcha majburiy kanallar username larini qaytaradi"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute("SELECT username FROM channels ORDER BY id")
        rows = await cursor.fetchall()
    return [row[0] for row in rows]


async def add_required_channel(username: str) -> bool:
    """Majburiy kanal qo'shadi. Agar mavjud bo'lsa False qaytaradi."""
    uname = username.strip()
    if not uname.startswith("@"):
        uname = "@" + uname
    try:
        async with aiosqlite.connect(DATABASE_PATH) as db:
            await db.execute("INSERT INTO channels (username) VALUES (?)", (uname,))
            await db.commit()
        return True
    except aiosqlite.IntegrityError:
        return False


async def remove_required_channel(username: str):
    """Majburiy kanalni o'chiradi"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("DELETE FROM channels WHERE username = ?", (username,))
        await db.commit()


async def get_channel_count() -> int:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute("SELECT COUNT(*) FROM channels")
        row = await cursor.fetchone()
    return row[0] if row else 0


# ─────────────────────────────────────────────
#  MAIN CHANNEL (Asosiy kanal)
# ─────────────────────────────────────────────
async def get_main_channel() -> str | None:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute("SELECT username FROM main_channel WHERE id = 1")
        row = await cursor.fetchone()
    return row[0] if row else None


async def set_main_channel(username: str):
    uname = username.strip()
    if not uname.startswith("@"):
        uname = "@" + uname
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("""
            INSERT INTO main_channel (id, username) VALUES (1, ?)
            ON CONFLICT(id) DO UPDATE SET username = excluded.username
        """, (uname,))
        await db.commit()


# ─────────────────────────────────────────────
#  ADMINS
# ─────────────────────────────────────────────
async def get_admin_ids() -> list[int]:
    """Barcha admin ID larini qaytaradi"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute("SELECT user_id FROM admins")
        rows = await cursor.fetchall()
    ids = [row[0] for row in rows]
    # Config dagi adminlarni ham qo'shish (bazada bo'lmasa)
    for aid in ADMIN_IDS:
        if aid not in ids:
            ids.append(aid)
    return ids


async def is_admin(user_id: int) -> bool:
    admin_ids = await get_admin_ids()
    return user_id in admin_ids


async def add_admin(user_id: int) -> bool:
    """Admin qo'shadi. Agar allaqachon admin bo'lsa False qaytaradi."""
    try:
        async with aiosqlite.connect(DATABASE_PATH) as db:
            await db.execute("INSERT INTO admins (user_id) VALUES (?)", (user_id,))
            await db.commit()
        return True
    except aiosqlite.IntegrityError:
        return False


async def get_admin_count() -> int:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute("SELECT COUNT(*) FROM admins")
        row = await cursor.fetchone()
    return row[0] if row else 0


# ─────────────────────────────────────────────
#  BROADCAST
# ─────────────────────────────────────────────
async def save_broadcast(sent: int, failed: int):
    """Broadcast natijasini saqlaydi"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            "INSERT INTO broadcasts (sent_count, failed_count) VALUES (?, ?)",
            (sent, failed)
        )
        await db.commit()


async def get_total_broadcasts() -> int:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute("SELECT COUNT(*) FROM broadcasts")
        row = await cursor.fetchone()
    return row[0] if row else 0


# ─────────────────────────────────────────────
#  STATISTICS
# ─────────────────────────────────────────────
async def get_full_stats() -> dict:
    """To'liq statistika qaytaradi"""
    return {
        "month_users":      await get_month_new_users(),
        "active_users":     await get_active_users_30d(),
        "total_movies":     await get_total_movies(),
        "total_broadcasts": await get_total_broadcasts(),
        "admin_count":      await get_admin_count(),
        "channel_count":    await get_channel_count(),
        "total_users":      await get_total_users(),
    }