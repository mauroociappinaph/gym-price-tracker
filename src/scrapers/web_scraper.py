"""
Scraper para sitios web de gimnasios.
Soporta tanto sitios estáticos (BeautifulSoup) como dinámicos (Playwright).
"""
from typing import Dict, List, Any, Optional
from bs4 import BeautifulSoup
from datetime import datetime

from .base_scraper import BaseScraper


class WebScraper(BaseScraper):
    """
    Scraper para sitios web de gimnasios usando BeautifulSoup.
    Para sitios dinámicos, se puede extender con Playwright.
    """

    def scrape(self) -> List[Dict[str, Any]]:
        """
        Realiza el scraping del sitio web del gimnasio.

        Returns:
            Lista de registros de precios extraídos
        """
        if not self.gym_url:
            self.logger.warning(f"No hay URL configurada para {self.gym_name}")
            return []

        try:
            self.logger.info(f"Scrapeando {self.gym_name} desde {self.gym_url}")

            # Realizar request
            response = self.make_request(self.gym_url)
            soup = BeautifulSoup(response.content, 'lxml')

            # Extraer precios según selectores configurados
            price_records = self._extract_prices(soup)

            # Validar registros
            valid_records = [
                record for record in price_records
                if self.validate_price_data(record)
            ]

            self.logger.info(
                f"Extraídos {len(valid_records)} precios válidos de {self.gym_name}"
            )

            return valid_records

        except Exception as e:
            self.logger.error(f"Error scrapeando {self.gym_name}: {str(e)}")
            return []

    def _extract_prices(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """
        Extrae precios del HTML parseado usando los selectores configurados.

        Args:
            soup: Objeto BeautifulSoup con el HTML

        Returns:
            Lista de registros de precios
        """
        records = []

        # Estrategia 1: Usar selectores específicos si están configurados
        if self.selectors:
            records.extend(self._extract_with_selectors(soup))

        # Estrategia 2: Búsqueda heurística si no hay selectores
        if not records:
            records.extend(self._extract_heuristic(soup))

        return records

    def _extract_with_selectors(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """
        Extrae precios usando selectores CSS configurados.

        Args:
            soup: Objeto BeautifulSoup

        Returns:
            Lista de registros
        """
        records = []

        price_selector = self.selectors.get('price')
        plan_selector = self.selectors.get('plan_type')
        promo_selector = self.selectors.get('promo')

        if not price_selector:
            return records

        # Buscar elementos de precio
        price_elements = soup.select(price_selector)

        for idx, price_elem in enumerate(price_elements):
            price_text = price_elem.get_text(strip=True)
            price = self.normalize_price(price_text)

            if price is None:
                continue

            # Intentar obtener tipo de plan
            plan_type = 'mensual'  # Default
            if plan_selector:
                plan_elements = soup.select(plan_selector)
                if idx < len(plan_elements):
                    plan_type = plan_elements[idx].get_text(strip=True).lower()

            # Intentar obtener texto promocional
            promo_text = None
            if promo_selector:
                promo_elements = soup.select(promo_selector)
                if promo_elements:
                    promo_text = self.extract_promo_text(
                        promo_elements[0].get_text(strip=True)
                    )

            records.append({
                'gym_name': self.gym_name,
                'url': self.gym_url,
                'plan_type': plan_type,
                'price': price,
                'source': 'web',
                'promo_text': promo_text,
                'captured_at': datetime.now()
            })

        return records

    def _extract_heuristic(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """
        Extrae precios usando búsqueda heurística cuando no hay selectores.
        Busca patrones comunes de precios en el HTML.

        Args:
            soup: Objeto BeautifulSoup

        Returns:
            Lista de registros
        """
        records = []

        # Buscar todos los textos que parezcan precios
        import re
        price_pattern = re.compile(r'\$\s*\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{2})?')

        # Buscar en elementos comunes
        for element in soup.find_all(['div', 'span', 'p', 'h1', 'h2', 'h3', 'h4']):
            text = element.get_text(strip=True)

            # Buscar precios en el texto
            matches = price_pattern.findall(text)

            for match in matches:
                price = self.normalize_price(match)

                if price and price > 1000:  # Filtrar precios muy bajos (probablemente no sean membresías)
                    # Intentar determinar tipo de plan del contexto
                    plan_type = self._infer_plan_type(text)

                    # Buscar texto promocional en el contexto
                    promo_text = self.extract_promo_text(text)

                    records.append({
                        'gym_name': self.gym_name,
                        'url': self.gym_url,
                        'plan_type': plan_type,
                        'price': price,
                        'source': 'web',
                        'promo_text': promo_text,
                        'captured_at': datetime.now()
                    })

        # Eliminar duplicados basados en precio y plan_type
        unique_records = []
        seen = set()

        for record in records:
            key = (record['price'], record['plan_type'])
            if key not in seen:
                seen.add(key)
                unique_records.append(record)

        return unique_records

    def _infer_plan_type(self, text: str) -> str:
        """
        Infiere el tipo de plan desde el contexto del texto.

        Args:
            text: Texto que contiene el precio

        Returns:
            Tipo de plan inferido
        """
        text_lower = text.lower()

        if any(word in text_lower for word in ['trimestral', '3 meses', 'tres meses']):
            return 'trimestral'
        elif any(word in text_lower for word in ['diario', 'día', 'pase diario']):
            return 'diario'
        elif any(word in text_lower for word in ['promo', 'promoción', 'oferta']):
            return 'promocion'
        else:
            return 'mensual'
