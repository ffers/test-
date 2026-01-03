"""Test script for scrapers - Run this to verify scrapers are working."""
import sys
import logging
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.scrapers.funda import FundaScraper
from src.scrapers.pararius import PariusScraper
from src.scrapers.kamernet import KamernetScraper

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def test_scraper(scraper, name: str, city: str = "Amsterdam"):
    """Test a single scraper."""
    print(f"\n{'='*60}")
    print(f"Testing {name} Scraper")
    print(f"{'='*60}")

    try:
        listings = scraper.scrape(city=city, max_price=2000)

        print(f"✓ Found {len(listings)} listings")

        if listings:
            print(f"\nSample listing:")
            listing = listings[0]
            print(f"  Title: {listing.get('title', 'N/A')}")
            print(f"  City: {listing.get('city', 'N/A')}")
            print(f"  Price: €{listing.get('price', 'N/A')}")
            print(f"  Area: {listing.get('area', 'N/A')}m²")
            print(f"  URL: {listing.get('url', 'N/A')[:80]}...")
            print(f"  Agent: {listing.get('is_agent', False)}")
        else:
            print("⚠ No listings found (this might be normal if no new listings match)")

        return True

    except Exception as e:
        print(f"✗ Error: {e}")
        logger.exception(f"Error testing {name}")
        return False


def main():
    """Run all scraper tests."""
    print("🏠 Rental Alert Bot - Scraper Test Suite")
    print("=" * 60)

    city = input("Enter city to test (default: Amsterdam): ").strip() or "Amsterdam"

    scrapers = [
        (FundaScraper(), "Funda"),
        (PariusScraper(), "Pararius"),
        (KamernetScraper(), "Kamernet"),
    ]

    results = {}

    for scraper, name in scrapers:
        results[name] = test_scraper(scraper, name, city)

    # Summary
    print(f"\n{'='*60}")
    print("Summary")
    print(f"{'='*60}")

    for name, success in results.items():
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"{name:20} {status}")

    total = len(results)
    passed = sum(results.values())

    print(f"\nTotal: {passed}/{total} scrapers working")

    if passed == total:
        print("\n🎉 All scrapers are working!")
        return 0
    else:
        print("\n⚠ Some scrapers failed. Check the logs above.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
