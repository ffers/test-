"""Main entry point for Rental Alert Bot."""
import logging
import sys
import asyncio
from src.config import config
from src.database.db import db
from src.notifications.telegram_bot import telegram_bot
from src.scheduler.job_scheduler import scheduler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('rental_alert_bot.log')
    ]
)

logger = logging.getLogger(__name__)


def initialize_database():
    """Initialize database connection and create tables."""
    logger.info("Initializing database...")
    try:
        db.initialize()
        db.create_tables()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        sys.exit(1)


async def main():
    """Main application entry point."""
    logger.info("Starting Rental Alert Bot NL...")

    # Validate configuration
    try:
        config.validate()
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        sys.exit(1)

    # Initialize database
    initialize_database()

    # Start scheduler in background
    logger.info("Starting job scheduler...")
    scheduler.start()

    # Run the first scraping job immediately
    logger.info("Running initial scraping job...")
    try:
        scheduler.check_and_notify_new_listings()
    except Exception as e:
        logger.error(f"Error in initial scraping: {e}")

    # Start Telegram bot (this will block)
    logger.info("Starting Telegram bot...")
    try:
        telegram_bot.setup()
        await telegram_bot.application.initialize()
        await telegram_bot.application.start()
        await telegram_bot.application.updater.start_polling()

        # Keep running
        logger.info("Bot is running. Press Ctrl+C to stop.")
        await asyncio.Event().wait()

    except KeyboardInterrupt:
        logger.info("Received shutdown signal")
    except Exception as e:
        logger.error(f"Error running bot: {e}")
    finally:
        # Cleanup
        logger.info("Shutting down...")
        scheduler.stop()
        if telegram_bot.application:
            await telegram_bot.application.updater.stop()
            await telegram_bot.application.stop()
            await telegram_bot.application.shutdown()
        logger.info("Shutdown complete")


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
