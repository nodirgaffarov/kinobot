# 🎬 KinoBot - Quick Reference Card

## ⚡ 5-Minute Quick Start

### Step 1: Get Token
Message @BotFather → `/newbot` → Copy token

### Step 2: Setup Supabase
- Go to supabase.com → Create project
- Copy URL and API key
- Run `schema.sql` in SQL Editor

### Step 3: Create `.env`
```
BOT_TOKEN=your_token_here
ADMIN_IDS=your_telegram_id
SUPABASE_URL=your_url
SUPABASE_KEY=your_key
```

### Step 4: Run
```bash
pip install -r requirements.txt
python main.py
```

### Step 5: Test
Send `/start` to your bot on Telegram

---

## 🎮 User Commands

```
/start          🎬 Welcome message
/help           📖 Help menu
/search TITLE   🔍 Search by name
/searchcode CODE📝 Search by code
/random         🎲 Random movie
```

---

## 👮 Admin Commands

```
/admin          💼 Open admin panel
/stats          📊 Show statistics

Admin Panel:
├── 📤 Upload (3 modes)
├── 📊 Statistics
├── 🗑️ Delete
├── 📢 Broadcast
└── ⚙️ Manage Channels
```

---

## 📂 Project Files

```
main.py               👈 START HERE (main bot)
config.py             ⚙️  Settings & emoji
database.py           💾 Supabase functions
admin.py              👮 Admin features
handlers_*.py         🔧 Command handlers
schema.sql            🗄️  Database tables
```

---

## 🗄️ Database Tables

### users
```
telegram_id  username  first_seen  last_seen
```

### movies
```
code  title  genre  year  rating  file_id  poster_url
```

### channels
```
channel_id  channel_name
```

---

## 📋 Setup Checklist

- [ ] Python 3.8+ installed
- [ ] Telegram bot created with @BotFather
- [ ] Supabase project created
- [ ] `.env` file created with all values
- [ ] `schema.sql` executed in Supabase
- [ ] Dependencies installed: `pip install -r requirements.txt`
- [ ] Bot running: `python main.py`
- [ ] Tested: `/start` works on Telegram

---

## 🔧 Common Edits

### Change Welcome Message
Edit in `main.py`:
```python
welcome_text = f"""
Your custom message here
"""
```

### Add Admin
In `.env`:
```
ADMIN_IDS=123,456,789  # Add your ID
```

### Change Bot Language
Replace Uzbek text in files with your language:
- `config.py` - Messages
- `handlers_*.py` - Responses

### Add Required Channels
In `.env`:
```
REQUIRED_CHANNELS=-1001234567890,-1009876543210
REQUIRED_CHANNELS_NAMES=Channel1,Channel2
```

---

## 🚨 Error Messages & Fixes

| Error | Fix |
|-------|-----|
| `ModuleNotFoundError: telebot` | `pip install -r requirements.txt` |
| `Invalid token` | Check BOT_TOKEN in .env |
| `Connection refused` | Check SUPABASE_URL, SUPABASE_KEY |
| `No admin rights` | Add your Telegram ID to ADMIN_IDS |
| `Module not found` | Install Python dependencies |

---

## 🚀 One-Click Deployment

### Railway.app
1. Push code to GitHub
2. Go to railway.app
3. Select repo
4. Add environment variables
5. Auto-deploys! ✅

### Replit
1. Create account at replit.com
2. Upload files
3. Create `.env` in Secrets
4. Click "Run"

### Your Computer (Simple)
```bash
# Keep running in terminal
python main.py
# Use Ctrl+C to stop
```

---

## 📊 Emoji Reference

```
🎬 movie        🎯 search      🔍 query
📝 code         📅 year        ⭐ rating
🎭 genre        📖 description  🔗 link
✅ check        ❌ error        ⚠️ warning
📊 stats        👥 users       🟢 green
🔵 blue         🌐 global      🎞 content
📁 folder       📤 upload      🎲 random
```

---

## 🎥 Upload Modes

### Extended (💎)
```
Step 1: Poster image
Step 2: Movie title
Step 3: Description
Step 4: Code + Year
Step 5: Genre + Rating
```

### Simple (📽)
```
Step 1: Movie code
Step 2: Video file
```

### Fast (⚡)
```
Format: CODE|TITLE|YEAR|DESC|GENRE|RATING
Then: Upload video
```

---

## 📊 Statistics Shown

```
Daily Active Users (DAU)
└─ Logged in today

Monthly Active Users (MAU)
└─ Logged in last 30 days

Total Users
└─ All registered users

Total Movies
└─ Number of content items
```

---

## 🔐 Security Tips

✅ Never share .env file  
✅ Keep admin IDs private  
✅ Use strong Supabase password  
✅ Add .env to .gitignore  
✅ Validate all inputs  
✅ Monitor logs regularly  

---

## 📱 User Flow

```
User starts bot
    ↓
Check subscription → No ↓
    ↓ Yes
Register in DB
    ↓
Show welcome menu
    ↓
User chooses command
    ↓
Get data from DB
    ↓
Send formatted response
```

---

## 💡 Pro Tips

1. **Fast Search**: Smaller movie titles return faster
2. **Movie Codes**: Use short, memorable codes (MOV001, MOV002)
3. **Admin Broadcasts**: Send at peak hours for max engagement
4. **Ratings**: Use 0-10 scale consistently
5. **Monitoring**: Check `/stats` daily in first week

---

## 🎯 Next Steps After Setup

1. **Add Movies**: Use admin panel to add 10+ movies
2. **Test Search**: Try all search types
3. **Add Channels**: Configure required channels if needed
4. **Deploy**: Move to production server
5. **Monitor**: Check stats and logs
6. **Optimize**: Add more movies based on user searches
7. **Expand**: Add more features or users

---

## 🌐 Useful Links

- **Telegram Bot API**: https://core.telegram.org/bots/api
- **Supabase Docs**: https://supabase.com/docs
- **Python Docs**: https://docs.python.org/3/
- **pyTelegramBotAPI**: https://github.com/eternnoir/pyTelegramBotAPI
- **Get Your Telegram ID**: @userinfobot

---

## 📞 Debug Mode

To see detailed logs:
```python
# In config.py, change:
logging.basicConfig(level=logging.DEBUG)
```

This shows:
- All database queries
- All API calls
- Error stack traces
- User activity

---

## 🎓 Code Structure

```
main.py
├── Config validation
├── Bot initialization
├── Command handlers (/start, /search, etc.)
├── Callback handlers (buttons)
├── Message handlers (file uploads)
└── Error handlers

handlers_*.py
├── handlers_search.py → Movie search logic
├── handlers_subscription.py → Channel verification
└── handlers_admin.py → Upload & admin features

database.py
├── User management
├── Movie operations
├── Channel management
└── Statistics queries
```

---

## ✨ Features Summary

| Feature | Command | Who |
|---------|---------|-----|
| Search by name | `/search` | All users |
| Search by code | `/searchcode` | All users |
| Random movie | `/random` | All users |
| View stats | `/stats` | Admin only |
| Upload movies | `/admin` | Admin only |
| Delete movies | `/admin` | Admin only |
| Broadcast | `/admin` | Admin only |

---

## 🎉 Ready?

1. ✅ Setup complete?
2. ✅ .env configured?
3. ✅ Database created?
4. ✅ Dependencies installed?

**Then run:** `python main.py` 🚀

---

**Last Updated**: 2024  
**Version**: 1.0.0

Happy coding! 🎬💻
