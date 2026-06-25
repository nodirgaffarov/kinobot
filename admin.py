"""
KinoBot Admin Module
Handles admin panel features
"""

import telebot
from config import EMOJI, ADMIN_IDS
from database import get_full_stats, get_admin_ids, is_admin
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class AdminPanel:
    """Manages admin panel features"""
    
    def __init__(self, bot: telebot.TeleBot):
        self.bot = bot
    
    def is_admin(self, user_id: int) -> bool:
        """Check if user is admin"""
        return user_id in ADMIN_IDS
    
    def get_stats_message(self) -> str:
        """Generate formatted statistics message"""
        stats = db.get_stats()
        
        message = f"""
{EMOJI['stats']} BOT STATISTIKASI:
{'—' * 30}
{EMOJI['users']} Foydalanuvchilar (Unikal):
{EMOJI['arrow']} {EMOJI['green']} Bugun kirganlar (DAU): {stats['dau']} ta
{EMOJI['arrow']} {EMOJI['blue']} Shu oy kirganlar (MAU): {stats['mau']} ta
{EMOJI['end_arrow']} {EMOJI['total']} Jami obunachilar: {stats['total_users']} ta
{'—' * 30}
{EMOJI['content']} Kontent (Filmlar/Medialar):
{EMOJI['end_arrow']} {EMOJI['folder']} Yuklangan: {stats['total_movies']} ta
{'—' * 30}
💡 Tavsiya: Botingiz holati a'lo darajada! Hech qanday muammo yo'q. ✅

⏳ Yangilangan vaqt: {datetime.fromisoformat(stats['timestamp']).strftime('%Y-%m-%d %H:%M:%S')}
"""
        return message
    
    def get_admin_menu(self) -> telebot.types.InlineKeyboardMarkup:
        """Generate admin menu with buttons"""
        markup = telebot.types.InlineKeyboardMarkup()
        
        markup.add(telebot.types.InlineKeyboardButton(
            f"{EMOJI['upload']} Media Yuklash", callback_data="admin_upload"
        ))
        markup.add(telebot.types.InlineKeyboardButton(
            f"{EMOJI['stats']} Statistika", callback_data="admin_stats"
        ))
        markup.add(telebot.types.InlineKeyboardButton(
            f"{EMOJI['delete']} Filmni O'chirish", callback_data="admin_delete"
        ))
        markup.add(telebot.types.InlineKeyboardButton(
            f"{EMOJI['broadcast']} Xabar Yuborish", callback_data="admin_broadcast"
        ))
        markup.add(telebot.types.InlineKeyboardButton(
            f"{EMOJI['manage']} Kanallarni Boshqarish", callback_data="admin_channels"
        ))
        
        return markup
    
    def get_upload_menu(self) -> telebot.types.InlineKeyboardMarkup:
        """Generate upload mode selection menu"""
        markup = telebot.types.InlineKeyboardMarkup()
        
        markup.add(telebot.types.InlineKeyboardButton(
            "💎 Kengaytirilgan", callback_data="upload_extended"
        ))
        markup.add(telebot.types.InlineKeyboardButton(
            "📽 Soddalashtirilgan", callback_data="upload_simple"
        ))
        markup.add(telebot.types.InlineKeyboardButton(
            "⚡ VIP Fast Mode", callback_data="upload_fast"
        ))
        
        return markup
    
    def format_movie_info(self, movie: dict) -> str:
        """Format movie information for display"""
        return f"""
{EMOJI['movie']} <b>{movie['title']}</b>

{EMOJI['code']} Kod: <code>{movie['code']}</code>
{EMOJI['year']} Yil: {movie['year']}
{EMOJI['rating']} Reyting: {movie['rating']}/10
{EMOJI['genre']} Janr: {movie['genre']}

{EMOJI['description']} Tavsif:
{movie['description']}

{EMOJI['uploaded']} Yuklangan: {datetime.fromisoformat(movie['created_at']).strftime('%Y-%m-%d %H:%M')}
"""
        return message
    
    def get_channels_menu(self) -> telebot.types.InlineKeyboardMarkup:
        """Generate channels management menu"""
        markup = telebot.types.InlineKeyboardMarkup()
        
        channels = db.get_all_channels()
        
        if channels:
            for channel in channels:
                markup.add(telebot.types.InlineKeyboardButton(
                    f"🗑️ {channel['channel_name']}", 
                    callback_data=f"delete_channel_{channel['id']}"
                ))
        
        markup.add(telebot.types.InlineKeyboardButton(
            f"{EMOJI['add']} Kanal Qo'shish", callback_data="add_channel"
        ))
        
        return markup
    
    def broadcast_to_users(self, message_text: str, photo: str = None) -> dict:
        """Broadcast message to all users"""
        users = db.get_all_users()
        results = {
            "success": 0,
            "failed": 0,
            "total": len(users)
        }
        
        for user in users:
            try:
                if photo:
                    self.bot.send_photo(
                        user['telegram_id'],
                        photo,
                        caption=message_text,
                        parse_mode='HTML'
                    )
                else:
                    self.bot.send_message(
                        user['telegram_id'],
                        message_text,
                        parse_mode='HTML'
                    )
                results["success"] += 1
            except Exception as e:
                logger.error(f"Failed to send message to {user['telegram_id']}: {e}")
                results["failed"] += 1
        
        return results

admin_panel = AdminPanel(None)  # Will be initialized with bot instance in main.py
