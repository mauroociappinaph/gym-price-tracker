"""
Reporter para generación de archivos (CSV y JSON).
Exporta datos y análisis a archivos persistentes.
"""
import csv
import json
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime, timedelta

from ..utils.logger import LoggerMixin
from ..utils.config import Config


class FileReporter(LoggerMixin):
    """
    Genera reportes en archivos CSV y JSON.
    """

    def __init__(self):
        """Inicializa el reporter."""
        self.config = Config()
        self.reports_dir = self.config.reports_dir
        self.reports_dir.mkdir(parents=True, exist_ok=True)

    def save_prices_csv(self, prices: List[Dict[str, Any]], filename: str = None) -> Path:
        """
        Guarda precios en formato CSV.

        Args:
            prices: Lista de precios
            filename: Nombre del archivo (opcional, se genera automáticamente)

        Returns:
            Path del archivo creado
        """
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"prices_{timestamp}.csv"

        filepath = self.reports_dir / filename

        if not prices:
            self.logger.warning("No hay precios para exportar a CSV")
            return filepath

        # Campos del CSV
        fieldnames = ['gym_name', 'plan_type', 'price', 'source', 'promo_text', 'captured_at']

        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()

            for price in prices:
                row = {k: price.get(k, '') for k in fieldnames}
                # Formatear fecha
                if isinstance(row['captured_at'], datetime):
                    row['captured_at'] = row['captured_at'].strftime('%Y-%m-%d %H:%M:%S')
                writer.writerow(row)

        self.logger.info(f"Precios exportados a CSV: {filepath}")
        return filepath

    def save_analysis_json(
        self,
        current_prices: List[Dict[str, Any]],
        price_changes: Dict[str, Any],
        promo_changes: Dict[str, Any],
        filename: str = None
    ) -> Path:
        """
        Guarda análisis completo en formato JSON.

        Args:
            current_prices: Precios actuales
            price_changes: Análisis de cambios de precios
            promo_changes: Análisis de cambios de promociones
            filename: Nombre del archivo (opcional)

        Returns:
            Path del archivo creado
        """
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"analysis_{timestamp}.json"

        filepath = self.reports_dir / filename

        # Preparar datos para JSON
        data = {
            'generated_at': datetime.now().isoformat(),
            'summary': {
                'total_gyms': len(set(p['gym_name'] for p in current_prices)),
                'total_prices': len(current_prices),
                'total_changes': price_changes['summary']['total_changes'],
                'significant_changes': price_changes['summary']['significant_changes'],
                'new_promos': promo_changes['summary']['new_count'],
                'removed_promos': promo_changes['summary']['removed_count']
            },
            'current_prices': self._serialize_prices(current_prices),
            'price_changes': {
                'increases': price_changes['increases'],
                'decreases': price_changes['decreases'],
                'new_plans': price_changes['new_plans'],
                'removed_plans': price_changes['removed_plans']
            },
            'promo_changes': {
                'new_promos': promo_changes['new_promos'],
                'removed_promos': promo_changes['removed_promos'],
                'modified_promos': promo_changes['modified_promos']
            }
        }

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)

        self.logger.info(f"Análisis exportado a JSON: {filepath}")
        return filepath

    def _serialize_prices(self, prices: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Serializa precios para JSON (convierte datetime a string).

        Args:
            prices: Lista de precios

        Returns:
            Lista serializada
        """
        serialized = []

        for price in prices:
            price_copy = price.copy()
            if isinstance(price_copy.get('captured_at'), datetime):
                price_copy['captured_at'] = price_copy['captured_at'].isoformat()
            serialized.append(price_copy)

        return serialized

    def cleanup_old_reports(self, days: int = 30):
        """
        Elimina reportes más antiguos que N días.

        Args:
            days: Días de retención
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        deleted_count = 0

        for file in self.reports_dir.glob('*'):
            if file.is_file():
                # Obtener fecha de modificación
                mtime = datetime.fromtimestamp(file.stat().st_mtime)

                if mtime < cutoff_date:
                    try:
                        file.unlink()
                        deleted_count += 1
                        self.logger.debug(f"Reporte antiguo eliminado: {file.name}")
                    except Exception as e:
                        self.logger.warning(f"Error eliminando {file.name}: {str(e)}")

        if deleted_count > 0:
            self.logger.info(f"Limpieza completada: {deleted_count} reportes antiguos eliminados")
