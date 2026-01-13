"""
Sistema de logging estructurado para el script de scraping.
Proporciona logging dual (consola + archivo) con rotación automática.
"""
import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional


def setup_logger(
    name: str = "gym_tracker",
    log_dir: str = "./logs",
    debug_mode: bool = False
) -> logging.Logger:
    """
    Configura y retorna un logger con formato estructurado.

    Args:
        name: Nombre del logger
        log_dir: Directorio para archivos de log
        debug_mode: Si True, establece nivel DEBUG

    Returns:
        Logger configurado
    """
    # Crear directorio de logs si no existe
    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)

    # Configurar logger
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG if debug_mode else logging.INFO)

    # Evitar duplicación de handlers
    if logger.handlers:
        return logger

    # Formato estructurado con timestamp
    log_format = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Handler para consola
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(log_format)
    logger.addHandler(console_handler)

    # Handler para archivo con timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    file_handler = logging.FileHandler(
        log_path / f"gym_tracker_{timestamp}.log",
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(log_format)
    logger.addHandler(file_handler)

    return logger


class LoggerMixin:
    """
    Mixin para agregar capacidades de logging a cualquier clase.
    """
    @property
    def logger(self) -> logging.Logger:
        """Retorna el logger de la aplicación."""
        return logging.getLogger("gym_tracker")
