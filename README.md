# 🏠 Rental Alert Bot NL

**Get instant alerts for new rental listings in the Netherlands - WITHOUT AGENTS!**

Automatically scrapes Funda, Pararius, and Kamernet every 5-10 minutes and sends you Telegram alerts for new listings that match your filters.

---

## 🎯 Features

- ✅ **Multi-platform scraping**: Funda, Pararius, Kamernet
- ✅ **Smart filters**: City, price range, area (m²)
- ✅ **Agent filtering**: Only listings from direct landlords
- ✅ **Instant alerts**: Telegram + Email notifications
- ✅ **24h FREE trial**: Test before you buy
- ✅ **Subscription system**: €15/month with Stripe + iDEAL

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- PostgreSQL database
- Telegram Bot Token (from [@BotFather](https://t.me/botfather))
- SendGrid API key (optional, for email alerts)
- Stripe account (optional, for payments)

### Installation

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd rental-alert-bot
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up PostgreSQL database**
```bash
# Create database
createdb rental_alert_bot

# Or using psql
psql -U postgres
CREATE DATABASE rental_alert_bot;
```

4. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env with your credentials
```

Required variables:
```env
DATABASE_URL=postgresql://username:password@localhost:5432/rental_alert_bot
TELEGRAM_BOT_TOKEN=your_bot_token_here
```

5. **Run the bot**
```bash
python main.py
```

---

## 📱 Usage

### For Users

1. **Start the bot**: Open Telegram and search for your bot, then `/start`
2. **Add a filter**: Use `/add` and follow the prompts
   - City (e.g., Amsterdam, Rotterdam)
   - Min/Max price
   - Min/Max area (m²)
3. **Get alerts**: Receive notifications every 5-10 minutes!

### Bot Commands

- `/start` - Start the bot and get 24h free trial
- `/add` - Create a new search filter
- `/list` - View your active filters
- `/delete` - Remove a filter
- `/status` - Check subscription status
- `/subscribe` - Subscribe for €15/month
- `/help` - Show all commands

---

## 🏗️ Architecture

```
rental-alert-bot/
├── src/
│   ├── config.py              # Configuration management
│   ├── database/
│   │   ├── models.py          # SQLAlchemy models
│   │   └── db.py              # Database connection
│   ├── scrapers/
│   │   ├── base_scraper.py    # Base scraper class
│   │   ├── funda.py           # Funda.nl scraper
│   │   ├── pararius.py        # Pararius.nl scraper
│   │   └── kamernet.py        # Kamernet.nl scraper
│   ├── notifications/
│   │   ├── telegram_bot.py    # Telegram bot handlers
│   │   └── email_sender.py    # Email notifications
│   └── scheduler/
│       └── job_scheduler.py   # APScheduler jobs
├── main.py                    # Application entry point
├── requirements.txt           # Python dependencies
└── .env.example              # Environment template
```

---

## 🛠️ Development

### Database Models

- **User**: User accounts with subscription status
- **UserFilter**: Search filters (city, price, area)
- **Listing**: Scraped rental listings
- **Notification**: Notification history

### Adding a New Scraper

1. Create a new scraper class in `src/scrapers/`
2. Inherit from `BaseScraper`
3. Implement required methods:
   - `get_source_name()`
   - `build_search_url()`
   - `extract_listings()`
   - `parse_listing()`
4. Add to scheduler in `job_scheduler.py`

Example:
```python
from src.scrapers.base_scraper import BaseScraper

class NewSiteScraper(BaseScraper):
    def get_source_name(self) -> str:
        return "newsite"

    # Implement other methods...
```

---

## 💰 Monetization Setup

### Stripe Integration

1. Create a Stripe account at [stripe.com](https://stripe.com)
2. Enable iDEAL payment method (important for Dutch users!)
3. Get your API keys from the Stripe Dashboard
4. Add to `.env`:
```env
STRIPE_SECRET_KEY=sk_test_...
STRIPE_PUBLISHABLE_KEY=pk_test_...
```

### Subscription Flow

1. User starts 24h free trial
2. After trial, use `/subscribe` command
3. Payment via Stripe (supports iDEAL)
4. Subscription status tracked in database

---

## 🚢 Deployment

### Option 1: VPS (DigitalOcean, AWS, etc.)

1. **Set up server**
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3-pip postgresql
```

2. **Install dependencies**
```bash
pip3 install -r requirements.txt
```

3. **Set up systemd service**
```bash
sudo nano /etc/systemd/system/rental-alert-bot.service
```

```ini
[Unit]
Description=Rental Alert Bot NL
After=network.target postgresql.service

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/rental-alert-bot
Environment="PATH=/usr/bin"
ExecStart=/usr/bin/python3 main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

4. **Start service**
```bash
sudo systemctl enable rental-alert-bot
sudo systemctl start rental-alert-bot
sudo systemctl status rental-alert-bot
```

### Option 2: Docker

1. **Create Dockerfile**
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

2. **Create docker-compose.yml**
```yaml
version: '3.8'

services:
  bot:
    build: .
    env_file: .env
    depends_on:
      - db
    restart: unless-stopped

  db:
    image: postgres:14
    environment:
      POSTGRES_DB: rental_alert_bot
      POSTGRES_USER: bot
      POSTGRES_PASSWORD: your_password
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

3. **Run**
```bash
docker-compose up -d
```

---

## 📊 Business Metrics

### Target Metrics (First Month)

- **Users**: 20 paying subscribers
- **MRR**: €300 (20 × €15)
- **Conversion**: 30% trial → paid
- **Churn**: <10%

### Growth Plan

1. **Week 1-2**: Launch MVP, get first 10 users
2. **Week 3**: Collect 3+ testimonials
3. **Week 4**: Build landing page, enable payments
4. **Month 2+**: Scale to 50 users (€750 MRR)

### Expansion

- **Belgium** (Immoweb, Zimmo): Same codebase, new scrapers
- **Germany** (ImmobilienScout24): 83M population market
- **WhatsApp notifications**: Higher engagement
- **B2B**: Sell to relocation agencies (€500-1000/month)

---

## 🔒 Legal & Compliance

### Web Scraping

- **Respect robots.txt**: Check each site's policy
- **Rate limiting**: 5-10 minute intervals (not aggressive)
- **User agent**: Identify your bot properly
- **ToS compliance**: Review each platform's terms

### GDPR

- Store minimal user data (Telegram ID, email)
- Provide data export/deletion on request
- Privacy policy on landing page
- Cookie consent (if applicable)

---

## 🐛 Troubleshooting

### Common Issues

**Database connection errors**
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Test connection
psql -U your_user -d rental_alert_bot
```

**Scraper not finding listings**
```python
# Websites change their HTML frequently
# Update selectors in scrapers/*.py
```

**Telegram bot not responding**
```bash
# Check token is valid
# Verify bot is not already running
# Check logs: tail -f rental_alert_bot.log
```

---

## 📈 Analytics & Monitoring

### Key Metrics to Track

- Active users (trial vs paid)
- Listings scraped per hour
- Notifications sent
- Conversion rate (trial → paid)
- Churn rate
- Response time (scraping speed)

### Recommended Tools

- **Sentry**: Error tracking
- **Grafana**: Metrics visualization
- **PostgreSQL**: Query logs for slow queries
- **Telegram**: User engagement metrics

---

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

## 📝 License

MIT License - See LICENSE file for details

---

## 💬 Support

- **Issues**: [GitHub Issues](your-repo-url/issues)
- **Email**: support@rentalert.nl
- **Telegram**: @yourusername

---

## 🎯 Roadmap

### MVP (Done ✅)
- [x] Funda, Pararius, Kamernet scrapers
- [x] Telegram bot with filters
- [x] Email notifications
- [x] PostgreSQL database
- [x] 24h trial system
- [x] Subscription tracking

### v1.1 (Next 2 weeks)
- [ ] Stripe payment integration
- [ ] Landing page
- [ ] User analytics dashboard
- [ ] Better error handling for scrapers

### v1.2 (Month 2)
- [ ] WhatsApp notifications
- [ ] Advanced filters (bedrooms, furnished, etc.)
- [ ] Favorite listings
- [ ] Search history

### v2.0 (Quarter 2)
- [ ] Belgium market (Immoweb)
- [ ] Germany market (ImmobilienScout24)
- [ ] Mobile app
- [ ] B2B dashboard for agencies

---

## 🌟 Success Stories

*After launching, add user testimonials here!*

> "Found my apartment in Amsterdam within 2 days! No agent fees!" - User 1

> "Best €15/month I've ever spent. Saved me hours of manual searching." - User 2

---

**Built with ❤️ for the expat community in the Netherlands**

**No more agent fees. No more endless searching. Just instant alerts.**

---

## 🚀 Getting Your First Users

1. **Reddit**: Post in r/Netherlands, r/Amsterdam, r/Netherlands_Expats
2. **Facebook Groups**: Dutch expat groups
3. **LinkedIn**: Target IT professionals relocating
4. **Discord**: Expat community servers
5. **Word of mouth**: Happy users are your best marketing!

Target message:
```
🏠 Stop refreshing Funda every hour!

Get instant Telegram alerts for new rentals in NL (no agents!).
Free 24h trial → €15/month if you like it.

Scans Funda + Pararius + Kamernet every 5 minutes.
I built this for myself, now sharing with others.

[Bot link]
```

---

**Ready to dominate the Dutch rental market? Let's go! 🚀**
