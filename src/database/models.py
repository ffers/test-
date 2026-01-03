"""Database models for Rental Alert Bot."""
from datetime import datetime, timedelta
from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Boolean,
    ForeignKey, Text, Enum
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import enum

Base = declarative_base()


class NotificationChannel(enum.Enum):
    """Notification delivery channels."""
    TELEGRAM = "telegram"
    EMAIL = "email"


class SubscriptionStatus(enum.Enum):
    """User subscription status."""
    TRIAL = "trial"
    ACTIVE = "active"
    EXPIRED = "expired"
    CANCELLED = "cancelled"


class User(Base):
    """User model."""
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    telegram_id = Column(String(100), unique=True, nullable=True)
    email = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    trial_ends_at = Column(DateTime, nullable=True)
    subscription_status = Column(
        Enum(SubscriptionStatus),
        default=SubscriptionStatus.TRIAL
    )
    subscription_ends_at = Column(DateTime, nullable=True)
    stripe_customer_id = Column(String(100), nullable=True)

    # Relationships
    filters = relationship("UserFilter", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user")

    @property
    def is_active(self):
        """Check if user has active subscription or trial."""
        now = datetime.utcnow()
        if self.subscription_status == SubscriptionStatus.TRIAL:
            return self.trial_ends_at and self.trial_ends_at > now
        elif self.subscription_status == SubscriptionStatus.ACTIVE:
            return self.subscription_ends_at and self.subscription_ends_at > now
        return False


class UserFilter(Base):
    """User's rental search filters."""
    __tablename__ = 'user_filters'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)

    # Filter criteria
    city = Column(String(100), nullable=False)
    min_price = Column(Integer, nullable=True)
    max_price = Column(Integer, nullable=True)
    min_area = Column(Integer, nullable=True)  # square meters
    max_area = Column(Integer, nullable=True)

    # Sources to check
    check_funda = Column(Boolean, default=True)
    check_pararius = Column(Boolean, default=True)
    check_kamernet = Column(Boolean, default=True)

    # Notification settings
    notification_channel = Column(
        Enum(NotificationChannel),
        default=NotificationChannel.TELEGRAM
    )

    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="filters")


class Listing(Base):
    """Rental listing."""
    __tablename__ = 'listings'

    id = Column(Integer, primary_key=True)
    external_id = Column(String(255), unique=True, nullable=False)
    source = Column(String(50), nullable=False)  # funda, pararius, kamernet

    # Listing details
    title = Column(String(500), nullable=False)
    url = Column(Text, nullable=False)
    city = Column(String(100), nullable=False)
    price = Column(Integer, nullable=False)
    area = Column(Integer, nullable=True)  # square meters
    description = Column(Text, nullable=True)
    image_url = Column(Text, nullable=True)

    # Metadata
    is_agent = Column(Boolean, default=False)
    posted_at = Column(DateTime, nullable=True)
    discovered_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    notifications = relationship("Notification", back_populates="listing")

    def matches_filter(self, user_filter: UserFilter) -> bool:
        """Check if listing matches user filter."""
        # Skip if from agent
        if self.is_agent:
            return False

        # Check city
        if user_filter.city.lower() not in self.city.lower():
            return False

        # Check price range
        if user_filter.min_price and self.price < user_filter.min_price:
            return False
        if user_filter.max_price and self.price > user_filter.max_price:
            return False

        # Check area range
        if self.area:
            if user_filter.min_area and self.area < user_filter.min_area:
                return False
            if user_filter.max_area and self.area > user_filter.max_area:
                return False

        # Check source
        if self.source == 'funda' and not user_filter.check_funda:
            return False
        if self.source == 'pararius' and not user_filter.check_pararius:
            return False
        if self.source == 'kamernet' and not user_filter.check_kamernet:
            return False

        return True


class Notification(Base):
    """Notification sent to user."""
    __tablename__ = 'notifications'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    listing_id = Column(Integer, ForeignKey('listings.id'), nullable=False)

    channel = Column(Enum(NotificationChannel), nullable=False)
    sent_at = Column(DateTime, default=datetime.utcnow)
    success = Column(Boolean, default=True)
    error_message = Column(Text, nullable=True)

    # Relationships
    user = relationship("User", back_populates="notifications")
    listing = relationship("Listing", back_populates="notifications")
