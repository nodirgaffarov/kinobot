"""
KinoBot – Asosiy fayl
Barcha handlerlar, ConversationHandler holatlari va bot ishga tushirish
"""

import logging
import asyncio
from datetime import datetime
from telegram import Update, Message
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    filters,
    ContextTypes,
)
from telegram.error import TelegramError
from telegram.constants import ParseMode

import config
import database as db
import buttons as btn

# ─────────────────────────────────────────────
#  LOGGING
# ─────────────────────────────────────────────
logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────
#  CONVERSATION HOLATLARI
# ─────────────────────────────────────────────
# Kino qo'shish
MOVIE_VIDEO, MOVIE_CODE, MOVIE_NAME, MOVIE_DESC = range(4)
# Kino izlash
SEARCH_BY_NAME, SEARCH_BY_CODE = range(4, 6)
# Admin panel
ADD_CHANNEL, SET_MAIN_CHANNEL, ADD_ADMIN_ID = range(6, 9)
# Broadcast
BROADCAST_MSG = range(9, 10)
# Kino o'chirish
DELETE_MOVIE_CODE = 10


# ─────────────────────────────────────────────
#  YORDAMCHI FUNKSIYALAR
# ─────────────────────────────────────────────
async def check_subscription(bot, user_id: int, channels: list[str]) -> list[str]:
    """
    Foydalanuvchi obuna bo'lmagan kanallar ro'yxatini qaytaradi.
    Bo'sh ro'yxat → barcha kanallarga obuna bo'lgan.
    """
    not_subscribed = []
    for ch in channels:
        username = ch.lstrip("@")
        try:
            member = await bot.get_chat_member(f"@{username}", user_id)
            if member.status in ("left", "kicked", "banned"):
                not_subscribed.append(ch)
        except TelegramError:
            not_subscribed.append(ch)
    return not_subscribed


def get_user_display_name(user) -> str:
    return user.full_name or user.first_name or "Foydalanuvchi"


async def send_movie(message: Message, movie: dict):
    """Kino ma'lumotlarini foydalanuvchiga yuboradi"""
    caption = (
        f"🎬 <b>{movie['name']}</b>\n\n"
        f"📝 Kod: <code>{movie['code']}</code>\n"
    )
    if movie.get("description"):
        caption += f"\n📖 {movie['description']}"
    await message.reply_video(
        video=movie["file_id"],
        caption=caption,
        parse_mode=ParseMode.HTML,
    )


# ─────────────────────────────────────────────
#  /START HANDLER
# ─────────────────────────────────────────────
async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await db.add_or_update_user(
        user.id,
        user.username or "",
        user.full_name or user.first_name or "",
    )

    required_channels = await db.get_required_channels()
    is_user_admin = await db.is_admin(user.id)
    name = get_user_display_name(user)

    if required_channels:
        not_sub = await check_subscription(context.bot, user.id, required_channels)
        if not_sub:
            await update.message.reply_text(
                text=config.MSG["welcome_no_sub"].format(
                    name=name, bot_name=config.BOT_NAME
                ),
                parse_mode=ParseMode.HTML,
                reply_markup=btn.subscription_keyboard(not_sub),
            )
            return

    if is_user_admin:
        keyboard = btn.admin_main_keyboard()
    else:
        keyboard = btn.user_main_keyboard()

    await update.message.reply_text(
        text=config.MSG["already_sub"].format(
            name=name, bot_name=config.BOT_NAME
        ),
        parse_mode=ParseMode.HTML,
        reply_markup=keyboard,
    )


# ─────────────────────────────────────────────
#  OBUNA TEKSHIRISH CALLBACK
# ─────────────────────────────────────────────
async def check_sub_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user = query.from_user

    required_channels = await db.get_required_channels()
    is_user_admin = await db.is_admin(user.id)
    name = get_user_display_name(user)

    if required_channels:
        not_sub = await check_subscription(context.bot, user.id, required_channels)
        if not_sub:
            await query.edit_message_text(
                text=config.MSG["not_subscribed"],
                parse_mode=ParseMode.HTML,
                reply_markup=btn.subscription_keyboard(not_sub),
            )
            return

    if is_user_admin:
        keyboard = btn.admin_main_keyboard()
    else:
        keyboard = btn.user_main_keyboard()

    await query.edit_message_text(
        text=config.MSG["welcome_sub"].format(
            name=name, bot_name=config.BOT_NAME
        ),
        parse_mode=ParseMode.HTML,
    )
    await context.bot.send_message(
        chat_id=user.id,
        text="👇 Menyu:",
        reply_markup=keyboard,
    )


# ─────────────────────────────────────────────
#  FOYDALANUVCHI: KINO IZLASH
# ─────────────────────────────────────────────
async def search_menu_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        text=config.MSG["search_menu"],
        reply_markup=btn.search_type_keyboard(),
    )


async def search_all_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    main_ch = await db.get_main_channel()
    if not main_ch:
        await query.answer(config.MSG["no_main_channel"], show_alert=True)
        return

    username = main_ch.lstrip("@")
    await query.edit_message_text(
        text=f"📺 Barcha kinolarni ko'rish uchun asosiy kanalga o'ting:\n\n{main_ch}",
        parse_mode=ParseMode.HTML,
        reply_markup=InlineKeyboardMarkup_from_url(main_ch, username),
    )


def InlineKeyboardMarkup_from_url(display: str, username: str):
    from telegram import InlineKeyboardMarkup, InlineKeyboardButton
    return InlineKeyboardMarkup([[
        InlineKeyboardButton(f"▶️ {display}", url=f"https://t.me/{username}")
    ]])


async def search_name_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        text=config.MSG["enter_name"],
        parse_mode=ParseMode.HTML,
    )
    return SEARCH_BY_NAME


async def search_name_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query_text = update.message.text.strip()
    if query_text == "❌ Bekor qilish":
        return await cancel_conv(update, context)

    movies = await db.search_movies_by_name(query_text)
    if not movies:
        await update.message.reply_text(config.MSG["movie_not_found"])
        return ConversationHandler.END

    if len(movies) == 1:
        await send_movie(update.message, movies[0])
    else:
        await update.message.reply_text(
            text=f"🔍 <b>{len(movies)} ta kino topildi:</b>",
            parse_mode=ParseMode.HTML,
            reply_markup=btn.movie_results_keyboard(movies),
        )
    return ConversationHandler.END


async def search_code_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        text=config.MSG["enter_code"],
        parse_mode=ParseMode.HTML,
    )
    return SEARCH_BY_CODE


async def search_code_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    code = update.message.text.strip()
    if code == "❌ Bekor qilish":
        return await cancel_conv(update, context)

    movie = await db.get_movie_by_code(code)
    if not movie:
        await update.message.reply_text(config.MSG["movie_not_found"])
        return ConversationHandler.END

    await send_movie(update.message, movie)
    return ConversationHandler.END


async def get_movie_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    code = query.data.replace("get_movie_", "")
    movie = await db.get_movie_by_code(code)
    if not movie:
        await query.answer(config.MSG["movie_not_found"], show_alert=True)
        return
    await send_movie(query.message, movie)


# ─────────────────────────────────────────────
#  FOYDALANUVCHI: ADMIN TUGMASI
# ─────────────────────────────────────────────
async def admin_contact_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    admin_ids = await db.get_admin_ids()
    lines = []
    for aid in admin_ids:
        try:
            chat = await context.bot.get_chat(aid)
            if chat.username:
                lines.append(f"👤 @{chat.username}")
            else:
                lines.append(f"👤 {chat.full_name} (ID: {aid})")
        except TelegramError:
            lines.append(f"👤 ID: {aid}")

    text = "👤 <b>Adminlar:</b>\n\n" + "\n".join(lines)
    await update.message.reply_text(text, parse_mode=ParseMode.HTML)


# ─────────────────────────────────────────────
#  ADMIN: KINO QO'SHISH
# ─────────────────────────────────────────────
async def add_movie_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await db.is_admin(update.effective_user.id):
        await update.message.reply_text(config.MSG["not_admin"])
        return ConversationHandler.END

    await update.message.reply_text(
        config.MSG["add_video"],
        reply_markup=btn.cancel_keyboard(),
    )
    return MOVIE_VIDEO


async def add_movie_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ Bekor qilish":
        return await cancel_conv(update, context)

    video = update.message.video or update.message.document
    if not video:
        await update.message.reply_text("❌ Iltimos, video yuboring!")
        return MOVIE_VIDEO

    context.user_data["movie_file_id"] = video.file_id
    await update.message.reply_text(
        config.MSG["add_code"],
        reply_markup=btn.cancel_keyboard(),
    )
    return MOVIE_CODE


async def add_movie_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ Bekor qilish":
        return await cancel_conv(update, context)

    code = update.message.text.strip()
    if not code or " " in code:
        await update.message.reply_text("❌ Kod bo'sh yoki bo'shliqli bo'lmasin! Qayta kiriting:")
        return MOVIE_CODE

    if await db.code_exists(code):
        await update.message.reply_text(config.MSG["code_exists"])
        return MOVIE_CODE

    context.user_data["movie_code"] = code
    await update.message.reply_text(
        config.MSG["add_name"],
        reply_markup=btn.cancel_keyboard(),
    )
    return MOVIE_NAME


async def add_movie_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ Bekor qilish":
        return await cancel_conv(update, context)

    context.user_data["movie_name"] = update.message.text.strip()
    await update.message.reply_text(
        config.MSG["add_desc"] + "\n\n<i>Tavsif kiritmasa /skip bosing</i>",
        parse_mode=ParseMode.HTML,
        reply_markup=btn.cancel_keyboard(),
    )
    return MOVIE_DESC


async def add_movie_desc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ Bekor qilish":
        return await cancel_conv(update, context)

    desc = "" if update.message.text in ("/skip", "skip") else update.message.text.strip()

    success = await db.add_movie(
        file_id=context.user_data["movie_file_id"],
        code=context.user_data["movie_code"],
        name=context.user_data["movie_name"],
        description=desc,
        added_by=update.effective_user.id,
    )

    is_user_admin = await db.is_admin(update.effective_user.id)
    keyboard = btn.admin_main_keyboard() if is_user_admin else btn.user_main_keyboard()

    if success:
        await update.message.reply_text(
            config.MSG["movie_added"].format(
                name=context.user_data["movie_name"],
                code=context.user_data["movie_code"],
            ),
            parse_mode=ParseMode.HTML,
            reply_markup=keyboard,
        )
    else:
        await update.message.reply_text(config.MSG["error"], reply_markup=keyboard)

    context.user_data.clear()
    return ConversationHandler.END


# ─────────────────────────────────────────────
#  ADMIN: KINO O'CHIRISH (YANGI QO'SHILGAN QISM)
# ─────────────────────────────────────────────
async def delete_movie_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🗑️ Kino o'chirishni boshlash"""
    if not await db.is_admin(update.effective_user.id):
        await update.message.reply_text(config.MSG["not_admin"])
        return ConversationHandler.END

    await update.message.reply_text(
        "🗑️ O'chiriladigan film kodini kiriting:",
        reply_markup=btn.cancel_keyboard(),
    )
    return DELETE_MOVIE_CODE


async def delete_movie_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Kino kodi kelganda o'chirish qismi"""
    if update.message.text == "❌ Bekor qilish":
        return await cancel_conv(update, context)

    code = update.message.text.strip()
    movie = await db.get_movie_by_code(code)

    if not movie:
        await update.message.reply_text("❌ Bunday kodli kino topilmadi! Qayta kiriting:")
        return DELETE_MOVIE_CODE

    # Bazadan o'chirish funksiyasi (database.py da bo'lishi shart)
    # Agar db faylingizda boshqacharoq nomlansa, o'shanga o'zgartiring
    success = await db.delete_movie(code) 
    
    is_user_admin = await db.is_admin(update.effective_user.id)
    keyboard = btn.admin_main_keyboard() if is_user_admin else btn.user_main_keyboard()

    if success:
        await update.message.reply_text(
            f"✅ <b>{movie['name']}</b> muvaffaqiyatli o'chirildi!",
            parse_mode=ParseMode.HTML,
            reply_markup=keyboard
        )
    else:
        await update.message.reply_text("❌ O'chirishda xatolik yuz berdi.", reply_markup=keyboard)

    return ConversationHandler.END


# ─────────────────────────────────────────────
#  ADMIN: MAJBURIY KANALLAR
# ─────────────────────────────────────────────
async def channels_menu_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await db.is_admin(update.effective_user.id):
        await update.message.reply_text(config.MSG["not_admin"])
        return

    channels = await db.get_required_channels()
    if channels:
        text = config.MSG["channels_list"]
        markup = btn.channels_list_keyboard(channels)
    else:
        text = config.MSG["no_channels"]
        markup = btn.channels_list_keyboard([])

    await update.message.reply_text(
        text, parse_mode=ParseMode.HTML, reply_markup=markup
    )


async def add_channel_btn_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if not await db.is_admin(query.from_user.id):
        await query.answer(config.MSG["not_admin"], show_alert=True)
        return ConversationHandler.END

    await query.edit_message_text(
        config.MSG["enter_channel"],
        parse_mode=ParseMode.HTML,
    )
    return ADD_CHANNEL


async def add_channel_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ Bekor qilish":
        return await cancel_conv(update, context)

    username = update.message.text.strip()
    success = await db.add_required_channel(username)

    if not success:
        await update.message.reply_text(config.MSG["channel_exists"])
    else:
        uname = username if username.startswith("@") else "@" + username
        await update.message.reply_text(
            config.MSG["channel_added"].format(channel=uname),
            parse_mode=ParseMode.HTML,
            reply_markup=btn.admin_main_keyboard(),
        )
    return ConversationHandler.END


async def del_channel_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if not await db.is_admin(query.from_user.id):
        await query.answer(config.MSG["not_admin"], show_alert=True)
        return

    channel = query.data.replace("del_channel_", "")
    await db.remove_required_channel(channel)

    channels = await db.get_required_channels()
    text = config.MSG["channels_list"] if channels else config.MSG["no_channels"]
    await query.edit_message_text(
        text=text,
        parse_mode=ParseMode.HTML,
        reply_markup=btn.channels_list_keyboard(channels),
    )


# ─────────────────────────────────────────────
#  ADMIN: ASOSIY KANAL
# ─────────────────────────────────────────────
async def main_channel_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await db.is_admin(update.effective_user.id):
        await update.message.reply_text(config.MSG["not_admin"])
        return ConversationHandler.END

    await update.message.reply_text(
        config.MSG["enter_main_ch"],
        reply_markup=btn.cancel_keyboard(),
    )
    return SET_MAIN_CHANNEL


async def main_channel_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ Bekor qilish":
        return await cancel_conv(update, context)

    username = update.message.text.strip()
    await db.set_main_channel(username)
    uname = username if username.startswith("@") else "@" + username
    await update.message.reply_text(
        config.MSG["main_ch_set"].format(channel=uname),
        parse_mode=ParseMode.HTML,
        reply_markup=btn.admin_main_keyboard(),
    )
    return ConversationHandler.END


# ─────────────────────────────────────────────
#  ADMIN: ADMIN QO'SHISH
# ─────────────────────────────────────────────
async def add_admin_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await db.is_admin(update.effective_user.id):
        await update.message.reply_text(config.MSG["not_admin"])
        return ConversationHandler.END

    await update.message.reply_text(
        config.MSG["enter_admin_id"],
        reply_markup=btn.cancel_keyboard(),
    )
    return ADD_ADMIN_ID


async def add_admin_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ Bekor qilish":
        return await cancel_conv(update, context)

    text = update.message.text.strip()
    if not text.isdigit():
        await update.message.reply_text("❌ Faqat raqam kiriting (Telegram user ID)!")
        return ADD_ADMIN_ID

    admin_id = int(text)
    success = await db.add_admin(admin_id)

    if success:
        await update.message.reply_text(
            config.MSG["admin_added"].format(admin_id=admin_id),
            parse_mode=ParseMode.HTML,
            reply_markup=btn.admin_main_keyboard(),
        )
    else:
        await update.message.reply_text(
            config.MSG["admin_exists"],
            reply_markup=btn.admin_main_keyboard(),
        )
    return ConversationHandler.END


# ─────────────────────────────────────────────
#  ADMIN: XABAR YUBORISH (BROADCAST)
# ─────────────────────────────────────────────
async def broadcast_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await db.is_admin(update.effective_user.id):
        await update.message.reply_text(config.MSG["not_admin"])
        return ConversationHandler.END

    total = await db.get_total_users()
    await update.message.reply_text(
        f"{config.MSG['broadcast_enter']}\n\n👥 Jami foydalanuvchilar: <b>{total}</b>",
        parse_mode=ParseMode.HTML,
        reply_markup=btn.cancel_keyboard(),
    )
    return BROADCAST_MSG


async def broadcast_preview(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ Bekor qilish":
        return await cancel_conv(update, context)

    context.user_data["broadcast_message"] = update.message
    total = await db.get_total_users()

    await update.message.reply_text(
        config.MSG["broadcast_confirm"].format(count=total),
        parse_mode=ParseMode.HTML,
        reply_markup=btn.broadcast_confirm_keyboard(),
    )
    return ConversationHandler.END


async def broadcast_confirm_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if not await db.is_admin(query.from_user.id):
        return

    msg: Message = context.user_data.get("broadcast_message")
    if not msg:
        await query.edit_message_text(config.MSG["error"])
        return

    await query.edit_message_text("⏳ Xabarlar yuborilmoqda...")

    user_ids = await db.get_all_user_ids()
    sent = 0
    failed = 0

    for uid in user_ids:
        try:
            await msg.copy(chat_id=uid)
            sent += 1
        except TelegramError:
            failed += 1
        await asyncio.sleep(0.05)

    await db.save_broadcast(sent, failed)
    context.user_data.clear()

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    result_text = config.MSG["broadcast_done"].format(
        time=now,
        sent=sent,
        failed=failed,
        total=sent + failed,
    )
    await context.bot.send_message(
        chat_id=query.from_user.id,
        text=result_text,
        parse_mode=ParseMode.HTML,
        reply_markup=btn.admin_main_keyboard(),
    )


async def broadcast_cancel_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data.clear()
    await query.edit_message_text(config.MSG["cancel"])
    await context.bot.send_message(
        chat_id=query.from_user.id,
        text="Menyu:",
        reply_markup=btn.admin_main_keyboard(),
    )


# ─────────────────────────────────────────────
#  ADMIN: STATISTIKA
# ─────────────────────────────────────────────
async def stats_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await db.is_admin(update.effective_user.id):
        await update.message.reply_text(config.MSG["not_admin"])
        return

    stats = await db.get_full_stats()
    await update.message.reply_text(
        config.MSG["stats"].format(**stats),
        parse_mode=ParseMode.HTML,
        reply_markup=btn.admin_main_keyboard(),
    )


# ─────────────────────────────────────────────
#  BEKOR QILISH
# ─────────────────────────────────────────────
async def cancel_conv(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    is_user_admin = await db.is_admin(update.effective_user.id)
    keyboard = btn.admin_main_keyboard() if is_user_admin else btn.user_main_keyboard()
    await update.message.reply_text(
        config.MSG["cancel"],
        reply_markup=keyboard,
    )
    return ConversationHandler.END


# ─────────────────────────────────────────────
#  NOMA'LUM XABARLAR
# ─────────────────────────────────────────────
async def unknown_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    is_user_admin = await db.is_admin(update.effective_user.id)
    keyboard = btn.admin_main_keyboard() if is_user_admin else btn.user_main_keyboard()
    await update.message.reply_text(
        "❓ Quyidagi tugmalardan birini tanlang:",
        reply_markup=keyboard,
    )


# ─────────────────────────────────────────────
#  CONVERSATION HANDLER LARNI YARATISH
# ─────────────────────────────────────────────
def build_search_conv() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[
            CallbackQueryHandler(search_name_callback, pattern="^search_name$"),
            CallbackQueryHandler(search_code_callback, pattern="^search_code$"),
        ],
        states={
            SEARCH_BY_NAME: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, search_name_input)
            ],
            SEARCH_BY_CODE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, search_code_input)
            ],
        },
        fallbacks=[
            MessageHandler(filters.Regex("^❌ Bekor qilish$"), cancel_conv),
            CommandHandler("cancel", cancel_conv),
        ],
        per_message=False,
    )


def build_add_movie_conv() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[
            MessageHandler(filters.Regex("^➕ Kino qo'shish$"), add_movie_start)
        ],
        states={
            MOVIE_VIDEO: [
                MessageHandler(
                    (filters.VIDEO | filters.Document.VIDEO) & ~filters.COMMAND,
                    add_movie_video
                ),
                MessageHandler(filters.TEXT & ~filters.COMMAND, add_movie_video),
            ],
            MOVIE_CODE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, add_movie_code)
            ],
            MOVIE_NAME: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, add_movie_name)
            ],
            MOVIE_DESC: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, add_movie_desc),
                CommandHandler("skip", add_movie_desc),
            ],
        },
        fallbacks=[
            MessageHandler(filters.Regex("^❌ Bekor qilish$"), cancel_conv),
            CommandHandler("cancel", cancel_conv),
        ],
        per_message=False,
    )


def build_channel_conv() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[
            CallbackQueryHandler(add_channel_btn_callback, pattern="^add_channel_btn$")
        ],
        states={
            ADD_CHANNEL: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, add_channel_input)
            ],
        },
        fallbacks=[
            MessageHandler(filters.Regex("^❌ Bekor qilish$"), cancel_conv),
            CommandHandler("cancel", cancel_conv),
        ],
        per_message=False,
    )


def build_main_channel_conv() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[
            MessageHandler(filters.Regex("^🎯 Asosiy kanal$"), main_channel_start)
        ],
        states={
            SET_MAIN_CHANNEL: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, main_channel_input)
            ],
        },
        fallbacks=[
            MessageHandler(filters.Regex("^❌ Bekor qilish$"), cancel_conv),
            CommandHandler("cancel", cancel_conv),
        ],
        per_message=False,
    )


def build_add_admin_conv() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[
            MessageHandler(filters.Regex("^👥 Admin qo'shish$"), add_admin_start)
        ],
        states={
            ADD_ADMIN_ID: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, add_admin_input)
            ],
        },
        fallbacks=[
            MessageHandler(filters.Regex("^❌ Bekor qilish$"), cancel_conv),
            CommandHandler("cancel", cancel_conv),
        ],
        per_message=False,
    )


def build_broadcast_conv() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[
            MessageHandler(filters.Regex("^📨 Xabar yuborish$"), broadcast_start)
        ],
        states={
            BROADCAST_MSG: [
                MessageHandler(
                    (filters.TEXT | filters.PHOTO | filters.VIDEO | filters.AUDIO | filters.Document.ALL)
                    & ~filters.COMMAND,
                    broadcast_preview,
                )
            ],
        },
        fallbacks=[
            MessageHandler(filters.Regex("^❌ Bekor qilish$"), cancel_conv),
            CommandHandler("cancel", cancel_conv),
        ],
        per_message=False,
    )


def build_delete_movie_conv() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[
            MessageHandler(filters.Regex("^🗑️ Kino o'chirish$"), delete_movie_start)
        ],
        states={
            DELETE_MOVIE_CODE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, delete_movie_input)
            ],
        },
        fallbacks=[
            MessageHandler(filters.Regex("^❌ Bekor qilish$"), cancel_conv),
            CommandHandler("cancel", cancel_conv),
        ],
        per_message=False,
    )


# ─────────────────────────────────────────────
#  ASOSIY ISHGA TUSHIRISH
# ─────────────────────────────────────────────
async def on_startup(app: Application):
    await db.init_db()
    logger.info(f"🤖 {config.BOT_NAME} ishga tushdi!")


def main():
    app = (
        Application.builder()
        .token(config.BOT_TOKEN)
        .post_init(on_startup)
        .build()
    )

    # ConversationHandler lar
    app.add_handler(build_add_movie_conv())
    app.add_handler(build_delete_movie_conv())
    app.add_handler(build_channel_conv())
    app.add_handler(build_main_channel_conv())
    app.add_handler(build_add_admin_conv())
    app.add_handler(build_broadcast_conv())
    app.add_handler(build_search_conv())

    # Oddiy handlerlar
    app.add_handler(CommandHandler("start", start_handler))
    app.add_handler(CallbackQueryHandler(check_sub_callback,   pattern="^check_sub$"))
    app.add_handler(CallbackQueryHandler(search_all_callback,  pattern="^search_all$"))
    app.add_handler(CallbackQueryHandler(get_movie_callback,   pattern=r"^get_movie_"))
    app.add_handler(CallbackQueryHandler(del_channel_callback, pattern=r"^del_channel_"))
    app.add_handler(CallbackQueryHandler(broadcast_confirm_callback, pattern="^broadcast_confirm$"))
    app.add_handler(CallbackQueryHandler(broadcast_cancel_callback,  pattern="^broadcast_cancel$"))

    # ReplyKeyboard tugmalari
    app.add_handler(MessageHandler(filters.Regex("^🎬 Kino izlash$"),         search_menu_handler))
    app.add_handler(MessageHandler(filters.Regex("^👤 Admin$"),               admin_contact_handler))
    app.add_handler(MessageHandler(filters.Regex("^📡 Majburiy kanallar$"),    channels_menu_handler))
    app.add_handler(MessageHandler(filters.Regex("^📊 Kanal statistikasi$"),   stats_handler))

    # Noma'lum xabarlar
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, unknown_handler))

    logger.info("▶️ Bot polling boshlandi...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()