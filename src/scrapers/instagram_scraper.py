"""
Scraper para Instagram usando Selenium.
Usa un navegador real (Chrome) para evitar bloqueos de Instagram.
"""
from typing import Dict, List, Any
from datetime import datetime
import re
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager

from .base_scraper import BaseScraper


class InstagramSeleniumScraper(BaseScraper):
    """
    Scraper para perfiles públicos de Instagram usando Selenium.
    Simula un navegador real para evitar detección.
    """

    def scrape(self) -> List[Dict[str, Any]]:
        """
        Realiza el scraping del perfil de Instagram usando Selenium.

        Returns:
            Lista de registros de precios extraídos
        """
        if not self.gym_instagram:
            self.logger.warning(f"No hay Instagram configurado para {self.gym_name}")
            return []

        driver = None
        try:
            self.logger.info(f"Scrapeando Instagram de {self.gym_name}: @{self.gym_instagram}")

            # Configurar Chrome en modo headless
            chrome_options = Options()
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            chrome_options.add_argument('--lang=es-AR')

            # Inicializar driver
            try:
                # Intentar obtener el path del chromedriver
                driver_path = ChromeDriverManager().install()

                # Fix: webdriver-manager a veces retorna el archivo incorrecto
                # Buscar el ejecutable real 'chromedriver' en el directorio
                from pathlib import Path
                driver_dir = Path(driver_path).parent
                chromedriver_exec = driver_dir / 'chromedriver'

                if chromedriver_exec.exists():
                    driver_path = str(chromedriver_exec)

                service = Service(driver_path)
                driver = webdriver.Chrome(service=service, options=chrome_options)
            except Exception as e:
                self.logger.error(f"Error inicializando ChromeDriver: {str(e)}")
                # Intentar sin especificar service (usar chromedriver del PATH)
                driver = webdriver.Chrome(options=chrome_options)

            driver.set_page_load_timeout(30)

            # Navegar al perfil
            profile_url = f"https://www.instagram.com/{self.gym_instagram}/"
            driver.get(profile_url)

            # Esperar a que cargue
            time.sleep(3)

            # Extraer datos
            records = self._extract_from_page(driver)

            self.logger.info(
                f"Extraídos {len(records)} precios de Instagram de {self.gym_name}"
            )

            return records

        except TimeoutException:
            self.logger.warning(f"Timeout scrapeando Instagram de {self.gym_name}")
            return []
        except Exception as e:
            self.logger.error(f"Error scrapeando Instagram de {self.gym_name}: {str(e)}")
            return []
        finally:
            if driver:
                driver.quit()

    def _extract_from_page(self, driver) -> List[Dict[str, Any]]:
        """
        Extrae información del perfil de Instagram.

        Args:
            driver: WebDriver de Selenium

        Returns:
            Lista de registros de precios
        """
        records = []

        try:
            # Obtener el HTML completo de la página
            page_source = driver.page_source

            # Intentar extraer bio desde meta tags
            try:
                bio_meta = driver.find_element(By.XPATH, '//meta[@property="og:description"]')
                bio = bio_meta.get_attribute('content')
                if bio:
                    self.logger.debug(f"Bio encontrada: {bio[:100]}...")
                    records.extend(self._extract_prices_from_text(bio, 'instagram_bio'))
            except NoSuchElementException:
                self.logger.debug("No se encontró meta description")

            # Buscar precios en el HTML completo
            price_pattern = re.compile(r'\$\s*\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{2})?')
            matches = price_pattern.findall(page_source)

            # Procesar matches únicos
            seen_prices = set()
            for match in matches[:10]:  # Limitar a 10 primeros
                price = self.normalize_price(match)

                if price and price > 1000 and price not in seen_prices:
                    seen_prices.add(price)

                    # Buscar contexto
                    context = self._get_price_context_from_html(page_source, match)
                    plan_type = self._infer_plan_type(context)
                    promo_text = self.extract_promo_text(context)

                    # Evitar duplicados por plan_type
                    if not any(r['price'] == price and r['plan_type'] == plan_type for r in records):
                        records.append({
                            'gym_name': self.gym_name,
                            'url': f"https://www.instagram.com/{self.gym_instagram}/",
                            'plan_type': plan_type,
                            'price': price,
                            'source': 'instagram',
                            'promo_text': promo_text,
                            'captured_at': datetime.now()
                        })

        except Exception as e:
            self.logger.warning(f"Error extrayendo datos de Instagram: {str(e)}")

        return records

    def _extract_prices_from_text(self, text: str, source: str) -> List[Dict[str, Any]]:
        """
        Extrae precios de un texto usando regex.

        Args:
            text: Texto donde buscar precios
            source: Fuente del texto

        Returns:
            Lista de registros
        """
        records = []

        price_pattern = re.compile(r'\$\s*\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{2})?')
        matches = price_pattern.findall(text)

        seen_prices = set()
        for match in matches:
            price = self.normalize_price(match)

            if price and price > 1000 and price not in seen_prices:
                seen_prices.add(price)

                context = self._get_price_context(text, match)
                plan_type = self._infer_plan_type(context)
                promo_text = self.extract_promo_text(context)

                records.append({
                    'gym_name': self.gym_name,
                    'url': f"https://www.instagram.com/{self.gym_instagram}/",
                    'plan_type': plan_type,
                    'price': price,
                    'source': source,
                    'promo_text': promo_text,
                    'captured_at': datetime.now()
                })

        return records

    def _get_price_context(self, text: str, price_match: str, window: int = 50) -> str:
        """
        Obtiene el contexto alrededor de un precio encontrado.

        Args:
            text: Texto completo
            price_match: Precio encontrado
            window: Caracteres antes y después

        Returns:
            Contexto del precio
        """
        idx = text.find(price_match)
        if idx == -1:
            return price_match

        start = max(0, idx - window)
        end = min(len(text), idx + len(price_match) + window)

        return text[start:end]

    def _get_price_context_from_html(self, html: str, price_match: str, window: int = 100) -> str:
        """
        Obtiene el contexto de un precio en HTML.

        Args:
            html: HTML completo
            price_match: Precio encontrado
            window: Caracteres antes y después

        Returns:
            Contexto del precio
        """
        idx = html.find(price_match)
        if idx == -1:
            return price_match

        start = max(0, idx - window)
        end = min(len(html), idx + len(price_match) + window)

        # Limpiar HTML tags
        context = html[start:end]
        context = re.sub(r'<[^>]+>', ' ', context)
        context = ' '.join(context.split())

        return context

    def _infer_plan_type(self, text: str) -> str:
        """
        Infiere el tipo de plan desde el contexto.

        Args:
            text: Texto de contexto

        Returns:
            Tipo de plan
        """
        text_lower = text.lower()

        if any(word in text_lower for word in ['trimestral', '3 meses', 'tres meses']):
            return 'trimestral'
        elif any(word in text_lower for word in ['diario', 'día', 'pase diario']):
            return 'diario'
        elif any(word in text_lower for word in ['promo', 'promoción', 'oferta', 'descuento']):
            return 'promocion'
        else:
            return 'mensual'
