# 🚀 Quick Start Guide

Get your Rental Alert Bot running in 5 minutes!

## Prerequisites

- Python 3.9+
- PostgreSQL
- Telegram account

## Setup Steps

### 1. Get a Telegram Bot Token

1. Open Telegram and search for `@BotFather`
2. Send `/newbot`
3. Follow the prompts to create your bot
4. Copy the bot token (looks like: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 2. Install & Configure

```bash
# Clone the repo
git clone <your-repo>
cd rental-alert-bot

# Run setup script (Linux/Mac)
chmod +x setup.sh
./setup.sh

# Or manually:
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your TELEGRAM_BOT_TOKEN
```

### 3. Database Setup

```bash
# Create PostgreSQL database
createdb rental_alert_bot

# Or using psql:
psql -U postgres
CREATE DATABASE rental_alert_bot;
\q
```

Update your `.env` with the database URL:
```
DATABASE_URL=postgresql://your_user:your_password@localhost:5432/rental_alert_bot
```

### 4. Run the Bot

```bash
python main.py
```

You should see:
```
Starting Rental Alert Bot NL...
Database initialized successfully
Starting job scheduler...
Starting Telegram bot...
Bot is running. Press Ctrl+C to stop.
```

### 5. Test It

1. Open Telegram
2. Search for your bot by username
3. Send `/start`
4. Send `/add` to create your first filter
5. Wait for alerts! (5-10 minutes)

## Quick Test

To test scrapers without running the full bot:

```bash
python tests/test_scrapers.py
```

## Docker Quick Start

```bash
# Edit .env first!
docker-compose up -d
```

## Troubleshooting

### Bot not responding?
- Check `TELEGRAM_BOT_TOKEN` in `.env`
- Make sure bot is not running multiple times
- Check logs: `tail -f rental_alert_bot.log`

### Database errors?
- Verify PostgreSQL is running: `systemctl status postgresql`
- Test connection: `psql -U your_user -d rental_alert_bot`

### No listings found?
- Scrapers might need updates (websites change HTML)
- Check logs for errors
- Test individual scrapers: `python tests/test_scrapers.py`

## Next Steps

- [ ] Add your first search filter with `/add`
- [ ] Set up SendGrid for email alerts (optional)
- [ ] Configure Stripe for payments (optional)
- [ ] Deploy to a server (see README.md)
- [ ] Create your landing page (edit `landing/index.html`)

## Support

- Full docs: See [README.md](README.md)
- Issues: Create a GitHub issue
- Community: Join our Telegram group

Happy hunting! 🏠
