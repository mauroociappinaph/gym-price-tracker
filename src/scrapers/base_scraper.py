"""
Clase base abstracta para todos los scrapers.
Define la interfaz común y funcionalidades compartidas.
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
import time
import re
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import requests

from ..utils.logger import LoggerMixin
from ..utils.config import Config


class BaseScraper(ABC, LoggerMixin):
    """
    Clase base abstracta para scrapers de gimnasios.
    Implementa lógica común de reintentos, delays y normalización.
    """

    def __init__(self, gym_config: Dict[str, Any]):
        """
        Inicializa el scraper con la configuración del gimnasio.

        Args:
            gym_config: Diccionario con configuración del gimnasio
        """
        self.config = Config()
        self.gym_name = gym_config.get('name', 'Unknown')
        self.gym_url = gym_config.get('url')
        self.gym_instagram = gym_config.get('instagram')
        self.selectors = gym_config.get('selectors', {})
        self.scraper_type = gym_config.get('scraper_type', 'web')

    @abstractmethod
    def scrape(self) -> List[Dict[str, Any]]:
        """
        Método abstracto para realizar el scraping.
        Debe ser implementado por las clases hijas.

        Returns:
            Lista de diccionarios con datos de precios
        """
        pass

    def normalize_price(self, price_text: str) -> Optional[float]:
        """
        Normaliza un texto de precio a un valor numérico.

        Args:
            price_text: Texto con el precio (ej: "$15.000", "15000 pesos")

        Returns:
            Precio como float o None si no se puede parsear
        """
        if not price_text:
            return None

        # Remover símbolos de moneda y texto
        cleaned = re.sub(r'[^\d,.]', '', price_text)

        # Manejar formato argentino (punto como separador de miles, coma como decimal)
        # Ej: "15.000,50" -> 15000.50
        if ',' in cleaned and '.' in cleaned:
            # Si tiene ambos, asumir formato argentino
            cleaned = cleaned.replace('.', '').replace(',', '.')
        elif ',' in cleaned:
            # Solo coma, asumir que es decimal
            cleaned = cleaned.replace(',', '.')
        elif cleaned.count('.') > 1:
            # Múltiples puntos, son separadores de miles
            cleaned = cleaned.replace('.', '')

        try:
            return float(cleaned)
        except ValueError:
            self.logger.warning(f"No se pudo parsear precio: {price_text}")
            return None

    def extract_promo_text(self, text: str) -> Optional[str]:
        """
        Extrae y limpia texto promocional.

        Args:
            text: Texto potencialmente promocional

        Returns:
            Texto limpio o None
        """
        if not text:
            return None

        # Limpiar espacios y normalizar
        cleaned = ' '.join(text.split())

        # Detectar palabras clave promocionales
        promo_keywords = ['promo', 'descuento', 'oferta', 'especial', '%', 'gratis', 'regalo']

        if any(keyword in cleaned.lower() for keyword in promo_keywords):
            return cleaned[:200]  # Limitar longitud

        return None

    def wait_between_requests(self):
        """Espera el delay configurado entre requests."""
        time.sleep(self.config.scraper_delay)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((requests.RequestException, TimeoutError))
    )
    def make_request(self, url: str, **kwargs) -> requests.Response:
        """
        Realiza un request HTTP con reintentos automáticos.

        Args:
            url: URL a consultar
            **kwargs: Argumentos adicionales para requests

        Returns:
            Response object
        """
        headers = kwargs.pop('headers', {})
        headers['User-Agent'] = self.config.user_agent

        self.logger.debug(f"Request a: {url}")

        response = requests.get(
            url,
            headers=headers,
            timeout=self.config.scraper_timeout,
            **kwargs
        )
        response.raise_for_status()

        return response

    def validate_price_data(self, data: Dict[str, Any]) -> bool:
        """
        Valida que un registro de precio tenga los campos mínimos requeridos.

        Args:
            data: Diccionario con datos de precio

        Returns:
            True si es válido
        """
        required_fields = ['gym_name', 'plan_type', 'price', 'source']

        for field in required_fields:
            if field not in data or data[field] is None:
                self.logger.warning(f"Registro inválido, falta campo: {field}")
                return False

        if not isinstance(data['price'], (int, float)) or data['price'] <= 0:
            self.logger.warning(f"Precio inválido: {data.get('price')}")
            return False

        return True
