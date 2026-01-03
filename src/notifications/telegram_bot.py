"""Telegram bot for user interaction and notifications."""
import logging
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ConversationHandler, ContextTypes, filters
)
from src.config import config
from src.database.db import db
from src.database.models import User, UserFilter, NotificationChannel, SubscriptionStatus

logger = logging.getLogger(__name__)

# Conversation states
CITY, MIN_PRICE, MAX_PRICE, MIN_AREA, MAX_AREA, SOURCES = range(6)


class TelegramBot:
    """Telegram bot handler."""

    def __init__(self):
        self.application = None

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command."""
        telegram_id = str(update.effective_user.id)

        with db.get_session() as session:
            user = session.query(User).filter_by(telegram_id=telegram_id).first()

            if not user:
                # Create new user with 24h trial
                user = User(
                    telegram_id=telegram_id,
                    trial_ends_at=datetime.utcnow() + timedelta(hours=config.TRIAL_HOURS),
                    subscription_status=SubscriptionStatus.TRIAL
                )
                session.add(user)
                session.commit()

                await update.message.reply_text(
                    f"🎉 Welcome to Rental Alert Bot NL!\n\n"
                    f"You have a {config.TRIAL_HOURS}h FREE trial.\n"
                    f"Get instant alerts for new rental listings without agents!\n\n"
                    f"Use /add to create your first search filter.\n"
                    f"Use /help to see all commands."
                )
            else:
                if user.is_active:
                    await update.message.reply_text(
                        "Welcome back! 👋\n\n"
                        "Use /add to add a new filter\n"
                        "Use /list to see your active filters\n"
                        "Use /help for all commands"
                    )
                else:
                    await update.message.reply_text(
                        "Your subscription has expired. 😞\n\n"
                        f"Subscribe for €{config.MONTHLY_PRICE_EUR}/month to continue receiving alerts!\n"
                        "Use /subscribe to get started."
                    )

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command."""
        help_text = """
🏠 *Rental Alert Bot NL - Commands*

*Setup:*
/start - Start the bot
/add - Add a new search filter
/list - View your active filters
/delete - Delete a filter

*Subscription:*
/status - Check your subscription
/subscribe - Subscribe (€15/month)

*Other:*
/help - Show this message
/cancel - Cancel current operation

*How it works:*
1. Set your search filters (city, price, size)
2. We check Funda, Pararius, Kamernet every 5-10 minutes
3. Get instant alerts for new listings *without agents*!
"""
        await update.message.reply_text(help_text, parse_mode='Markdown')

    async def add_filter_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Start adding a new filter."""
        telegram_id = str(update.effective_user.id)

        with db.get_session() as session:
            user = session.query(User).filter_by(telegram_id=telegram_id).first()

            if not user or not user.is_active:
                await update.message.reply_text(
                    "Please /start the bot or /subscribe first!"
                )
                return ConversationHandler.END

        await update.message.reply_text(
            "Let's create a new search filter! 🔍\n\n"
            "Which city are you looking in?\n"
            "(e.g., Amsterdam, Rotterdam, Utrecht)"
        )
        return CITY

    async def filter_city(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle city input."""
        context.user_data['city'] = update.message.text
        await update.message.reply_text(
            f"Great! Searching in {update.message.text} 🏙️\n\n"
            "What's your minimum price? (in €)\n"
            "Type 0 or 'skip' for no minimum."
        )
        return MIN_PRICE

    async def filter_min_price(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle minimum price input."""
        text = update.message.text.lower()
        if text == 'skip':
            context.user_data['min_price'] = None
        else:
            try:
                context.user_data['min_price'] = int(text)
            except ValueError:
                await update.message.reply_text("Please enter a valid number or 'skip'")
                return MIN_PRICE

        await update.message.reply_text(
            "What's your maximum price? (in €)\n"
            "Type 'skip' for no maximum."
        )
        return MAX_PRICE

    async def filter_max_price(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle maximum price input."""
        text = update.message.text.lower()
        if text == 'skip':
            context.user_data['max_price'] = None
        else:
            try:
                context.user_data['max_price'] = int(text)
            except ValueError:
                await update.message.reply_text("Please enter a valid number or 'skip'")
                return MAX_PRICE

        await update.message.reply_text(
            "Minimum area in m²?\n"
            "Type 'skip' for no minimum."
        )
        return MIN_AREA

    async def filter_min_area(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle minimum area input."""
        text = update.message.text.lower()
        if text == 'skip':
            context.user_data['min_area'] = None
        else:
            try:
                context.user_data['min_area'] = int(text)
            except ValueError:
                await update.message.reply_text("Please enter a valid number or 'skip'")
                return MIN_AREA

        await update.message.reply_text(
            "Maximum area in m²?\n"
            "Type 'skip' for no maximum."
        )
        return MAX_AREA

    async def filter_max_area(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle maximum area input and save filter."""
        text = update.message.text.lower()
        if text == 'skip':
            context.user_data['max_area'] = None
        else:
            try:
                context.user_data['max_area'] = int(text)
            except ValueError:
                await update.message.reply_text("Please enter a valid number or 'skip'")
                return MAX_AREA

        # Save filter to database
        telegram_id = str(update.effective_user.id)

        with db.get_session() as session:
            user = session.query(User).filter_by(telegram_id=telegram_id).first()

            new_filter = UserFilter(
                user_id=user.id,
                city=context.user_data['city'],
                min_price=context.user_data.get('min_price'),
                max_price=context.user_data.get('max_price'),
                min_area=context.user_data.get('min_area'),
                max_area=context.user_data.get('max_area'),
                notification_channel=NotificationChannel.TELEGRAM
            )
            session.add(new_filter)
            session.commit()

        # Build summary
        summary = f"✅ Filter created!\n\n"
        summary += f"📍 City: {context.user_data['city']}\n"
        if context.user_data.get('min_price'):
            summary += f"💰 Min: €{context.user_data['min_price']}\n"
        if context.user_data.get('max_price'):
            summary += f"💰 Max: €{context.user_data['max_price']}\n"
        if context.user_data.get('min_area'):
            summary += f"📏 Min: {context.user_data['min_area']}m²\n"
        if context.user_data.get('max_area'):
            summary += f"📏 Max: {context.user_data['max_area']}m²\n"

        summary += "\n🔔 You'll receive alerts every 5-10 minutes!"

        await update.message.reply_text(summary)

        # Clear context
        context.user_data.clear()

        return ConversationHandler.END

    async def list_filters(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """List user's active filters."""
        telegram_id = str(update.effective_user.id)

        with db.get_session() as session:
            user = session.query(User).filter_by(telegram_id=telegram_id).first()

            if not user:
                await update.message.reply_text("Please /start first!")
                return

            filters = session.query(UserFilter).filter_by(
                user_id=user.id,
                is_active=True
            ).all()

            if not filters:
                await update.message.reply_text(
                    "You don't have any active filters yet.\n"
                    "Use /add to create one!"
                )
                return

            message = "🔍 Your active filters:\n\n"
            for i, f in enumerate(filters, 1):
                message += f"{i}. {f.city}"
                if f.min_price or f.max_price:
                    message += f" | €{f.min_price or 0}-{f.max_price or '∞'}"
                if f.min_area or f.max_area:
                    message += f" | {f.min_area or 0}-{f.max_area or '∞'}m²"
                message += "\n"

            await update.message.reply_text(message)

    async def send_listing_alert(self, telegram_id: str, listing_data: dict):
        """Send a listing alert to user."""
        message = f"🆕 New listing!\n\n"
        message += f"📍 {listing_data['title']}\n"
        message += f"🏙️ {listing_data['city']}\n"
        message += f"💰 €{listing_data['price']}/month\n"
        if listing_data.get('area'):
            message += f"📏 {listing_data['area']}m²\n"
        message += f"\n🔗 {listing_data['url']}\n"
        message += f"\n📱 Source: {listing_data['source']}"

        try:
            await self.application.bot.send_message(
                chat_id=telegram_id,
                text=message,
                disable_web_page_preview=False
            )
            return True
        except Exception as e:
            logger.error(f"Error sending message to {telegram_id}: {e}")
            return False

    def setup(self):
        """Setup bot handlers."""
        self.application = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()

        # Conversation handler for adding filters
        conv_handler = ConversationHandler(
            entry_points=[CommandHandler('add', self.add_filter_start)],
            states={
                CITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.filter_city)],
                MIN_PRICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.filter_min_price)],
                MAX_PRICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.filter_max_price)],
                MIN_AREA: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.filter_min_area)],
                MAX_AREA: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.filter_max_area)],
            },
            fallbacks=[CommandHandler('cancel', lambda u, c: ConversationHandler.END)]
        )

        # Add handlers
        self.application.add_handler(CommandHandler('start', self.start_command))
        self.application.add_handler(CommandHandler('help', self.help_command))
        self.application.add_handler(CommandHandler('list', self.list_filters))
        self.application.add_handler(conv_handler)

    def run(self):
        """Run the bot."""
        self.setup()
        logger.info("Starting Telegram bot...")
        self.application.run_polling()


# Global bot instance
telegram_bot = TelegramBot()
