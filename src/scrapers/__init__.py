"""Scrapers module for gym price extraction."""
from .base_scraper import BaseScraper
from .web_scraper import WebScraper
from .instagram_scraper import InstagramSeleniumScraper

__all__ = ['BaseScraper', 'WebScraper', 'InstagramSeleniumScraper']
