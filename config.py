"""
KinoBot – Sozlamalar moduli
Bot tokeni va asosiy sozlamalar shu yerda
"""

# ==================== BOT TOKENI ====================
BOT_TOKEN = "8925530375:AAFj9aNRd3wxNs1B7hVG1HyW5lQiHXmuvsw"

# ==================== BIRINCHI ADMIN ====================
# Telegram user_id (int). Bir nechta admin bo'lsa vergul bilan ajrating: [123, 456]
ADMIN_IDS = [8230858921]

# ==================== BOT NOMI ====================
BOT_NAME = "Chaqnoq Kino Bot"

# ==================== MA'LUMOTLAR BAZASI ====================
DATABASE_PATH = "kinobot.db"

# ==================== EMOJI KONSTANTLARI ====================
EMOJI = {
    "movie":       "🎬",
    "search":      "🔍",
    "code":        "📝",
    "check":       "✅",
    "error":       "❌",
    "info":        "ℹ️",
    "warning":     "⚠️",
    "users":       "👥",
    "stats":       "📊",
    "add":         "➕",
    "delete":      "🗑️",
    "broadcast":   "📢",
    "channel":     "📡",
    "admin":       "👤",
    "star":        "⭐",
    "arrow":       "▶️",
    "back":        "🔙",
    "home":        "🏠",
    "calendar":    "📅",
    "message":     "💬",
    "success":     "🎉",
    "lock":        "🔒",
    "key":         "🔑",
    "fire":        "🔥",
    "new":         "🆕",
}

# ==================== XABARLAR ====================
MSG = {
    "welcome_no_sub": (
        "👋 Salom, <b>{name}</b>!\n\n"
        "🎬 <b>{bot_name}</b> ga xush kelibsiz!\n\n"
        "📢 Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling:"
    ),
    "welcome_sub": (
        "🎉 Siz obuna bo'ldingiz! Marhamat, botdan foydalanishingiz mumkin.\n\n"
        "🎬 <b>{bot_name}</b> – Kino izlash va ko'rish uchun tayyor!\n\n"
        "👇 Quyidagi tugmalardan birini tanlang:"
    ),
    "already_sub": (
        "👋 Salom, <b>{name}</b>!\n\n"
        "🎬 <b>{bot_name}</b> ga xush kelibsiz!\n"
        "👇 Quyidagi tugmalardan birini tanlang:"
    ),
    "not_subscribed": (
        "❗ Siz hali barcha kanallarga obuna bo'lmagansiz!\n\n"
        "Iltimos, quyidagi barcha kanallarga obuna bo'ling va <b>✅ Tekshirish</b> tugmasini bosing:"
    ),
    "not_admin":       "❌ Sizda admin huquqlari yo'q!",
    "search_menu":     "🎬 Kinoni qanday izlamoqchisiz?",
    "enter_name":      "🔍 Kino nomini kiriting:",
    "enter_code":      "📝 Kino kodini kiriting:",
    "movie_not_found": "❌ Kino topilmadi. Boshqa nom yoki kod bilan urinib ko'ring.",
    "no_main_channel": "⚠️ Asosiy kino kanali hali o'rnatilmagan.",
    "add_video":       "🎥 Kino videosini yuboring:",
    "add_code":        "📝 Kino uchun maxsus kod kiriting (faqat raqam yoki harflar):",
    "add_name":        "✏️ Kino nomini kiriting:",
    "add_desc":        "📖 Kino tavsifini kiriting (yoki /skip bosing):",
    "movie_added":     "✅ Kino muvaffaqiyatli qo'shildi!\n\n🎬 Nom: <b>{name}</b>\n📝 Kod: <code>{code}</code>",
    "code_exists":     "❌ Bu kod allaqachon mavjud! Boshqa kod kiriting:",
    "channels_list":   "📡 <b>Majburiy kanallar ro'yxati:</b>",
    "no_channels":     "📭 Hozircha majburiy kanallar yo'q.",
    "enter_channel":   "📡 Kanal username ni kiriting (masalan: @mening_kanalim):\n\n⚠️ <b>Diqqat:</b> Bot o'sha kanalda admin bo'lishi kerak!",
    "channel_added":   "✅ Kanal muvaffaqiyatli qo'shildi: <b>{channel}</b>",
    "channel_exists":  "⚠️ Bu kanal allaqachon ro'yxatda mavjud!",
    "enter_main_ch":   "🎯 Asosiy kino kanali username ini kiriting (masalan: @kino_kanal):",
    "main_ch_set":     "✅ Asosiy kino kanali o'rnatildi: <b>{channel}</b>",
    "enter_admin_id":  "👤 Yangi admin Telegram ID sini kiriting:",
    "admin_added":     "✅ Yangi admin qo'shildi! ID: <code>{admin_id}</code>",
    "admin_exists":    "⚠️ Bu foydalanuvchi allaqachon admin!",
    "broadcast_enter": "📨 Yubormoqchi bo'lgan xabaringizni yozing (matn, rasm, video – istalgan tur):",
    "broadcast_confirm": "📨 Xabarni <b>{count}</b> ta foydalanuvchiga yubormoqchimisiz?",
    "broadcast_done":  (
        "📊 <b>Xabar yuborish natijasi:</b>\n\n"
        "📅 Vaqt: {time}\n"
        "✅ Yuborildi: <b>{sent}</b> ta\n"
        "❌ Yuborilmadi: <b>{failed}</b> ta\n"
        "👥 Jami: <b>{total}</b> ta"
    ),
    "stats": (
        "📊 <b>Bot statistikasi:</b>\n\n"
        "📅 Joriy oy yangi foydalanuvchilar: <b>{month_users}</b>\n"
        "👥 Botdan foydalangan (30 kun): <b>{active_users}</b>\n"
        "🎬 Jami kinolar: <b>{total_movies}</b>\n"
        "📨 Jami xabarlar: <b>{total_broadcasts}</b>\n"
        "👤 Adminlar soni: <b>{admin_count}</b>\n"
        "📡 Majburiy kanallar: <b>{channel_count}</b>\n"
        "👥 Jami foydalanuvchilar: <b>{total_users}</b>"
    ),
    "cancel":  "🔙 Bekor qilindi.",
    "error":   "❌ Xatolik yuz berdi. Iltimos, qayta urinib ko'ring.",
}
