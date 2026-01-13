"""
Gestión de configuración del script.
Carga variables de entorno y configuración de gimnasios desde YAML.
"""
import os
import yaml
from pathlib import Path
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv


class Config:
    """
    Clase singleton para gestión de configuración.
    """
    _instance: Optional['Config'] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        """Inicializa la configuración cargando variables de entorno."""
        if self._initialized:
            return

        # Cargar variables de entorno
        load_dotenv()

        # Rutas
        self.data_dir = Path(os.getenv('DATA_DIR', './data'))
        self.logs_dir = Path(os.getenv('LOGS_DIR', './logs'))
        self.config_dir = Path('./config')

        # Configuración de scraping
        self.scraper_timeout = int(os.getenv('SCRAPER_TIMEOUT', '30'))
        self.scraper_retry_attempts = int(os.getenv('SCRAPER_RETRY_ATTEMPTS', '3'))
        self.scraper_delay = int(os.getenv('SCRAPER_DELAY_SECONDS', '2'))

        # User-Agent
        self.user_agent = os.getenv(
            'USER_AGENT',
            'Mozilla/5.0 (compatible; GymPriceTracker/1.0; +https://yoursite.com/bot)'
        )

        # Modo debug
        self.debug_mode = os.getenv('DEBUG_MODE', 'false').lower() == 'true'

        # Crear directorios necesarios
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        (self.data_dir / 'reports').mkdir(parents=True, exist_ok=True)

        # Cargar configuración de gimnasios
        self.gyms = self._load_gyms_config()

        self._initialized = True

    def _load_gyms_config(self) -> List[Dict[str, Any]]:
        """
        Carga la configuración de gimnasios desde el archivo YAML.

        Returns:
            Lista de configuraciones de gimnasios
        """
        config_file = self.config_dir / 'gyms.yaml'

        if not config_file.exists():
            return []

        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
                return data.get('gyms', []) if data else []
        except Exception as e:
            print(f"Error cargando configuración de gimnasios: {e}")
            return []

    @property
    def db_path(self) -> Path:
        """Retorna la ruta de la base de datos."""
        return self.data_dir / 'gym_prices.db'

    @property
    def reports_dir(self) -> Path:
        """Retorna el directorio de reportes."""
        return self.data_dir / 'reports'

    def validate(self) -> bool:
        """
        Valida que la configuración sea correcta.

        Returns:
            True si la configuración es válida
        """
        if not self.gyms:
            print("WARNING: No hay gimnasios configurados en gyms.yaml")
            return False

        if self.scraper_timeout <= 0:
            print("ERROR: SCRAPER_TIMEOUT debe ser mayor a 0")
            return False

        return True
