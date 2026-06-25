# 🎬 KinoBot - Setup & Deployment Guide

Complete guide to set up and deploy the KinoBot Telegram bot.

---

## 📋 Table of Contents
1. [Prerequisites](#prerequisites)
2. [Step 1: Create Telegram Bot](#step-1-create-telegram-bot)
3. [Step 2: Setup Supabase](#step-2-setup-supabase)
4. [Step 3: Environment Configuration](#step-3-environment-configuration)
5. [Step 4: Installation & Setup](#step-4-installation--setup)
6. [Step 5: Running the Bot](#step-5-running-the-bot)
7. [Step 6: Deploy to Production](#step-6-deploy-to-production)
8. [Troubleshooting](#troubleshooting)
9. [Commands Reference](#commands-reference)

---

## Prerequisites

- Python 3.8 or higher
- A Telegram account
- Supabase account (free tier works)
- Terminal/Command line access
- pip (Python package manager)

---

## Step 1: Create Telegram Bot

### 1.1 Create Bot with BotFather

1. Open Telegram and search for **@BotFather**
2. Send `/start` command
3. Send `/newbot`
4. Follow the prompts:
   - Choose a name: `KinoBot` (can be anything)
   - Choose a username: `kinobot_xyz` (must be unique, ends with `_bot`)
5. **Copy the Token** - you'll need it!

Example token: `123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11`

### 1.2 Configure Bot Settings

1. Send `/setcommands` to BotFather
2. Paste this:
```
search - Filmni nomlar orqali qidirish
searchcode - Filmni kod orqali qidirish
random - Tasodifiy filmni ko'rsatish
admin - Admin panelni ochish
stats - Statistikani ko'rish
help - Yordam olish
```

---

## Step 2: Setup Supabase

### 2.1 Create Supabase Project

1. Go to https://supabase.com
2. Sign up or log in
3. Click **"New Project"**
4. Fill in details:
   - **Name**: KinoBot
   - **Database Password**: Create a strong password (save it!)
   - **Region**: Choose closest to you
5. Wait for project to be created (5-10 minutes)

### 2.2 Get Connection Details

1. Go to **Settings** → **API** (left sidebar)
2. Copy these values:
   - **Project URL**: Save as `SUPABASE_URL`
   - **Anon Public Key**: Save as `SUPABASE_KEY`

### 2.3 Create Database Tables

1. Go to **SQL Editor** (left sidebar)
2. Click **"New Query"**
3. Copy the entire content from `schema.sql`
4. Paste into SQL editor
5. Click **"Run"** (or Ctrl+Enter)
6. Tables will be created automatically

### 2.4 Verify Tables

Go to **Table Editor** (left sidebar) - you should see:
- ✅ `users`
- ✅ `movies`
- ✅ `channels`

---

## Step 3: Environment Configuration

### 3.1 Create `.env` File

1. In your project root folder, create a file named `.env`
2. Copy content from `.env.example`:

```
BOT_TOKEN=YOUR_TELEGRAM_BOT_TOKEN_HERE
ADMIN_IDS=123456789,987654321

SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key-here

REQUIRED_CHANNELS=-1001234567890,-1009876543210
REQUIRED_CHANNELS_NAMES=Channel1,Channel2
BOT_NAME=KinoBot
```

### 3.2 Fill in Your Values

**BOT_TOKEN**: Your token from BotFather (e.g., `123456:ABC-DEF1234...`)

**ADMIN_IDS**: Your Telegram ID(s)
- How to get your ID? Send `/start` to @userinfobot
- Multiple IDs: separate with commas (e.g., `123456789,987654321`)

**SUPABASE_URL**: From Supabase API settings (e.g., `https://abcdefg.supabase.co`)

**SUPABASE_KEY**: From Supabase API settings (anon key)

**REQUIRED_CHANNELS**: (Optional) Telegram channel IDs
- Format: Negative number for channels (e.g., `-1001234567890`)
- Leave empty if no channels required: `REQUIRED_CHANNELS=`

**REQUIRED_CHANNELS_NAMES**: Display names for channels (comma-separated)

---

## Step 4: Installation & Setup

### 4.1 Clone/Download Project

```bash
# Navigate to your project folder
cd path/to/kinobot

# Or if using git:
# git clone <your-repo-url>
# cd kinobot
```

### 4.2 Create Virtual Environment (Recommended)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 4.3 Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `pyTelegramBotAPI` - Telegram bot library
- `supabase` - Supabase Python client
- `python-dotenv` - Environment variables
- `requests` - HTTP library

---

## Step 5: Running the Bot

### 5.1 Start the Bot

```bash
python main.py
```

You should see:
```
✅ Bot initialized successfully: @kinobot_xyz
🤖 KinoBot ishga tushdi...
👮 Admin ID'lar: [123456789]
Polling boshlandi...
```

### 5.2 Test the Bot

1. Search for your bot on Telegram: `@kinobot_xyz`
2. Send `/start`
3. You should get a welcome message
4. Try `/help` to see all commands

### 5.3 Stop the Bot

Press `Ctrl+C` in terminal to stop

---

## Step 6: Deploy to Production

### Option A: Cloud Server (Recommended - always running)

#### Using Heroku (Free tier deprecated, use alternatives):

**Alternatives:**
- **Railway.app** (Easy, $5/month)
- **Replit** (Free with limits)
- **PythonAnywhere** (Free tier available)
- **AWS EC2** (Free tier for 1 year)

#### Deploy to Railway.app:

1. Create account at https://railway.app
2. Connect your GitHub repo (or upload files)
3. Add environment variables in Railway dashboard
4. Railway auto-deploys and keeps running

#### Deploy to Replit:

1. Create account at https://replit.com
2. Import from GitHub or upload files
3. Select Python as language
4. Configure `.env` in Secrets
5. Click "Run" to start

### Option B: Local Computer (24/7 Running)

Keep your computer running with:

```bash
# Terminal 1: Keep bot running
python main.py

# If connection drops, bot restarts automatically
```

### Option C: Docker (Advanced)

Create `Dockerfile`:
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "main.py"]
```

Build and run:
```bash
docker build -t kinobot .
docker run -d --name kinobot --env-file .env kinobot
```

---

## Troubleshooting

### Bot doesn't respond

**Problem**: /start command not working
**Solution**:
1. Check BOT_TOKEN in `.env` is correct
2. Restart bot: `Ctrl+C` then `python main.py`
3. Make sure bot is added to your Telegram

### "Missing required environment variables"

**Solution**:
1. Verify `.env` file exists in root folder
2. Check all required variables are set
3. Don't use quotes in `.env` values

### Supabase connection error

**Problem**: "Failed to initialize Supabase"
**Solution**:
1. Verify SUPABASE_URL and SUPABASE_KEY
2. Check internet connection
3. Ensure Supabase project is active

### "Sizda admin huquqlari yo'q" (No admin rights)

**Solution**:
1. Verify your Telegram ID in ADMIN_IDS
2. Get correct ID: send `/start` to @userinfobot
3. Restart bot after changing ADMIN_IDS

### Database tables not created

**Solution**:
1. Go to Supabase SQL Editor
2. Run the entire `schema.sql` file again
3. Check SQL Editor output for errors

---

## Commands Reference

### User Commands

```
/start          - Start bot, register user
/help           - Show help message
/search TITLE   - Search movies by title
/searchcode CODE - Search movie by code
/random         - Get random movie
```

### Admin Commands

```
/admin          - Open admin panel
/stats          - Show bot statistics

Admin Panel Options:
- 📤 Media Upload (3 modes)
- 📊 Statistics
- 🗑️ Delete Movie
- 📢 Broadcast Message
- ⚙️ Manage Channels
```

### Button Responses

- "✅ Tekshirish" - Verify subscription
- "🔗 Join Channel" - Open channel link

---

## File Structure

```
kinobot/
├── main.py                 # Main bot entry point
├── config.py              # Configuration & constants
├── database.py            # Supabase database manager
├── admin.py               # Admin panel features
├── handlers_search.py     # Search functionality
├── handlers_subscription.py # Channel verification
├── handlers_admin.py      # Admin handlers
├── schema.sql             # Database schema
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (create this)
├── .env.example          # Example .env file
└── SETUP_GUIDE.md        # This file
```

---

## Security Best Practices

1. **Never commit .env file** - Add to `.gitignore`
2. **Use strong admin IDs** - Keep list private
3. **Limit admin access** - Only trusted people
4. **Rotate SUPABASE_KEY** - Monthly if in production
5. **Use HTTPS only** - For all external connections
6. **Validate inputs** - Bot already does this
7. **Monitor logs** - Check for errors regularly

---

## Performance Tips

1. **Database Indexing**: Already included in schema.sql
2. **Caching**: Add caching for popular searches
3. **Batch Operations**: Use for large broadcasts
4. **Async Processing**: Consider for heavy operations

---

## Common Errors & Solutions

| Error | Cause | Solution |
|-------|-------|----------|
| `ModuleNotFoundError: No module named 'telebot'` | Dependencies not installed | Run `pip install -r requirements.txt` |
| `Invalid token` | Wrong BOT_TOKEN | Verify token from BotFather |
| `Connection refused` | Supabase not reachable | Check internet, verify URL |
| `Unauthorized` | Invalid SUPABASE_KEY | Get correct key from API settings |
| `TimeoutError` | Network too slow | Check connection, retry later |

---

## Next Steps

1. **Add Movies**: Use admin panel `/admin` → Media Upload
2. **Test Features**: Try all search commands
3. **Configure Channels**: Set up subscription requirements
4. **Monitor**: Check `/stats` regularly
5. **Deploy**: Move to production server when ready
6. **Promote**: Share bot link with users

---

## Support & Resources

- **Telegram Bot API**: https://core.telegram.org/bots/api
- **Supabase Docs**: https://supabase.com/docs
- **pyTelegramBotAPI**: https://github.com/eternnoir/pyTelegramBotAPI
- **Python Docs**: https://docs.python.org/3/

---

## License

This bot is created for educational purposes. Modify and use as needed.

---

**Last Updated**: 2024
**Version**: 1.0.0
