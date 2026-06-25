"""
KinoBot Subscription Handlers
Handles channel subscription verification
"""

import telebot
from config import EMOJI, REQUIRED_CHANNELS, REQUIRED_CHANNELS_NAMES
from database import db
import logging

logger = logging.getLogger(__name__)

def check_subscription(bot: telebot.TeleBot, user_id: int) -> bool:
    """Check if user is subscribed to all required channels"""
    if not REQUIRED_CHANNELS:
        return True  # No channels required
    
    for channel_id in REQUIRED_CHANNELS:
        try:
            member = bot.get_chat_member(channel_id, user_id)
            if member.status == 'left' or member.status == 'kicked':
                return False
        except Exception as e:
            logger.error(f"Error checking subscription for user {user_id} in {channel_id}: {e}")
            return False
    
    return True

def show_subscription_prompt(bot: telebot.TeleBot, message: telebot.types.Message):
    """Show subscription requirement prompt"""
    if not REQUIRED_CHANNELS:
        return False  # No channels required
    
    channels_list = "\n".join([f"• {name}" for name in REQUIRED_CHANNELS_NAMES])
    
    message_text = f"""{EMOJI['warning']} Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling:

{channels_list}
"""
    
    markup = telebot.types.InlineKeyboardMarkup()
    
    for channel_id, channel_name in zip(REQUIRED_CHANNELS, REQUIRED_CHANNELS_NAMES):
        # Convert negative channel ID to username format if needed
        channel_link = f"https://t.me/{abs(channel_id)}" if channel_id < 0 else f"https://t.me/{channel_id}"
        
        markup.add(telebot.types.InlineKeyboardButton(
            f"{EMOJI['link']} {channel_name}",
            url=channel_link
        ))
    
    markup.add(telebot.types.InlineKeyboardButton(
        f"{EMOJI['check']} Tekshirish",
        callback_data="verify_subscription"
    ))
    
    bot.send_message(message.chat.id, message_text, reply_markup=markup)
    return True

def verify_subscription(bot: telebot.TeleBot, callback_query: telebot.types.CallbackQuery):
    """Verify subscription and give access"""
    user_id = callback_query.from_user.id
    
    if check_subscription(bot, user_id):
        bot.answer_callback_query(callback_query.id,
            f"{EMOJI['check']} Obunalar tasdiqlandi!",
            show_alert=False)
        
        # Update user in database
        db.add_user(user_id, callback_query.from_user.username)
        
        # Show welcome message
        welcome_text = f"""
{EMOJI['movie']} Xush kelibsiz! KinoBotga kirish ruxsati berildi.

{EMOJI['search']} Filmni qidiring: /search <filmning nomi>
{EMOJI['code']} Kod orqali qidirish: /searchcode <kod>
{EMOJI['random']} Tasodifiy film: /random
"""
        bot.send_message(user_id, welcome_text)
    else:
        bot.answer_callback_query(callback_query.id,
            f"{EMOJI['error']} Barcha kanallarga obuna bo'lmagansiz!",
            show_alert=True)

def verify_user_access(bot: telebot.TeleBot, user_id: int) -> bool:
    """Verify user has access (subscription + database check)"""
    # Check subscription
    if not check_subscription(bot, user_id):
        return False
    
    # Check/add user to database
    user = db.get_user(user_id)
    if not user:
        db.add_user(user_id)
    else:
        db.update_last_seen(user_id)
    
    return True
