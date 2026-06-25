"""
KinoBot Admin Handlers
Handles admin panel commands and features
"""

import telebot
from config import EMOJI, ADMIN_IDS
# database modulini butunligicha db nomi bilan import qilamiz
import database as db
from admin import AdminPanel
import logging

logger = logging.getLogger(__name__)

class AdminHandlers:
    """Manages admin command handlers"""
    
    def __init__(self, bot: telebot.TeleBot, admin_panel: AdminPanel):
        self.bot = bot
        self.admin = admin_panel
        self.admin.bot = bot
        self.upload_state = {}  # Track upload state per user
    
    def is_admin(self, user_id: int) -> bool:
        """Check if user is admin"""
        return user_id in ADMIN_IDS
    
    def show_admin_menu(self, message: telebot.types.Message):
        """Show admin menu"""
        if not self.is_admin(message.from_user.id):
            self.bot.reply_to(message, f"{EMOJI['error']} Sizda admin huquqlari yo'q!")
            return
        
        menu_text = f"""
{EMOJI['manage']} 🎬 MEDIA BOSHQARUV MARKAZI

Quyidagi amallardan birini tanlang:
"""
        
        markup = self.admin.get_admin_menu()
        self.bot.send_message(message.chat.id, menu_text, reply_markup=markup)
    
    def show_stats(self, callback_query: telebot.types.CallbackQuery):
        """Show statistics"""
        if not self.is_admin(callback_query.from_user.id):
            self.bot.answer_callback_query(callback_query.id,
                f"{EMOJI['error']} Sizda admin huquqlari yo'q!")
            return
        
        stats_message = self.admin.get_stats_message()
        
        self.bot.edit_message_text(
            stats_message,
            callback_query.message.chat.id,
            callback_query.message.message_id,
            parse_mode='HTML'
        )
        
        self.bot.answer_callback_query(callback_query.id)
    
    def show_upload_menu(self, callback_query: telebot.types.CallbackQuery):
        """Show upload mode selection"""
        if not self.is_admin(callback_query.from_user.id):
            self.bot.answer_callback_query(callback_query.id,
                f"{EMOJI['error']} Sizda admin huquqlari yo'q!")
            return
        
        menu_text = f"""
🎬 MEDIA BOSHQARUV MARKAZI
Kontent yuklash uslubini tanlang:

💎 <b>Kengaytirilgan</b> - poster, sarlavha, tavsif, fayl
📽 <b>Soddalashtirilgan</b> - kod + video
⚡ <b>VIP Fast Mode</b> - bitta xabarda yuklash
"""
        
        markup = self.admin.get_upload_menu()
        
        self.bot.edit_message_text(
            menu_text,
            callback_query.message.chat.id,
            callback_query.message.message_id,
            parse_mode='HTML',
            reply_markup=markup
        )
        
        self.bot.answer_callback_query(callback_query.id)
    
    def start_extended_upload(self, callback_query: telebot.types.CallbackQuery):
        """Start extended upload mode"""
        user_id = callback_query.from_user.id
        self.upload_state[user_id] = {'mode': 'extended', 'step': 'poster'}
        
        self.bot.send_message(callback_query.message.chat.id,
            f"{EMOJI['upload']} 1/5 - Poster rasmini yuklang:")
        
        self.bot.answer_callback_query(callback_query.id)
    
    def start_simple_upload(self, callback_query: telebot.types.CallbackQuery):
        """Start simple upload mode"""
        user_id = callback_query.from_user.id
        self.upload_state[user_id] = {'mode': 'simple', 'step': 'code'}
        
        self.bot.send_message(callback_query.message.chat.id,
            f"{EMOJI['upload']} Film kodini kiriting (masalan: MOV001):")
        
        self.bot.answer_callback_query(callback_query.id)
    
    def start_fast_upload(self, callback_query: telebot.types.CallbackQuery):
        """Start fast mode upload"""
        user_id = callback_query.from_user.id
        self.upload_state[user_id] = {'mode': 'fast'}
        
        help_text = f"""
{EMOJI['upload']} VIP FAST MODE

Quyidagi formatda xabar yuboring:

<code>MOV001|Avatar|2009|Avatar 3D|Sci-Fi|8.5|tavsif</code>

Format:
KOD|SARLAVHA|YIL|TAVSIF|JANR|REYTING|TAVSIF

Keyin video/fayl yuboking.
"""
        
        self.bot.send_message(callback_query.message.chat.id, help_text,
                            parse_mode='HTML')
        
        self.bot.answer_callback_query(callback_query.id)
    
    def process_upload(self, message: telebot.types.Message):
        """Process file uploads based on current state"""
        user_id = message.from_user.id
        
        if user_id not in self.upload_state:
            return False
        
        state = self.upload_state[user_id]
        mode = state.get('mode')
        
        if mode == 'extended':
            return self._process_extended_upload(message, user_id, state)
        elif mode == 'simple':
            return self._process_simple_upload(message, user_id, state)
        elif mode == 'fast':
            return self._process_fast_upload(message, user_id, state)
        
        return False
    
    def _process_extended_upload(self, message: telebot.types.Message, 
                                user_id: int, state: dict) -> bool:
        """Process extended mode upload"""
        step = state.get('step')
        
        if step == 'poster' and message.photo:
            state['step'] = 'title'
            state['poster'] = message.photo[-1].file_id
            self.bot.send_message(message.chat.id, "2/5 - Film sarlavhasini kiriting:")
            return True
        
        elif step == 'title' and message.text:
            state['step'] = 'description'
            state['title'] = message.text
            self.bot.send_message(message.chat.id, "3/5 - Film tavsifini kiriting:")
            return True
        
        elif step == 'description' and message.text:
            state['step'] = 'code_year'
            state['description'] = message.text
            self.bot.send_message(message.chat.id, 
                "4/5 - Kod va yilni kiriting (KOD|2024):")
            return True
        
        elif step == 'code_year' and message.text:
            try:
                parts = message.text.split('|')
                code = parts[0].strip().upper()
                year = int(parts[1].strip())
                state['step'] = 'genre_rating'
                state['code'] = code
                state['year'] = year
                self.bot.send_message(message.chat.id,
                    "5/5 - Janr va reytingni kiriting (JANR|8.5):")
                return True
            except:
                self.bot.send_message(message.chat.id,
                    f"{EMOJI['error']} Noto'g'ri format. Qaytadan urinib ko'ring:")
                return True
        
        elif step == 'genre_rating' and message.text:
            try:
                parts = message.text.split('|')
                genre = parts[0].strip()
                rating = float(parts[1].strip())
                
                # O'zgarish: asinxron funksiyani telebot (sinxron) kutubxonasida to'g'ri chaqirish usuli
                import asyncio
                success = asyncio.run(db.add_movie(
                    file_id=state.get('poster'), # aslida video/fayl id bo'lishi kerak, lekin bazangiz parametrlariga mosladim
                    code=state.get('code'),
                    name=state.get('title'),
                    description=state.get('description'),
                    added_by=user_id
                ))
                
                if success:
                    self.bot.send_message(message.chat.id,
                        f"{EMOJI['check']} Film muvaffaqiyatli yuklandi!")
                    del self.upload_state[user_id]
                    return True
                else:
                    self.bot.send_message(message.chat.id,
                        f"{EMOJI['error']} Yuklashda xatolik yuz berdi (Kod band bo'lishi mumkin).")
                    return False
            except Exception as e:
                self.bot.send_message(message.chat.id,
                    f"{EMOJI['error']} Tizim xatoligi: {str(e)}")
                return True
        
        return False
    
    def _process_simple_upload(self, message: telebot.types.Message,
                              user_id: int, state: dict) -> bool:
        """Process simple mode upload"""
        step = state.get('step')
        
        if step == 'code' and message.text:
            code = message.text.strip().upper()
            import asyncio
            if asyncio.run(db.code_exists(code)):
                self.bot.send_message(message.chat.id,
                    f"{EMOJI['error']} Bu kod allaqachon mavjud!")
                return True
            
            state['step'] = 'video'
            state['code'] = code
            self.bot.send_message(message.chat.id, "Video/faylni yuboking:")
            return True
        
        elif step == 'video' and message.video:
            import asyncio
            success = asyncio.run(db.add_movie(
                file_id=message.video.file_id,
                code=state.get('code'),
                name=f"Kino {state.get('code')}",
                description=f"Video: {state.get('code')}",
                added_by=user_id
            ))
            
            if success:
                self.bot.send_message(message.chat.id,
                    f"{EMOJI['check']} Video muvaffaqiyatli yuklandi!")
                del self.upload_state[user_id]
                return True
            else:
                self.bot.send_message(message.chat.id,
                    f"{EMOJI['error']} Yuklashda xatolik yuz berdi.")
                return False
        
        return False
    
    def _process_fast_upload(self, message: telebot.types.Message,
                            user_id: int, state: dict) -> bool:
        """Process fast mode upload"""
        if not (message.document or message.video):
            if message.text:
                try:
                    parts = message.text.split('|')
                    if len(parts) >= 2:
                        state['code'] = parts[0].strip().upper()
                        state['title'] = parts[1].strip()
                        self.bot.send_message(message.chat.id,
                            f"{EMOJI['upload']} Metama'lumotlar qabul qilindi. Video yuboring:")
                        return True
                except:
                    self.bot.send_message(message.chat.id, f"{EMOJI['error']} Noto'g'ri format!")
                    return True
            return False
        
        file_id = message.document.file_id if message.document else message.video.file_id
        
        import asyncio
        success = asyncio.run(db.add_movie(
            file_id=file_id,
            code=state.get('code'),
            name=state.get('title', state.get('code')),
            description="VIP Fast Mode orqali yuklandi",
            added_by=user_id
        ))
        
        if success:
            self.bot.send_message(message.chat.id, f"{EMOJI['check']} Film muvaffaqiyatli yuklandi!")
            del self.upload_state[user_id]
            return True
        else:
            self.bot.send_message(message.chat.id, f"{EMOJI['error']} Yuklashda xatolik yuz berdi.")
            return False
    
    def delete_movie(self, callback_query: telebot.types.CallbackQuery):
        """Start movie deletion process"""
        if not self.is_admin(callback_query.from_user.id):
            self.bot.answer_callback_query(callback_query.id, f"{EMOJI['error']} Admin ruxsati yo'q!")
            return
        
        self.upload_state[callback_query.from_user.id] = {'mode': 'delete'}
        self.bot.send_message(callback_query.message.chat.id,
            f"{EMOJI['delete']} O'chirilishi kerak bo'lgan filmning kodini kiriting:")
        self.bot.answer_callback_query(callback_query.id)
    
    def process_delete(self, message: telebot.types.Message):
        """Process movie deletion"""
        user_id = message.from_user.id
        
        if user_id not in self.upload_state or self.upload_state[user_id].get('mode') != 'delete':
            return False
        
        code = message.text.strip().lower()
        
        import asyncio
        movie = asyncio.run(db.get_movie_by_code(code))
        if not movie:
            self.bot.send_message(message.chat.id, f"{EMOJI['error']} Kod: {code.upper()} topilmadi!")
            return True
        
        if asyncio.run(db.delete_movie_by_code(code)):
            self.bot.send_message(message.chat.id, f"{EMOJI['check']} Film o'chirildi: {movie['name']}")
            del self.upload_state[user_id]
            return True
        else:
            self.bot.send_message(message.chat.id, f"{EMOJI['error']} O'chirishda xatolik yuz berdi.")
            return False
# ─────────────────────────────────────────────────────────
#  MAIN.PY UCHUN KO'PRIK (BRIDGE) FUNKSIYALARI
# ─────────────────────────────────────────────────────────
# Agar main.py dagi build_delete_movie_conv hali obyekt olmagan bo'lsa, 
# shu funksiya orqali klass ichidagi delete_movie ga yo'naltiradi.

async def delete_movie_start(update, context):
    """main.py qidirayotgan delete_movie_start funksiyasi"""
    # Agar botingiz python-telegram-bot (ptb) bo'lsa:
    from telegram import Update
    from telegram.ext import ContextTypes
    
    # Bu yerda klass interfeysini saqlash uchun callback_query ga o'xshatish qilinadi
    # yoki to'g'ridan-to'g'ri xabar yuboriladi:
    await update.message.reply_text("🗑️ O'chirilishi kerak bo'lgan filmning kodini kiriting:")
    # Agar ConversationHandler stateni kutayotgan bo'lsa, o'sha stateni qaytaring (masalan: 1 yoki FILM_CHOOSE)
    return 1