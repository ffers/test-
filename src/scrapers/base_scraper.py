"""Base scraper class for rental listing websites."""
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
import requests
from bs4 import BeautifulSoup
import logging
from src.config import config

logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """Abstract base class for rental listing scrapers."""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': config.USER_AGENT,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })

    @abstractmethod
    def get_source_name(self) -> str:
        """Return the name of the source (e.g., 'funda', 'pararius')."""
        pass

    @abstractmethod
    def build_search_url(self, city: str, min_price: Optional[int] = None,
                        max_price: Optional[int] = None) -> str:
        """Build search URL with filters."""
        pass

    @abstractmethod
    def parse_listing(self, listing_element) -> Optional[Dict]:
        """Parse a single listing element into structured data."""
        pass

    @abstractmethod
    def extract_listings(self, soup: BeautifulSoup) -> List:
        """Extract listing elements from page."""
        pass

    def fetch_page(self, url: str) -> Optional[BeautifulSoup]:
        """Fetch and parse a page."""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'lxml')
        except Exception as e:
            logger.error(f"Error fetching {url}: {e}")
            return None

    def scrape(self, city: str, min_price: Optional[int] = None,
              max_price: Optional[int] = None) -> List[Dict]:
        """
        Scrape listings for given filters.

        Args:
            city: City to search in
            min_price: Minimum price filter
            max_price: Maximum price filter

        Returns:
            List of listing dictionaries
        """
        url = self.build_search_url(city, min_price, max_price)
        logger.info(f"Scraping {self.get_source_name()}: {url}")

        soup = self.fetch_page(url)
        if not soup:
            return []

        listing_elements = self.extract_listings(soup)
        listings = []

        for element in listing_elements:
            listing_data = self.parse_listing(element)
            if listing_data:
                listing_data['source'] = self.get_source_name()
                listings.append(listing_data)

        logger.info(f"Found {len(listings)} listings from {self.get_source_name()}")
        return listings

    @staticmethod
    def is_agent_listing(text: str) -> bool:
        """Check if listing is from an agent (to be filtered out)."""
        agent_keywords = [
            'makelaar', 'agent', 'agency', 'agentschap',
            'estate agent', 'property agent', 'rental agent'
        ]
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in agent_keywords)
