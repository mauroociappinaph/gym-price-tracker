"""
Analizador de cambios de precios.
Compara precios actuales con históricos y detecta variaciones.
"""
from typing import Dict, List, Any, Tuple
from datetime import datetime, timedelta

from ..utils.logger import LoggerMixin


class PriceAnalyzer(LoggerMixin):
    """
    Analiza cambios en precios comparando ejecuciones.
    """

    def __init__(self, threshold_percentage: float = 5.0):
        """
        Inicializa el analizador.

        Args:
            threshold_percentage: Porcentaje mínimo para considerar cambio significativo
        """
        self.threshold = threshold_percentage

    def analyze_changes(
        self,
        current_prices: List[Dict[str, Any]],
        previous_prices: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Analiza cambios entre precios actuales y anteriores.

        Args:
            current_prices: Lista de precios actuales
            previous_prices: Lista de precios anteriores

        Returns:
            Diccionario con análisis de cambios
        """
        # Organizar precios por gimnasio y plan
        current_map = self._create_price_map(current_prices)
        previous_map = self._create_price_map(previous_prices)

        changes = {
            'increases': [],
            'decreases': [],
            'new_plans': [],
            'removed_plans': [],
            'unchanged': [],
            'summary': {
                'total_changes': 0,
                'significant_changes': 0,
                'total_current': len(current_prices),
                'total_previous': len(previous_prices)
            }
        }

        # Analizar cada precio actual
        for key, current in current_map.items():
            if key in previous_map:
                previous = previous_map[key]
                change_info = self._calculate_change(current, previous)

                if change_info['change_percentage'] > 0:
                    changes['increases'].append(change_info)
                    changes['summary']['total_changes'] += 1

                    if abs(change_info['change_percentage']) >= self.threshold:
                        changes['summary']['significant_changes'] += 1

                elif change_info['change_percentage'] < 0:
                    changes['decreases'].append(change_info)
                    changes['summary']['total_changes'] += 1

                    if abs(change_info['change_percentage']) >= self.threshold:
                        changes['summary']['significant_changes'] += 1
                else:
                    changes['unchanged'].append(change_info)
            else:
                # Plan nuevo
                changes['new_plans'].append({
                    'gym_name': current['gym_name'],
                    'plan_type': current['plan_type'],
                    'price': current['price'],
                    'source': current['source']
                })
                changes['summary']['total_changes'] += 1

        # Detectar planes removidos
        for key, previous in previous_map.items():
            if key not in current_map:
                changes['removed_plans'].append({
                    'gym_name': previous['gym_name'],
                    'plan_type': previous['plan_type'],
                    'previous_price': previous['price']
                })
                changes['summary']['total_changes'] += 1

        return changes

    def _create_price_map(self, prices: List[Dict[str, Any]]) -> Dict[Tuple[str, str], Dict[str, Any]]:
        """
        Crea un mapa de precios indexado por (gimnasio, plan_type).

        Args:
            prices: Lista de precios

        Returns:
            Diccionario con precios indexados
        """
        price_map = {}

        for price in prices:
            key = (price['gym_name'], price['plan_type'])
            # Si hay duplicados, tomar el más reciente
            if key not in price_map or price['captured_at'] > price_map[key]['captured_at']:
                price_map[key] = price

        return price_map

    def _calculate_change(
        self,
        current: Dict[str, Any],
        previous: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calcula el cambio entre dos precios.

        Args:
            current: Precio actual
            previous: Precio anterior

        Returns:
            Diccionario con información del cambio
        """
        price_diff = current['price'] - previous['price']
        percentage_change = (price_diff / previous['price']) * 100 if previous['price'] > 0 else 0

        return {
            'gym_name': current['gym_name'],
            'plan_type': current['plan_type'],
            'current_price': current['price'],
            'previous_price': previous['price'],
            'price_difference': price_diff,
            'change_percentage': percentage_change,
            'is_significant': abs(percentage_change) >= self.threshold,
            'source': current['source']
        }

    def get_top_changes(self, changes: Dict[str, Any], limit: int = 5) -> List[Dict[str, Any]]:
        """
        Obtiene los cambios más significativos.

        Args:
            changes: Resultado de analyze_changes()
            limit: Cantidad máxima de cambios a retornar

        Returns:
            Lista de cambios más significativos
        """
        all_changes = changes['increases'] + changes['decreases']

        # Ordenar por porcentaje de cambio absoluto
        sorted_changes = sorted(
            all_changes,
            key=lambda x: abs(x['change_percentage']),
            reverse=True
        )

        return sorted_changes[:limit]
