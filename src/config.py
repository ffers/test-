"""Configuration management for Rental Alert Bot."""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration."""

    # Database
    DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://localhost:5432/rental_alert_bot')

    # Telegram
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

    # Email
    SENDGRID_API_KEY = os.getenv('SENDGRID_API_KEY')
    FROM_EMAIL = os.getenv('FROM_EMAIL', 'noreply@rentalert.nl')

    # Scraping
    SCRAPE_INTERVAL_MINUTES = int(os.getenv('SCRAPE_INTERVAL_MINUTES', '5'))
    USER_AGENT = os.getenv('USER_AGENT',
                          'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')

    # Stripe
    STRIPE_SECRET_KEY = os.getenv('STRIPE_SECRET_KEY')
    STRIPE_PUBLISHABLE_KEY = os.getenv('STRIPE_PUBLISHABLE_KEY')
    STRIPE_WEBHOOK_SECRET = os.getenv('STRIPE_WEBHOOK_SECRET')

    # App settings
    TRIAL_HOURS = int(os.getenv('TRIAL_HOURS', '24'))
    MONTHLY_PRICE_EUR = int(os.getenv('MONTHLY_PRICE_EUR', '15'))

    @classmethod
    def validate(cls):
        """Validate required configuration."""
        required = ['TELEGRAM_BOT_TOKEN']
        missing = [key for key in required if not getattr(cls, key)]
        if missing:
            raise ValueError(f"Missing required config: {', '.join(missing)}")


config = Config()
