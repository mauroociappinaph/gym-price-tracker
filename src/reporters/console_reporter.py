"""
Reporter para output en consola.
Genera reportes formateados y legibles en la terminal.
"""
from typing import Dict, List, Any
from datetime import datetime

from ..utils.logger import LoggerMixin


class ConsoleReporter(LoggerMixin):
    """
    Genera reportes formateados para consola.
    """

    def __init__(self):
        """Inicializa el reporter."""
        self.separator = "=" * 80
        self.subseparator = "-" * 80

    def print_header(self, title: str):
        """Imprime un header formateado."""
        print(f"\n{self.separator}")
        print(f"  {title}")
        print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{self.separator}\n")

    def print_execution_summary(self, summary: Dict[str, Any]):
        """
        Imprime resumen de la ejecución.

        Args:
            summary: Diccionario con datos del resumen
        """
        self.print_header("RESUMEN DE EJECUCIÓN")

        print(f"Estado: {summary.get('status', 'UNKNOWN')}")
        print(f"Gimnasios procesados: {summary.get('gyms_processed', 0)}")
        print(f"Precios capturados: {summary.get('prices_captured', 0)}")
        print(f"Cambios detectados: {summary.get('changes_detected', 0)}")

        if summary.get('errors'):
            print(f"\n⚠️  Errores: {summary['errors']}")

        print()

    def print_price_changes(self, changes: Dict[str, Any]):
        """
        Imprime análisis de cambios de precios.

        Args:
            changes: Resultado de PriceAnalyzer.analyze_changes()
        """
        print(f"\n{self.subseparator}")
        print("ANÁLISIS DE CAMBIOS DE PRECIOS")
        print(f"{self.subseparator}\n")

        summary = changes['summary']
        print(f"Total de cambios: {summary['total_changes']}")
        print(f"Cambios significativos (>{summary.get('threshold', 5)}%): {summary['significant_changes']}")
        print()

        # Aumentos
        if changes['increases']:
            print(f"📈 AUMENTOS ({len(changes['increases'])}):")
            for change in changes['increases']:
                self._print_price_change(change, "↑")
            print()

        # Bajas
        if changes['decreases']:
            print(f"📉 BAJAS ({len(changes['decreases'])}):")
            for change in changes['decreases']:
                self._print_price_change(change, "↓")
            print()

        # Planes nuevos
        if changes['new_plans']:
            print(f"✨ PLANES NUEVOS ({len(changes['new_plans'])}):")
            for plan in changes['new_plans']:
                print(f"  • {plan['gym_name']} - {plan['plan_type']}: ${plan['price']:,.2f}")
            print()

        # Planes removidos
        if changes['removed_plans']:
            print(f"❌ PLANES REMOVIDOS ({len(changes['removed_plans'])}):")
            for plan in changes['removed_plans']:
                print(f"  • {plan['gym_name']} - {plan['plan_type']} (era ${plan['previous_price']:,.2f})")
            print()

    def _print_price_change(self, change: Dict[str, Any], arrow: str):
        """Imprime un cambio de precio individual."""
        gym = change['gym_name']
        plan = change['plan_type']
        current = change['current_price']
        previous = change['previous_price']
        diff = change['price_difference']
        pct = change['change_percentage']

        significant = "⚠️ " if change['is_significant'] else ""

        print(f"  {significant}{arrow} {gym} - {plan}")
        print(f"     ${previous:,.2f} → ${current:,.2f} ({diff:+,.2f} | {pct:+.1f}%)")

    def print_promo_changes(self, promo_changes: Dict[str, Any]):
        """
        Imprime cambios en promociones.

        Args:
            promo_changes: Resultado de PromoDetector.detect_promo_changes()
        """
        print(f"\n{self.subseparator}")
        print("ANÁLISIS DE PROMOCIONES")
        print(f"{self.subseparator}\n")

        summary = promo_changes['summary']
        print(f"Promociones activas: {summary['total_current_promos']}")
        print(f"Nuevas: {summary['new_count']} | Eliminadas: {summary['removed_count']} | Modificadas: {summary['modified_count']}")
        print()

        # Nuevas promociones
        if promo_changes['new_promos']:
            print(f"🎉 NUEVAS PROMOCIONES ({len(promo_changes['new_promos'])}):")
            for promo in promo_changes['new_promos']:
                print(f"  • {promo['gym_name']} - {promo['plan_type']}")
                print(f"    💰 ${promo['price']:,.2f}")
                print(f"    📢 {promo['promo_text']}")
            print()

        # Promociones eliminadas
        if promo_changes['removed_promos']:
            print(f"🚫 PROMOCIONES ELIMINADAS ({len(promo_changes['removed_promos'])}):")
            for promo in promo_changes['removed_promos']:
                print(f"  • {promo['gym_name']} - {promo['plan_type']}")
                print(f"    📢 {promo['promo_text']}")
            print()

        # Promociones modificadas
        if promo_changes['modified_promos']:
            print(f"✏️  PROMOCIONES MODIFICADAS ({len(promo_changes['modified_promos'])}):")
            for promo in promo_changes['modified_promos']:
                print(f"  • {promo['gym_name']} - {promo['plan_type']}")
                print(f"    Antes: {promo['previous_text']}")
                print(f"    Ahora: {promo['current_text']}")
            print()

    def print_current_prices(self, prices: List[Dict[str, Any]]):
        """
        Imprime tabla de precios actuales.

        Args:
            prices: Lista de precios actuales
        """
        print(f"\n{self.subseparator}")
        print("PRECIOS ACTUALES")
        print(f"{self.subseparator}\n")

        # Agrupar por gimnasio
        by_gym = {}
        for price in prices:
            gym = price['gym_name']
            if gym not in by_gym:
                by_gym[gym] = []
            by_gym[gym].append(price)

        for gym, gym_prices in sorted(by_gym.items()):
            print(f"\n🏋️  {gym}")
            for price in sorted(gym_prices, key=lambda x: x['plan_type']):
                promo_indicator = "🎁" if price.get('promo_text') else "  "
                print(f"  {promo_indicator} {price['plan_type']:15} ${price['price']:>10,.2f}  ({price['source']})")
                if price.get('promo_text'):
                    print(f"     └─ {price['promo_text']}")

        print()

    def print_footer(self, status: str):
        """
        Imprime footer con estado final.

        Args:
            status: Estado final (OK, WARNING, ERROR)
        """
        print(f"\n{self.separator}")

        status_icons = {
            'OK': '✅',
            'WARNING': '⚠️',
            'ERROR': '❌'
        }

        icon = status_icons.get(status, '❓')
        print(f"  {icon} Estado final: {status}")
        print(f"{self.separator}\n")
