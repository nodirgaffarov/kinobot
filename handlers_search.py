"""
KinoBot Search Handlers
Handles movie search and display functionality
"""

import telebot
from config import EMOJI, MESSAGES
from database import db
import logging

logger = logging.getLogger(__name__)

def search_by_name(bot: telebot.TeleBot, message: telebot.types.Message):
    """Search movies by name"""
    query = message.text.replace("/search", "").strip()
    
    if not query:
        bot.reply_to(message, 
            f"{EMOJI['error']} Iltimos, film nomini kiriting.\n"
            f"Misol: /search Avatar")
        return
    
    bot.send_chat_action(message.chat.id, 'typing')
    
    movies = db.search_movie_by_name(query)
    
    if not movies:
        bot.reply_to(message,
            f"{EMOJI['error']} \"{query}\" bo'yicha filmlar topilmadi.")
        return
    
    # Send first 5 results
    for movie in movies[:5]:
        send_movie_card(bot, message.chat.id, movie)
    
    if len(movies) > 5:
        bot.send_message(message.chat.id,
            f"{EMOJI['info']} Yana {len(movies) - 5} ta natija topildi. "
            f"Qidiruvni tozalashtiring.")

def search_by_code(bot: telebot.TeleBot, message: telebot.types.Message):
    """Search movie by code"""
    code = message.text.replace("/searchcode", "").strip().upper()
    
    if not code:
        bot.reply_to(message,
            f"{EMOJI['error']} Iltimos, film kodini kiriting.\n"
            f"Misol: /searchcode MOV123")
        return
    
    bot.send_chat_action(message.chat.id, 'typing')
    
    movie = db.search_movie_by_code(code)
    
    if not movie:
        bot.reply_to(message,
            f"{EMOJI['error']} Kod: <code>{code}</code> topilmadi.")
        return
    
    send_movie_card(bot, message.chat.id, movie)

def send_movie_card(bot: telebot.TeleBot, chat_id: int, movie: dict):
    """Send formatted movie card"""
    message_text = f"""
{EMOJI['movie']} <b>{movie['title']}</b>

{EMOJI['code']} Kod: <code>{movie['code']}</code>
{EMOJI['year']} Yil: {movie['year']}
{EMOJI['rating']} Reyting: ⭐ {movie['rating']}/10
{EMOJI['genre']} Janr: {movie['genre']}

{EMOJI['description']} Tavsif:
{movie['description']}
"""
    
    markup = telebot.types.InlineKeyboardMarkup()
    
    # Add download/play button
    if movie['file_id']:
        markup.add(telebot.types.InlineKeyboardButton(
            f"{EMOJI['media']} Tomosha qilish",
            callback_data=f"play_{movie['code']}"
        ))
    
    # Add similar movies button
    markup.add(telebot.types.InlineKeyboardButton(
        f"{EMOJI['similar']} O'xshash filmlar",
        callback_data=f"similar_{movie['code']}"
    ))
    
    if movie['poster_url']:
        bot.send_photo(chat_id, movie['poster_url'],
                       caption=message_text,
                       reply_markup=markup,
                       parse_mode='HTML')
    else:
        bot.send_message(chat_id, message_text,
                        reply_markup=markup,
                        parse_mode='HTML')

def get_similar_movies(bot: telebot.TeleBot, message: telebot.types.Message, 
                       callback_query: telebot.types.CallbackQuery, movie_code: str):
    """Get similar movies by genre"""
    movie = db.search_movie_by_code(movie_code)
    
    if not movie:
        bot.answer_callback_query(callback_query.id,
            f"{EMOJI['error']} Film topilmadi")
        return
    
    similar = db.search_movies_by_genre(movie['genre'], limit=3)
    # Remove the original movie from results
    similar = [m for m in similar if m['code'] != movie_code]
    
    if not similar:
        bot.answer_callback_query(callback_query.id,
            f"{EMOJI['info']} O'xshash filmlar topilmadi",
            show_alert=False)
        return
    
    bot.answer_callback_query(callback_query.id)
    
    bot.send_message(callback_query.message.chat.id,
        f"{EMOJI['similar']} <b>{movie['title']}</b> kabi filmlar:\n",
        parse_mode='HTML')
    
    for similar_movie in similar:
        send_movie_card(bot, callback_query.message.chat.id, similar_movie)

def random_movie(bot: telebot.TeleBot, message: telebot.types.Message):
    """Get random movie"""
    bot.send_chat_action(message.chat.id, 'typing')
    
    movie = db.get_random_movie()
    
    if not movie:
        bot.reply_to(message,
            f"{EMOJI['error']} Hech qanday film topilmadi.")
        return
    
    bot.send_message(message.chat.id,
        f"{EMOJI['movie']} Tasodifiy film:\n")
    
    send_movie_card(bot, message.chat.id, movie)
