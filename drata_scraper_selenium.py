#!/usr/bin/env python3
"""
Drata Integrations Scraper - Selenium Version

This version uses Selenium to handle JavaScript-rendered content.
Use this if the basic scraper doesn't work due to dynamic content.
"""

import json
import time
from typing import Dict, List

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException


class DrataSeleniumScraper:
    """Selenium-based scraper for Drata integrations page."""

    INTEGRATIONS_URL = "https://drata.com/platform/integrations"

    def __init__(self, headless: bool = True):
        """
        Initialize the Selenium scraper.

        Args:
            headless: Run browser in headless mode (no GUI)
        """
        self.headless = headless
        self.driver = None

    def setup_driver(self):
        """Setup Chrome WebDriver with appropriate options."""
        chrome_options = Options()

        if self.headless:
            chrome_options.add_argument('--headless')

        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

        # Suppress logging
        chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])

        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.implicitly_wait(10)

    def scrape_integrations(self) -> Dict[str, List[Dict]]:
        """
        Scrape integrations from the Drata page using Selenium.

        Returns:
            Dictionary with integrations organized by category and status
        """
        if not self.driver:
            self.setup_driver()

        integrations = {
            'by_category': {},
            'by_status': {},
            'all': []
        }

        try:
            print(f"Loading page: {self.INTEGRATIONS_URL}")
            self.driver.get(self.INTEGRATIONS_URL)

            # Wait for page to load and render
            time.sleep(3)

            # Try to wait for integration elements to appear
            wait = WebDriverWait(self.driver, 10)

            # Common selectors for integration listings
            possible_selectors = [
                (By.CSS_SELECTOR, '[class*="integration-card"]'),
                (By.CSS_SELECTOR, '[class*="integration-item"]'),
                (By.CSS_SELECTOR, '[data-testid*="integration"]'),
                (By.CSS_SELECTOR, 'div[class*="card"]'),
                (By.CSS_SELECTOR, 'article'),
                (By.TAG_NAME, 'article'),
            ]

            integration_elements = []

            for by_type, selector in possible_selectors:
                try:
                    wait.until(EC.presence_of_element_located((by_type, selector)))
                    elements = self.driver.find_elements(by_type, selector)
                    if elements:
                        integration_elements = elements
                        print(f"Found {len(elements)} elements using: {selector}")
                        break
                except TimeoutException:
                    continue

            # If we still don't have elements, try scrolling and waiting
            if not integration_elements:
                print("Scrolling page to load dynamic content...")
                self._scroll_page()
                time.sleep(2)

                # Try again
                for by_type, selector in possible_selectors:
                    try:
                        elements = self.driver.find_elements(by_type, selector)
                        if len(elements) > 5:  # At least a reasonable number
                            integration_elements = elements
                            print(f"Found {len(elements)} elements after scrolling using: {selector}")
                            break
                    except:
                        continue

            if not integration_elements:
                print("Warning: Could not find integration elements.")
                print("Page source length:", len(self.driver.page_source))

                # Save page source for debugging
                with open('debug_page.html', 'w', encoding='utf-8') as f:
                    f.write(self.driver.page_source)
                print("Saved page source to debug_page.html for inspection")

                return integrations

            # Parse each integration
            print(f"Parsing {len(integration_elements)} integration elements...")
            for idx, elem in enumerate(integration_elements):
                try:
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
                except Exception as e:
                    print(f"Error parsing element {idx}: {e}")
                    continue

            return integrations

        except Exception as e:
            print(f"Error during scraping: {e}")
            return integrations

        finally:
            if self.driver:
                self.driver.quit()

    def _scroll_page(self):
        """Scroll the page to trigger lazy loading."""
        last_height = self.driver.execute_script("return document.body.scrollHeight")

        for _ in range(3):  # Scroll a few times
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1)

            new_height = self.driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height

    def _parse_integration_element(self, elem) -> Dict:
        """
        Parse an integration element to extract relevant data.

        Args:
            elem: Selenium WebElement containing integration data

        Returns:
            Dictionary with integration details
        """
        integration = {}

        try:
            # Try to find name
            name_selectors = [
                (By.TAG_NAME, 'h2'),
                (By.TAG_NAME, 'h3'),
                (By.TAG_NAME, 'h4'),
                (By.CSS_SELECTOR, '[class*="title"]'),
                (By.CSS_SELECTOR, '[class*="name"]'),
            ]

            for by_type, selector in name_selectors:
                try:
                    name_elem = elem.find_element(by_type, selector)
                    if name_elem and name_elem.text.strip():
                        integration['name'] = name_elem.text.strip()
                        break
                except NoSuchElementException:
                    continue

            # Try to find category/tags
            category_selectors = [
                (By.CSS_SELECTOR, '[class*="category"]'),
                (By.CSS_SELECTOR, '[class*="tag"]'),
                (By.CSS_SELECTOR, '[data-category]'),
            ]

            for by_type, selector in category_selectors:
                try:
                    category_elem = elem.find_element(by_type, selector)
                    if category_elem and category_elem.text.strip():
                        integration['category'] = category_elem.text.strip()
                        break
                except NoSuchElementException:
                    continue

            # Try to find status
            status_selectors = [
                (By.CSS_SELECTOR, '[class*="status"]'),
                (By.CSS_SELECTOR, '[class*="badge"]'),
                (By.CSS_SELECTOR, '[data-status]'),
            ]

            for by_type, selector in status_selectors:
                try:
                    status_elem = elem.find_element(by_type, selector)
                    if status_elem and status_elem.text.strip():
                        integration['status'] = status_elem.text.strip()
                        break
                except NoSuchElementException:
                    continue

            # Try to find description
            try:
                desc_elem = elem.find_element(By.TAG_NAME, 'p')
                if desc_elem and desc_elem.text.strip():
                    integration['description'] = desc_elem.text.strip()
            except NoSuchElementException:
                pass

            # Try to find logo
            try:
                img_elem = elem.find_element(By.TAG_NAME, 'img')
                src = img_elem.get_attribute('src') or img_elem.get_attribute('data-src')
                if src:
                    integration['logo'] = src
            except NoSuchElementException:
                pass

            # Try to find link
            try:
                link_elem = elem.find_element(By.TAG_NAME, 'a')
                href = link_elem.get_attribute('href')
                if href:
                    integration['url'] = href
            except NoSuchElementException:
                pass

            # Get all text if we don't have much data
            if len(integration) < 2:
                all_text = elem.text.strip()
                if all_text and not integration.get('name'):
                    # Use first line as name
                    lines = [l.strip() for l in all_text.split('\n') if l.strip()]
                    if lines:
                        integration['name'] = lines[0]
                        if len(lines) > 1:
                            integration['description'] = ' '.join(lines[1:])

        except Exception as e:
            print(f"Error extracting data from element: {e}")

        return integration


def main():
    """Main function to run the Selenium scraper."""
    print("Starting Drata integrations scraper (Selenium version)...")
    print("=" * 60)
    print("Note: This requires ChromeDriver to be installed.")
    print("=" * 60)

    scraper = DrataSeleniumScraper(headless=True)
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
    output_file = 'drata_integrations_selenium.json'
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
                desc = integration.get('description', '')
                print(f"Description: {desc[:100]}...")


if __name__ == '__main__':
    main()
