"""Kamernet.nl scraper for rental listings."""
from typing import Optional, List, Dict
from bs4 import BeautifulSoup
import re
import logging
from src.scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class KamernetScraper(BaseScraper):
    """Scraper for Kamernet.nl rental listings."""

    BASE_URL = "https://kamernet.nl"

    def get_source_name(self) -> str:
        return "kamernet"

    def build_search_url(self, city: str, min_price: Optional[int] = None,
                        max_price: Optional[int] = None) -> str:
        """Build Kamernet search URL."""
        city_slug = city.lower().replace(' ', '-')
        url = f"{self.BASE_URL}/huren/kamers-{city_slug}"

        params = []
        if min_price:
            params.append(f"minPrice={min_price}")
        if max_price:
            params.append(f"maxPrice={max_price}")

        # Filter for recent listings
        params.append("searchview=3")  # List view

        if params:
            url += "?" + "&".join(params)

        return url

    def extract_listings(self, soup: BeautifulSoup) -> List:
        """Extract listing elements from Kamernet search page."""
        listings = soup.find_all('div', class_='room-tile')
        if not listings:
            # Try alternative selectors
            listings = soup.find_all('article', class_='room')
        if not listings:
            listings = soup.find_all('div', {'data-room-id': True})
        return listings

    def parse_listing(self, listing_element) -> Optional[Dict]:
        """Parse a Kamernet listing element."""
        try:
            # Extract URL and ID
            link = listing_element.find('a', class_='room-link')
            if not link:
                link = listing_element.find('a', href=True)

            if not link:
                return None

            url = link.get('href', '')
            if not url.startswith('http'):
                url = self.BASE_URL + url

            # Extract external ID
            external_id = listing_element.get('data-room-id')
            if not external_id:
                external_id = url.split('/')[-1].split('?')[0]

            # Extract title
            title_elem = listing_element.find('h2', class_='room-title')
            if not title_elem:
                title_elem = listing_element.find('h2')
            if not title_elem:
                title_elem = listing_element.find('a', class_='room-link')
            title = title_elem.get_text(strip=True) if title_elem else "Unknown"

            # Extract price
            price_elem = listing_element.find('div', class_='room-price')
            if not price_elem:
                price_elem = listing_element.find('span', class_='price')
            if not price_elem:
                price_elem = listing_element.find(text=re.compile(r'€'))

            price = 0
            if price_elem:
                price_text = str(price_elem)
                price_match = re.search(r'€\s*([\d.,]+)', price_text.replace(',', ''))
                if price_match:
                    price = int(float(price_match.group(1).replace('.', '')))

            # Extract area
            area = None
            area_elem = listing_element.find('div', class_='room-size')
            if not area_elem:
                area_text = listing_element.get_text()
                area_match = re.search(r'(\d+)\s*m²', area_text)
                if area_match:
                    area = int(area_match.group(1))
            else:
                area_text = area_elem.get_text()
                area_match = re.search(r'(\d+)', area_text)
                if area_match:
                    area = int(area_match.group(1))

            # Extract city
            city_elem = listing_element.find('div', class_='room-city')
            if not city_elem:
                city_elem = listing_element.find('span', class_='city')
            city = city_elem.get_text(strip=True) if city_elem else "Unknown"

            # Extract image
            img_elem = listing_element.find('img', class_='room-image')
            if not img_elem:
                img_elem = listing_element.find('img')
            image_url = img_elem.get('src', '') if img_elem else None

            # Check if from agent/agency
            description = listing_element.get_text()
            is_agent = self.is_agent_listing(description)

            return {
                'external_id': f"kamernet_{external_id}",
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
            logger.error(f"Error parsing Kamernet listing: {e}")
            return None
