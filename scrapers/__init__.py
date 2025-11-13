"""
Scrapers package for banking products
"""
from .base_scraper import BaseScraper
from .banco_scraper import BancoScraper, scrape_banco_completo
from . import utils

__all__ = ['BaseScraper', 'BancoScraper', 'scrape_banco_completo', 'utils']
