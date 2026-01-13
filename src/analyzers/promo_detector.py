"""
Detector de promociones.
Identifica promociones nuevas, eliminadas y cambios en textos promocionales.
"""
from typing import Dict, List, Any, Set

from ..utils.logger import LoggerMixin


class PromoDetector(LoggerMixin):
    """
    Detecta y analiza cambios en promociones.
    """

    def detect_promo_changes(
        self,
        current_prices: List[Dict[str, Any]],
        previous_prices: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Detecta cambios en promociones entre ejecuciones.

        Args:
            current_prices: Lista de precios actuales
            previous_prices: Lista de precios anteriores

        Returns:
            Diccionario con cambios de promociones
        """
        current_promos = self._extract_promos(current_prices)
        previous_promos = self._extract_promos(previous_prices)

        changes = {
            'new_promos': [],
            'removed_promos': [],
            'modified_promos': [],
            'summary': {
                'total_current_promos': len(current_promos),
                'total_previous_promos': len(previous_promos),
                'new_count': 0,
                'removed_count': 0,
                'modified_count': 0
            }
        }

        # Detectar promociones nuevas
        for key, current_promo in current_promos.items():
            if key not in previous_promos:
                changes['new_promos'].append(current_promo)
                changes['summary']['new_count'] += 1
            elif current_promo['promo_text'] != previous_promos[key]['promo_text']:
                # Promoción modificada
                changes['modified_promos'].append({
                    'gym_name': current_promo['gym_name'],
                    'plan_type': current_promo['plan_type'],
                    'current_text': current_promo['promo_text'],
                    'previous_text': previous_promos[key]['promo_text'],
                    'current_price': current_promo['price'],
                    'previous_price': previous_promos[key]['price']
                })
                changes['summary']['modified_count'] += 1

        # Detectar promociones eliminadas
        for key, previous_promo in previous_promos.items():
            if key not in current_promos:
                changes['removed_promos'].append(previous_promo)
                changes['summary']['removed_count'] += 1

        return changes

    def _extract_promos(self, prices: List[Dict[str, Any]]) -> Dict[tuple, Dict[str, Any]]:
        """
        Extrae registros que tienen texto promocional.

        Args:
            prices: Lista de precios

        Returns:
            Diccionario de promociones indexado por (gimnasio, plan_type)
        """
        promos = {}

        for price in prices:
            if price.get('promo_text'):
                key = (price['gym_name'], price['plan_type'])

                # Si hay duplicados, tomar el más reciente
                if key not in promos or price['captured_at'] > promos[key]['captured_at']:
                    promos[key] = {
                        'gym_name': price['gym_name'],
                        'plan_type': price['plan_type'],
                        'price': price['price'],
                        'promo_text': price['promo_text'],
                        'source': price['source'],
                        'captured_at': price['captured_at']
                    }

        return promos

    def get_active_promos(self, prices: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Obtiene todas las promociones activas.

        Args:
            prices: Lista de precios actuales

        Returns:
            Lista de promociones activas
        """
        promos = self._extract_promos(prices)
        return list(promos.values())

    def classify_promo_type(self, promo_text: str) -> str:
        """
        Clasifica el tipo de promoción basándose en el texto.

        Args:
            promo_text: Texto de la promoción

        Returns:
            Tipo de promoción
        """
        text_lower = promo_text.lower()

        if '%' in text_lower or 'descuento' in text_lower:
            return 'descuento'
        elif 'gratis' in text_lower or 'regalo' in text_lower:
            return 'regalo'
        elif 'primera' in text_lower or '1er' in text_lower:
            return 'primera_vez'
        elif 'amigo' in text_lower or 'referido' in text_lower:
            return 'referido'
        else:
            return 'general'
