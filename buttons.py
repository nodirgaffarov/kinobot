"""
KinoBot – Tugmalar moduli
Barcha ReplyKeyboard va InlineKeyboard shu yerda
"""

from telegram import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)


# ─────────────────────────────────────────────
#  FOYDALANUVCHI REPLY KEYBOARD
# ─────────────────────────────────────────────
def user_main_keyboard() -> ReplyKeyboardMarkup:
    """Oddiy foydalanuvchi uchun asosiy menyu"""
    keyboard = [
        [KeyboardButton("🎬 Kino izlash")],
        [KeyboardButton("👤 Admin")],
    ]
    return ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True,
        one_time_keyboard=False,
    )


# ─────────────────────────────────────────────
#  ADMIN REPLY KEYBOARD
# ─────────────────────────────────────────────
def admin_main_keyboard() -> ReplyKeyboardMarkup:
    """Admin uchun asosiy menyu"""
    keyboard = [
        [KeyboardButton("➕ Kino qo'shish"),   KeyboardButton("🗑️ Kino o'chirish")],
        [KeyboardButton("📡 Majburiy kanallar"), KeyboardButton("🎯 Asosiy kanal")],
        [KeyboardButton("👥 Admin qo'shish"),  KeyboardButton("📨 Xabar yuborish")],
        [KeyboardButton("📊 Kanal statistikasi")],
    ]
    return ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True,
        one_time_keyboard=False,
    )


# ─────────────────────────────────────────────
#  OBUNA TEKSHIRISH INLINE KEYBOARD
# ─────────────────────────────────────────────
def subscription_keyboard(channels: list[str]) -> InlineKeyboardMarkup:
    """
    Har bir kanal uchun tugma + tekshirish tugmasi
    channels: ['@kanal1', '@kanal2', ...]
    """
    buttons = []
    for ch in channels:
        username = ch.lstrip("@")
        buttons.append([
            InlineKeyboardButton(
                text=f"📢 {ch}",
                url=f"https://t.me/{username}"
            )
        ])
    buttons.append([
        InlineKeyboardButton(text="✅ Tekshirish", callback_data="check_sub")
    ])
    return InlineKeyboardMarkup(buttons)


# ─────────────────────────────────────────────
#  KINO IZLASH INLINE KEYBOARD
# ─────────────────────────────────────────────
def search_type_keyboard() -> InlineKeyboardMarkup:
    """Kino izlash usullarini tanlash"""
    buttons = [
        [InlineKeyboardButton("📺 Barcha kinolarni ko'rish", callback_data="search_all")],
        [InlineKeyboardButton("🔍 Nom orqali qidirish",     callback_data="search_name")],
        [InlineKeyboardButton("📝 Kod orqali qidirish",     callback_data="search_code")],
    ]
    return InlineKeyboardMarkup(buttons)


# ─────────────────────────────────────────────
#  KINO NATIJASI INLINE KEYBOARD
# ─────────────────────────────────────────────
def movie_results_keyboard(movies: list[dict]) -> InlineKeyboardMarkup:
    """
    Nom bo'yicha qidiruv natijalari
    movies: [{'code': '001', 'name': 'Film nomi'}, ...]
    """
    buttons = []
    for movie in movies:
        buttons.append([
            InlineKeyboardButton(
                text=f"🎬 {movie['name']}",
                callback_data=f"get_movie_{movie['code']}"
            )
        ])
    return InlineKeyboardMarkup(buttons)


# ─────────────────────────────────────────────
#  MAJBURIY KANALLAR INLINE KEYBOARD (admin)
# ─────────────────────────────────────────────
def channels_list_keyboard(channels: list[str]) -> InlineKeyboardMarkup:
    """
    Admin panelda kanallar ro'yxati
    Har bir kanal – link tugma
    Oxirida 'Kanal qo'shish' tugmasi
    """
    buttons = []
    for ch in channels:
        username = ch.lstrip("@")
        buttons.append([
            InlineKeyboardButton(
                text=f"📢 {ch}",
                url=f"https://t.me/{username}"
            ),
            InlineKeyboardButton(
                text="🗑️ O'chirish",
                callback_data=f"del_channel_{ch}"
            )
        ])
    buttons.append([
        InlineKeyboardButton(text="➕ Kanal qo'shish", callback_data="add_channel_btn")
    ])
    return InlineKeyboardMarkup(buttons)


# ─────────────────────────────────────────────
#  BROADCAST TASDIQLASH KEYBOARD
# ─────────────────────────────────────────────
def broadcast_confirm_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton("✅ Hammaga yuborish", callback_data="broadcast_confirm"),
            InlineKeyboardButton("❌ Bekor qilish",     callback_data="broadcast_cancel"),
        ]
    ]
    return InlineKeyboardMarkup(buttons)


# ─────────────────────────────────────────────
#  BEKOR QILISH KEYBOARD (suhbat paytida)
# ─────────────────────────────────────────────
def cancel_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        [[KeyboardButton("❌ Bekor qilish")]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
