"""
Repositorio para operaciones de base de datos SQLite.
Gestiona la persistencia de gimnasios, precios y ejecuciones.
"""
import sqlite3
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from contextlib import contextmanager

from ..utils.logger import LoggerMixin
from ..utils.config import Config


class GymPriceRepository(LoggerMixin):
    """
    Repositorio para gestionar la persistencia de datos de precios de gimnasios.
    """

    def __init__(self, db_path: Optional[Path] = None):
        """
        Inicializa el repositorio y crea las tablas si no existen.

        Args:
            db_path: Ruta a la base de datos (opcional, usa Config por defecto)
        """
        self.config = Config()
        self.db_path = db_path or self.config.db_path

        # Crear base de datos y tablas
        self._initialize_database()

    @contextmanager
    def _get_connection(self):
        """Context manager para conexiones a la base de datos."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Permite acceso por nombre de columna
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            self.logger.error(f"Error en transacción de BD: {str(e)}")
            raise
        finally:
            conn.close()

    def _initialize_database(self):
        """Crea las tablas de la base de datos si no existen."""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # Tabla de gimnasios
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS gyms (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    url TEXT,
                    instagram TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Tabla de registros de precios
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS price_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    gym_id INTEGER NOT NULL,
                    plan_type TEXT NOT NULL,
                    price REAL NOT NULL,
                    source TEXT NOT NULL,
                    promo_text TEXT,
                    captured_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (gym_id) REFERENCES gyms(id)
                )
            ''')

            # Índice para búsquedas por fecha
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_price_records_captured_at
                ON price_records(captured_at)
            ''')

            # Tabla de ejecuciones
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS executions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    status TEXT NOT NULL,
                    gyms_processed INTEGER DEFAULT 0,
                    changes_detected INTEGER DEFAULT 0,
                    errors TEXT,
                    executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            self.logger.debug("Base de datos inicializada correctamente")

    def get_or_create_gym(self, name: str, url: str = None, instagram: str = None) -> int:
        """
        Obtiene el ID de un gimnasio o lo crea si no existe.

        Args:
            name: Nombre del gimnasio
            url: URL del sitio web
            instagram: Usuario de Instagram

        Returns:
            ID del gimnasio
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # Intentar obtener gimnasio existente
            cursor.execute('SELECT id FROM gyms WHERE name = ?', (name,))
            row = cursor.fetchone()

            if row:
                return row['id']

            # Crear nuevo gimnasio
            cursor.execute(
                'INSERT INTO gyms (name, url, instagram) VALUES (?, ?, ?)',
                (name, url, instagram)
            )

            return cursor.lastrowid

    def save_price_record(self, record: Dict[str, Any]) -> int:
        """
        Guarda un registro de precio en la base de datos.

        Args:
            record: Diccionario con datos del precio

        Returns:
            ID del registro creado
        """
        # Obtener o crear gimnasio
        gym_id = self.get_or_create_gym(
            name=record['gym_name'],
            url=record.get('url'),
            instagram=record.get('instagram')
        )

        with self._get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO price_records
                (gym_id, plan_type, price, source, promo_text, captured_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                gym_id,
                record['plan_type'],
                record['price'],
                record['source'],
                record.get('promo_text'),
                record.get('captured_at', datetime.now())
            ))

            return cursor.lastrowid

    def save_price_records(self, records: List[Dict[str, Any]]) -> int:
        """
        Guarda múltiples registros de precios.

        Args:
            records: Lista de diccionarios con datos de precios

        Returns:
            Cantidad de registros guardados
        """
        count = 0
        for record in records:
            try:
                self.save_price_record(record)
                count += 1
            except Exception as e:
                self.logger.error(f"Error guardando registro: {str(e)}")

        return count

    def get_latest_prices(self, days_ago: int = 7) -> List[Dict[str, Any]]:
        """
        Obtiene los precios de la última ejecución (hace N días).

        Args:
            days_ago: Días hacia atrás para buscar

        Returns:
            Lista de registros de precios
        """
        cutoff_date = datetime.now() - timedelta(days=days_ago)

        with self._get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute('''
                SELECT
                    g.name as gym_name,
                    pr.plan_type,
                    pr.price,
                    pr.source,
                    pr.promo_text,
                    pr.captured_at
                FROM price_records pr
                JOIN gyms g ON pr.gym_id = g.id
                WHERE pr.captured_at >= ?
                ORDER BY pr.captured_at DESC
            ''', (cutoff_date,))

            return [dict(row) for row in cursor.fetchall()]

    def get_price_history(self, gym_name: str, plan_type: str = None) -> List[Dict[str, Any]]:
        """
        Obtiene el histórico de precios de un gimnasio.

        Args:
            gym_name: Nombre del gimnasio
            plan_type: Tipo de plan (opcional)

        Returns:
            Lista de registros históricos
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()

            if plan_type:
                cursor.execute('''
                    SELECT
                        pr.plan_type,
                        pr.price,
                        pr.source,
                        pr.promo_text,
                        pr.captured_at
                    FROM price_records pr
                    JOIN gyms g ON pr.gym_id = g.id
                    WHERE g.name = ? AND pr.plan_type = ?
                    ORDER BY pr.captured_at ASC
                ''', (gym_name, plan_type))
            else:
                cursor.execute('''
                    SELECT
                        pr.plan_type,
                        pr.price,
                        pr.source,
                        pr.promo_text,
                        pr.captured_at
                    FROM price_records pr
                    JOIN gyms g ON pr.gym_id = g.id
                    WHERE g.name = ?
                    ORDER BY pr.captured_at ASC
                ''', (gym_name,))

            return [dict(row) for row in cursor.fetchall()]

    def log_execution(self, status: str, gyms_processed: int, changes_detected: int, errors: str = None) -> int:
        """
        Registra una ejecución del script.

        Args:
            status: Estado de la ejecución (OK, WARNING, ERROR)
            gyms_processed: Cantidad de gimnasios procesados
            changes_detected: Cantidad de cambios detectados
            errors: Descripción de errores (opcional)

        Returns:
            ID de la ejecución
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO executions
                (status, gyms_processed, changes_detected, errors)
                VALUES (?, ?, ?, ?)
            ''', (status, gyms_processed, changes_detected, errors))

            return cursor.lastrowid

    def get_last_execution(self) -> Optional[Dict[str, Any]]:
        """
        Obtiene la última ejecución registrada.

        Returns:
            Diccionario con datos de la ejecución o None
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute('''
                SELECT * FROM executions
                ORDER BY executed_at DESC
                LIMIT 1
            ''')

            row = cursor.fetchone()
            return dict(row) if row else None
