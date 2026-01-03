"""Pararius.nl scraper for rental listings."""
from typing import Optional, List, Dict
from bs4 import BeautifulSoup
import re
import logging
from src.scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class PariusScraper(BaseScraper):
    """Scraper for Pararius.nl rental listings."""

    BASE_URL = "https://www.pararius.nl"

    def get_source_name(self) -> str:
        return "pararius"

    def build_search_url(self, city: str, min_price: Optional[int] = None,
                        max_price: Optional[int] = None) -> str:
        """Build Pararius search URL."""
        city_slug = city.lower().replace(' ', '-')
        url = f"{self.BASE_URL}/huurwoningen/{city_slug}"

        params = []
        if min_price:
            params.append(f"minPrice={min_price}")
        if max_price:
            params.append(f"maxPrice={max_price}")

        if params:
            url += "?" + "&".join(params)

        return url

    def extract_listings(self, soup: BeautifulSoup) -> List:
        """Extract listing elements from Pararius search page."""
        listings = soup.find_all('li', class_='search-list__item--listing')
        if not listings:
            # Fallback
            listings = soup.find_all('section', class_='listing-search-item')
        return listings

    def parse_listing(self, listing_element) -> Optional[Dict]:
        """Parse a Pararius listing element."""
        try:
            # Extract URL and ID
            link = listing_element.find('a', class_='listing-search-item__link')
            if not link:
                link = listing_element.find('a', href=True)

            if not link:
                return None

            url = link.get('href', '')
            if not url.startswith('http'):
                url = self.BASE_URL + url

            # Extract external ID from URL
            external_id = url.split('/')[-1].split('.')[0] if '/' in url else url

            # Extract title
            title_elem = listing_element.find('a', class_='listing-search-item__link--title')
            if not title_elem:
                title_elem = listing_element.find('h2')
            title = title_elem.get_text(strip=True) if title_elem else "Unknown"

            # Extract price
            price_elem = listing_element.find('div', class_='listing-search-item__price')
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
            area_elem = listing_element.find('li', class_='illustrated-features__item--surface-area')
            if not area_elem:
                area_text = listing_element.get_text()
                area_match = re.search(r'(\d+)\s*m²', area_text)
                if area_match:
                    area = int(area_match.group(1))

            # Extract city
            location_elem = listing_element.find('div', class_='listing-search-item__location')
            city = location_elem.get_text(strip=True) if location_elem else "Unknown"

            # Extract image
            img_elem = listing_element.find('img', class_='listing-search-item__image')
            if not img_elem:
                img_elem = listing_element.find('img')
            image_url = img_elem.get('src', '') if img_elem else None

            # Check if from agent
            description = listing_element.get_text()
            is_agent = self.is_agent_listing(description)

            return {
                'external_id': f"pararius_{external_id}",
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
            logger.error(f"Error parsing Pararius listing: {e}")
            return None
