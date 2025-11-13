"""
Base scraper class with reusable methods for web scraping
"""
import time
import logging
from typing import Optional, List, Dict, Any
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    WebDriverException,
    StaleElementReferenceException
)
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import (
    SELENIUM_OPTIONS,
    TIMEOUT,
    MAX_RETRIES,
    DELAY_BETWEEN_REQUESTS,
    USER_AGENT,
    COMMON_SELECTORS
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class BaseScraper:
    """Base class for web scraping with Selenium and BeautifulSoup"""

    def __init__(self, headless: bool = True):
        """Initialize the scraper"""
        self.headless = headless
        self.driver: Optional[webdriver.Chrome] = None
        self.wait: Optional[WebDriverWait] = None

    def setup_driver(self):
        """Setup Chrome driver with options"""
        try:
            chrome_options = Options()

            if self.headless or SELENIUM_OPTIONS.get('headless', True):
                chrome_options.add_argument('--headless=new')

            # Add other options
            chrome_options.add_argument(f'user-agent={USER_AGENT}')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_experimental_option('excludeSwitches', ['enable-automation'])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            chrome_options.add_argument('--window-size=1920,1080')

            # Disable images for faster loading (optional)
            # prefs = {'profile.managed_default_content_settings.images': 2}
            # chrome_options.add_experimental_option('prefs', prefs)

            # Setup service
            service = Service(ChromeDriverManager().install())

            # Create driver
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

            # Setup wait
            self.wait = WebDriverWait(self.driver, TIMEOUT)

            logger.info("Chrome driver initialized successfully")
        except Exception as e:
            logger.error(f"Error setting up Chrome driver: {e}")
            raise

    def close_driver(self):
        """Close the Chrome driver"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("Chrome driver closed successfully")
            except Exception as e:
                logger.error(f"Error closing Chrome driver: {e}")

    def get_page(self, url: str, retries: int = MAX_RETRIES) -> bool:
        """Navigate to a URL with retry logic"""
        for attempt in range(retries):
            try:
                logger.info(f"Navigating to {url} (attempt {attempt + 1}/{retries})")
                self.driver.get(url)
                time.sleep(DELAY_BETWEEN_REQUESTS)

                # Handle common popups
                self.close_modal()
                self.accept_cookies()

                return True
            except WebDriverException as e:
                logger.warning(f"Error navigating to {url}: {e}")
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    logger.error(f"Failed to navigate to {url} after {retries} attempts")
                    return False

    def close_modal(self):
        """Try to close common modal dialogs"""
        for selector in COMMON_SELECTORS['modal_close']:
            try:
                close_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                if close_button.is_displayed():
                    close_button.click()
                    logger.info(f"Closed modal using selector: {selector}")
                    time.sleep(1)
                    return True
            except (NoSuchElementException, TimeoutException):
                continue
        return False

    def accept_cookies(self):
        """Try to accept cookie consent"""
        for selector in COMMON_SELECTORS['cookie_accept']:
            try:
                cookie_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                if cookie_button.is_displayed():
                    cookie_button.click()
                    logger.info(f"Accepted cookies using selector: {selector}")
                    time.sleep(1)
                    return True
            except (NoSuchElementException, TimeoutException):
                continue
        return False

    def wait_for_element(
        self,
        selector: str,
        by: By = By.CSS_SELECTOR,
        timeout: int = TIMEOUT
    ) -> Optional[Any]:
        """Wait for an element to be present"""
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, selector))
            )
            return element
        except TimeoutException:
            logger.warning(f"Element not found: {selector}")
            return None

    def wait_for_elements(
        self,
        selector: str,
        by: By = By.CSS_SELECTOR,
        timeout: int = TIMEOUT
    ) -> List[Any]:
        """Wait for multiple elements to be present"""
        try:
            elements = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_all_elements_located((by, selector))
            )
            return elements
        except TimeoutException:
            logger.warning(f"Elements not found: {selector}")
            return []

    def scroll_to_element(self, element):
        """Scroll to an element"""
        try:
            self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", element)
            time.sleep(0.5)
        except Exception as e:
            logger.warning(f"Error scrolling to element: {e}")

    def scroll_to_bottom(self, pause_time: float = 1.0):
        """Scroll to bottom of page to load dynamic content"""
        try:
            last_height = self.driver.execute_script("return document.body.scrollHeight")
            while True:
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(pause_time)
                new_height = self.driver.execute_script("return document.body.scrollHeight")
                if new_height == last_height:
                    break
                last_height = new_height
            logger.info("Scrolled to bottom of page")
        except Exception as e:
            logger.error(f"Error scrolling to bottom: {e}")

    def get_page_source(self) -> str:
        """Get the page source HTML"""
        return self.driver.page_source

    def get_soup(self) -> BeautifulSoup:
        """Get BeautifulSoup object from current page"""
        return BeautifulSoup(self.get_page_source(), 'lxml')

    def click_element(self, selector: str, by: By = By.CSS_SELECTOR) -> bool:
        """Click an element safely"""
        try:
            element = self.wait_for_element(selector, by)
            if element:
                self.scroll_to_element(element)
                element.click()
                time.sleep(1)
                return True
        except Exception as e:
            logger.warning(f"Error clicking element {selector}: {e}")
        return False

    def extract_text(self, element, selector: str) -> Optional[str]:
        """Extract text from an element using BeautifulSoup"""
        try:
            if isinstance(element, BeautifulSoup):
                found = element.select_one(selector)
            else:
                found = element.find(selector)

            if found:
                text = found.get_text(strip=True)
                return text if text else None
        except Exception as e:
            logger.warning(f"Error extracting text from {selector}: {e}")
        return None

    def extract_text_multiple(self, element, selector: str) -> List[str]:
        """Extract text from multiple elements"""
        try:
            if isinstance(element, BeautifulSoup):
                found = element.select(selector)
            else:
                found = element.find_all(selector)

            return [el.get_text(strip=True) for el in found if el.get_text(strip=True)]
        except Exception as e:
            logger.warning(f"Error extracting multiple texts from {selector}: {e}")
        return []

    def extract_attribute(self, element, selector: str, attribute: str) -> Optional[str]:
        """Extract attribute from an element"""
        try:
            if isinstance(element, BeautifulSoup):
                found = element.select_one(selector)
            else:
                found = element.find(selector)

            if found and found.has_attr(attribute):
                return found[attribute]
        except Exception as e:
            logger.warning(f"Error extracting attribute {attribute} from {selector}: {e}")
        return None

    def handle_tabs(self) -> List[str]:
        """Handle multiple tabs and return their content"""
        tab_contents = []
        try:
            # Find tab buttons
            tabs = self.driver.find_elements(By.CSS_SELECTOR, '[role="tab"], .tab-button, .nav-tab')

            for i, tab in enumerate(tabs):
                try:
                    self.scroll_to_element(tab)
                    tab.click()
                    time.sleep(2)  # Wait for content to load
                    tab_contents.append(self.get_page_source())
                    logger.info(f"Extracted content from tab {i + 1}")
                except StaleElementReferenceException:
                    logger.warning(f"Tab {i + 1} became stale, skipping")
                except Exception as e:
                    logger.warning(f"Error handling tab {i + 1}: {e}")

        except Exception as e:
            logger.error(f"Error handling tabs: {e}")

        return tab_contents

    def __enter__(self):
        """Context manager entry"""
        self.setup_driver()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close_driver()
