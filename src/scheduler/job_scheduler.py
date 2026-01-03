"""Job scheduler for periodic scraping and notifications."""
import logging
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy import and_
from src.config import config
from src.database.db import db
from src.database.models import User, UserFilter, Listing, Notification, NotificationChannel
from src.scrapers.funda import FundaScraper
from src.scrapers.pararius import PariusScraper
from src.scrapers.kamernet import KamernetScraper
from src.notifications.telegram_bot import telegram_bot
from src.notifications.email_sender import email_sender

logger = logging.getLogger(__name__)


class RentalAlertScheduler:
    """Scheduler for rental alert jobs."""

    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.scrapers = {
            'funda': FundaScraper(),
            'pararius': PariusScraper(),
            'kamernet': KamernetScraper()
        }

    def check_and_notify_new_listings(self):
        """
        Main job: Check for new listings and notify users.
        This runs every SCRAPE_INTERVAL_MINUTES.
        """
        logger.info("Starting scraping job...")

        with db.get_session() as session:
            # Get all active users with active filters
            active_users = session.query(User).filter(
                User.subscription_status.in_(['trial', 'active'])
            ).all()

            logger.info(f"Processing {len(active_users)} active users")

            for user in active_users:
                if not user.is_active:
                    continue

                # Get user's active filters
                filters = session.query(UserFilter).filter_by(
                    user_id=user.id,
                    is_active=True
                ).all()

                for user_filter in filters:
                    self._process_filter(user, user_filter, session)

    def _process_filter(self, user: User, user_filter: UserFilter, session):
        """Process a single user filter."""
        logger.info(f"Processing filter for {user.telegram_id}: {user_filter.city}")

        new_listings = []

        # Check each enabled source
        sources_to_check = []
        if user_filter.check_funda:
            sources_to_check.append('funda')
        if user_filter.check_pararius:
            sources_to_check.append('pararius')
        if user_filter.check_kamernet:
            sources_to_check.append('kamernet')

        for source_name in sources_to_check:
            scraper = self.scrapers[source_name]

            try:
                # Scrape listings
                scraped_listings = scraper.scrape(
                    city=user_filter.city,
                    min_price=user_filter.min_price,
                    max_price=user_filter.max_price
                )

                for listing_data in scraped_listings:
                    # Check if listing already exists
                    existing = session.query(Listing).filter_by(
                        external_id=listing_data['external_id']
                    ).first()

                    if existing:
                        continue

                    # Create new listing
                    listing = Listing(
                        external_id=listing_data['external_id'],
                        source=listing_data['source'],
                        title=listing_data['title'],
                        url=listing_data['url'],
                        city=listing_data['city'],
                        price=listing_data['price'],
                        area=listing_data.get('area'),
                        description=listing_data.get('description'),
                        image_url=listing_data.get('image_url'),
                        is_agent=listing_data.get('is_agent', False)
                    )

                    # Check if matches filter
                    if listing.matches_filter(user_filter):
                        session.add(listing)
                        session.flush()  # Get listing ID

                        new_listings.append(listing)

                        # Create notification record
                        notification = Notification(
                            user_id=user.id,
                            listing_id=listing.id,
                            channel=user_filter.notification_channel
                        )

                        # Send notification
                        success = self._send_notification(
                            user,
                            listing_data,
                            user_filter.notification_channel
                        )

                        notification.success = success
                        if not success:
                            notification.error_message = "Failed to send notification"

                        session.add(notification)

            except Exception as e:
                logger.error(f"Error processing {source_name} for user {user.id}: {e}")

        if new_listings:
            logger.info(f"Sent {len(new_listings)} new listings to user {user.telegram_id}")
        else:
            logger.debug(f"No new listings for user {user.telegram_id}")

        session.commit()

    def _send_notification(self, user: User, listing_data: dict,
                          channel: NotificationChannel) -> bool:
        """Send notification to user via specified channel."""
        try:
            if channel == NotificationChannel.TELEGRAM:
                if user.telegram_id:
                    # Send async (will be handled by telegram bot)
                    import asyncio
                    try:
                        loop = asyncio.get_event_loop()
                    except RuntimeError:
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)

                    return loop.run_until_complete(
                        telegram_bot.send_listing_alert(user.telegram_id, listing_data)
                    )

            elif channel == NotificationChannel.EMAIL:
                if user.email:
                    return email_sender.send_listing_alert(user.email, listing_data)

            return False

        except Exception as e:
            logger.error(f"Error sending notification: {e}")
            return False

    def cleanup_old_listings(self):
        """Clean up listings older than 30 days."""
        logger.info("Cleaning up old listings...")

        try:
            with db.get_session() as session:
                from datetime import timedelta
                cutoff_date = datetime.utcnow() - timedelta(days=30)

                deleted = session.query(Listing).filter(
                    Listing.discovered_at < cutoff_date
                ).delete()

                session.commit()
                logger.info(f"Deleted {deleted} old listings")

        except Exception as e:
            logger.error(f"Error cleaning up listings: {e}")

    def start(self):
        """Start the scheduler."""
        # Add main scraping job
        self.scheduler.add_job(
            self.check_and_notify_new_listings,
            trigger=IntervalTrigger(minutes=config.SCRAPE_INTERVAL_MINUTES),
            id='scrape_listings',
            name='Scrape rental listings',
            replace_existing=True
        )

        # Add cleanup job (runs daily)
        self.scheduler.add_job(
            self.cleanup_old_listings,
            trigger=IntervalTrigger(hours=24),
            id='cleanup_listings',
            name='Cleanup old listings',
            replace_existing=True
        )

        logger.info(f"Scheduler started - checking every {config.SCRAPE_INTERVAL_MINUTES} minutes")
        self.scheduler.start()

    def stop(self):
        """Stop the scheduler."""
        self.scheduler.shutdown()
        logger.info("Scheduler stopped")


# Global scheduler instance
scheduler = RentalAlertScheduler()
