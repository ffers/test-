"""Funda.nl scraper for rental listings."""
from typing import Optional, List, Dict
from bs4 import BeautifulSoup
import re
import logging
from src.scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class FundaScraper(BaseScraper):
    """Scraper for Funda.nl rental listings."""

    BASE_URL = "https://www.funda.nl"

    def get_source_name(self) -> str:
        return "funda"

    def build_search_url(self, city: str, min_price: Optional[int] = None,
                        max_price: Optional[int] = None) -> str:
        """Build Funda search URL."""
        city_slug = city.lower().replace(' ', '-')
        url = f"{self.BASE_URL}/huur/{city_slug}/"

        # Add price filters
        price_parts = []
        if min_price:
            price_parts.append(f"{min_price}+")
        if max_price:
            if min_price:
                price_parts = [f"{min_price}-{max_price}"]
            else:
                price_parts.append(f"0-{max_price}")

        if price_parts:
            url += f"{price_parts[0]}/"

        # Filter out agent listings
        url += "?object_type=apartment&publication_date=3"  # Last 3 days

        return url

    def extract_listings(self, soup: BeautifulSoup) -> List:
        """Extract listing elements from Funda search page."""
        # Funda uses search-result class for listings
        listings = soup.find_all('div', {'data-test-id': 'search-result-item'})
        if not listings:
            # Fallback to other possible selectors
            listings = soup.find_all('div', class_=re.compile(r'search-result'))
        return listings

    def parse_listing(self, listing_element) -> Optional[Dict]:
        """Parse a Funda listing element."""
        try:
            # Extract URL and ID
            link = listing_element.find('a', {'data-test-id': 'object-image-link'})
            if not link:
                link = listing_element.find('a', href=True)

            if not link:
                return None

            url = link.get('href', '')
            if not url.startswith('http'):
                url = self.BASE_URL + url

            # Extract external ID from URL
            external_id = url.split('/')[-2] if '/' in url else url

            # Extract title
            title_elem = listing_element.find('h2', {'data-test-id': 'street-name-house-number'})
            if not title_elem:
                title_elem = listing_element.find('h2')
            title = title_elem.get_text(strip=True) if title_elem else "Unknown"

            # Extract price
            price_elem = listing_element.find('p', {'data-test-id': 'price-rent'})
            if not price_elem:
                price_elem = listing_element.find('span', class_=re.compile(r'price'))

            price = 0
            if price_elem:
                price_text = price_elem.get_text(strip=True)
                price_match = re.search(r'€\s*([\d.]+)', price_text.replace(',', ''))
                if price_match:
                    price = int(float(price_match.group(1)))

            # Extract area (square meters)
            area = None
            area_elem = listing_element.find('li', {'data-test-id': 'object-surface-area'})
            if not area_elem:
                area_elem = listing_element.find(text=re.compile(r'm²'))

            if area_elem:
                area_text = str(area_elem)
                area_match = re.search(r'(\d+)\s*m²', area_text)
                if area_match:
                    area = int(area_match.group(1))

            # Extract city
            city_elem = listing_element.find('div', {'data-test-id': 'city'})
            if not city_elem:
                city_elem = listing_element.find('div', class_=re.compile(r'city'))
            city = city_elem.get_text(strip=True) if city_elem else "Unknown"

            # Extract image
            img_elem = listing_element.find('img')
            image_url = img_elem.get('src', '') if img_elem else None

            # Check if from agent
            description = listing_element.get_text()
            is_agent = self.is_agent_listing(description)

            return {
                'external_id': f"funda_{external_id}",
                'title': title,
                'url': url,
                'city': city,
                'price': price,
                'area': area,
                'description': description[:500] if description else None,
                'image_url': image_url,
                'is_agent': is_agent
            }

        except Exception as e:
            logger.error(f"Error parsing Funda listing: {e}")
            return None
