#!/usr/bin/env python3
"""
Drata Integrations Scraper

This script scrapes the Drata integrations page and compiles a list of
integrations organized by category and status.
"""

import json
import time
from typing import Dict, List
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


class DrataScraper:
    """Scraper for Drata integrations page."""

    BASE_URL = "https://drata.com"
    INTEGRATIONS_URL = "https://drata.com/platform/integrations"

    def __init__(self):
        """Initialize the scraper with proper headers."""
        self.session = requests.Session()
        # Use headers that mimic a real browser
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })

    def scrape_integrations(self) -> Dict[str, List[Dict]]:
        """
        Scrape integrations from the Drata page.

        Returns:
            Dictionary with integrations organized by category and status
        """
        try:
            response = self.session.get(self.INTEGRATIONS_URL, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            integrations = {
                'by_category': {},
                'by_status': {},
                'all': []
            }

            # Try multiple possible selectors for integration cards
            # Modern sites often use class patterns like these:
            selectors = [
                'div[class*="integration"]',
                'div[class*="card"]',
                'a[class*="integration"]',
                'div[data-integration]',
                'article',
            ]

            integration_elements = []
            for selector in selectors:
                elements = soup.select(selector)
                if elements:
                    integration_elements = elements
                    print(f"Found {len(elements)} elements using selector: {selector}")
                    break

            if not integration_elements:
                print("Warning: No integration elements found. Page might be JavaScript-rendered.")
                print("Consider using the Selenium version of this scraper.")
                return integrations

            # Parse each integration
            for elem in integration_elements:
                integration = self._parse_integration_element(elem)
                if integration and integration.get('name'):
                    integrations['all'].append(integration)

                    # Organize by category
                    category = integration.get('category', 'Uncategorized')
                    if category not in integrations['by_category']:
                        integrations['by_category'][category] = []
                    integrations['by_category'][category].append(integration)

                    # Organize by status
                    status = integration.get('status', 'Unknown')
                    if status not in integrations['by_status']:
                        integrations['by_status'][status] = []
                    integrations['by_status'][status].append(integration)

            return integrations

        except requests.RequestException as e:
            print(f"Error fetching page: {e}")
            return {'by_category': {}, 'by_status': {}, 'all': []}

    def _parse_integration_element(self, elem) -> Dict:
        """
        Parse an integration element to extract relevant data.

        Args:
            elem: BeautifulSoup element containing integration data

        Returns:
            Dictionary with integration details
        """
        integration = {}

        # Try to find name
        name_elem = (
            elem.find('h2') or
            elem.find('h3') or
            elem.find('h4') or
            elem.find(class_=lambda x: x and 'title' in x.lower()) or
            elem.find(class_=lambda x: x and 'name' in x.lower())
        )
        if name_elem:
            integration['name'] = name_elem.get_text(strip=True)

        # Try to find category
        category_elem = (
            elem.find(class_=lambda x: x and 'category' in x.lower()) or
            elem.find(class_=lambda x: x and 'tag' in x.lower())
        )
        if category_elem:
            integration['category'] = category_elem.get_text(strip=True)

        # Try to find status
        status_elem = (
            elem.find(class_=lambda x: x and 'status' in x.lower()) or
            elem.find(class_=lambda x: x and 'badge' in x.lower())
        )
        if status_elem:
            integration['status'] = status_elem.get_text(strip=True)

        # Try to find description
        desc_elem = (
            elem.find('p') or
            elem.find(class_=lambda x: x and 'description' in x.lower())
        )
        if desc_elem:
            integration['description'] = desc_elem.get_text(strip=True)

        # Try to find logo/image
        img_elem = elem.find('img')
        if img_elem:
            src = img_elem.get('src', '') or img_elem.get('data-src', '')
            if src:
                integration['logo'] = urljoin(self.BASE_URL, src)

        # Try to find link
        link_elem = elem.find('a') if elem.name != 'a' else elem
        if link_elem and link_elem.get('href'):
            integration['url'] = urljoin(self.BASE_URL, link_elem['href'])

        return integration


def main():
    """Main function to run the scraper."""
    print("Starting Drata integrations scraper...")
    print("=" * 60)

    scraper = DrataScraper()
    integrations = scraper.scrape_integrations()

    # Print summary
    print(f"\nTotal integrations found: {len(integrations['all'])}")
    print(f"\nCategories found: {len(integrations['by_category'])}")
    for category, items in integrations['by_category'].items():
        print(f"  - {category}: {len(items)} integrations")

    print(f"\nStatuses found: {len(integrations['by_status'])}")
    for status, items in integrations['by_status'].items():
        print(f"  - {status}: {len(items)} integrations")

    # Save to JSON file
    output_file = 'drata_integrations.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(integrations, f, indent=2, ensure_ascii=False)

    print(f"\n✓ Results saved to {output_file}")

    # Print first few integrations as sample
    if integrations['all']:
        print("\nSample integrations:")
        print("-" * 60)
        for integration in integrations['all'][:5]:
            print(f"\nName: {integration.get('name', 'N/A')}")
            print(f"Category: {integration.get('category', 'N/A')}")
            print(f"Status: {integration.get('status', 'N/A')}")
            if integration.get('description'):
                print(f"Description: {integration.get('description')[:100]}...")


if __name__ == '__main__':
    main()
