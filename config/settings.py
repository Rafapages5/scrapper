"""
Configuration settings for the banking scraper
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database Configuration
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///data/banking_products.db')

# Scraping Configuration
HEADLESS_MODE = os.getenv('HEADLESS_MODE', 'True').lower() == 'true'
TIMEOUT = int(os.getenv('TIMEOUT', 30))
MAX_RETRIES = int(os.getenv('MAX_RETRIES', 3))
DELAY_BETWEEN_REQUESTS = int(os.getenv('DELAY_BETWEEN_REQUESTS', 2))

# Chrome Driver
CHROME_DRIVER_PATH = os.getenv('CHROME_DRIVER_PATH', 'auto')

# User Agent
USER_AGENT = (
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
    'AppleWebKit/537.36 (KHTML, like Gecko) '
    'Chrome/120.0.0.0 Safari/537.36'
)

# Logging Configuration
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = os.getenv('LOG_FILE', 'logs/scraper.log')

# Create logs directory if it doesn't exist
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

# Export Configuration
EXPORT_DIR = os.getenv('EXPORT_DIR', 'data/exports')
os.makedirs(EXPORT_DIR, exist_ok=True)

# Comparison Configuration
ENABLE_CHANGE_DETECTION = os.getenv('ENABLE_CHANGE_DETECTION', 'True').lower() == 'true'
PREVIOUS_DATA_DIR = os.getenv('PREVIOUS_DATA_DIR', 'data/historical')
os.makedirs(PREVIOUS_DATA_DIR, exist_ok=True)

# Selenium Configuration
SELENIUM_OPTIONS = {
    'headless': HEADLESS_MODE,
    'disable_gpu': True,
    'no_sandbox': True,
    'disable_dev_shm_usage': True,
    'disable_blink_features': 'AutomationControlled',
    'exclude_switches': ['enable-automation'],
    'use_fake_ui_for_media_stream': True,
    'window_size': '1920,1080'
}

# Retry Configuration
RETRY_CONFIG = {
    'max_attempts': MAX_RETRIES,
    'backoff_factor': 2,  # Exponential backoff: 2, 4, 8 seconds
    'retry_on_timeout': True,
    'retry_on_connection_error': True
}

# Supported Banks
BANCOS_SOPORTADOS = [
    'BBVA',
    'Santander',
    'Banamex',
    'Banorte',
    'HSBC',
    'Scotiabank',
    'Inbursa',
    'Banco Azteca',
    'BanBajio',
    'Banregio'
]

# Product Types
TIPOS_PRODUCTOS = [
    'tarjeta_credito',
    'cuenta_ahorro',
    'credito_hipotecario',
    'inversion'
]

# Data cleaning patterns
CLEANING_PATTERNS = {
    'percentage': r'(\d+\.?\d*)%?',
    'currency': r'\$?\s*(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)',
    'number': r'(\d+\.?\d*)',
}

# Common selectors for Mexican banking sites
COMMON_SELECTORS = {
    'modal_close': [
        'button.close',
        '.modal-close',
        '[aria-label="Close"]',
        '.btn-close',
        '#closeModal'
    ],
    'cookie_accept': [
        '#acceptCookies',
        '.cookie-accept',
        'button[aria-label="Accept cookies"]',
        '.accept-cookies'
    ],
    'navigation_buttons': [
        '.next',
        '.siguiente',
        'button[aria-label="Next"]',
        '.carousel-control-next'
    ]
}
