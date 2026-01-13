"""
Script principal de scraping de precios de gimnasios.
Ejecuta el proceso completo de extracción, análisis y reporte.
"""
import sys
from pathlib import Path
from datetime import datetime

# Agregar src al path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.utils.logger import setup_logger
from src.utils.config import Config
from src.scrapers import WebScraper, InstagramSeleniumScraper
from src.database.repository import GymPriceRepository
from src.analyzers.price_analyzer import PriceAnalyzer
from src.analyzers.promo_detector import PromoDetector
from src.reporters.console_reporter import ConsoleReporter
from src.reporters.file_reporter import FileReporter


def main():
    """
    Función principal del script.
    """
    # Inicializar configuración
    config = Config()

    # Configurar logger
    logger = setup_logger(
        log_dir=str(config.logs_dir),
        debug_mode=config.debug_mode
    )

    logger.info("=" * 80)
    logger.info("Iniciando Gym Price Tracker")
    logger.info("=" * 80)

    # Validar configuración
    if not config.validate():
        logger.error("Configuración inválida. Abortando ejecución.")
        return 'ERROR'

    # Inicializar componentes
    repository = GymPriceRepository()
    price_analyzer = PriceAnalyzer(threshold_percentage=5.0)
    promo_detector = PromoDetector()
    console_reporter = ConsoleReporter()
    file_reporter = FileReporter()

    # Variables de tracking
    gyms_processed = 0
    prices_captured = 0
    errors = []
    all_current_prices = []

    try:
        # Fase 1: Scraping
        logger.info(f"Procesando {len(config.gyms)} gimnasios configurados")

        for gym_config in config.gyms:
            gym_name = gym_config.get('name', 'Unknown')

            try:
                logger.info(f"Procesando: {gym_name}")

                # Seleccionar scraper según tipo
                scraper_type = gym_config.get('scraper_type', 'web')

                if scraper_type == 'instagram':
                    scraper = InstagramSeleniumScraper(gym_config)
                else:
                    scraper = WebScraper(gym_config)

                # Ejecutar scraping
                prices = scraper.scrape()

                if prices:
                    # Guardar en base de datos
                    saved_count = repository.save_price_records(prices)
                    prices_captured += saved_count
                    all_current_prices.extend(prices)

                    logger.info(f"✓ {gym_name}: {saved_count} precios capturados")
                else:
                    logger.warning(f"⚠ {gym_name}: No se capturaron precios")

                gyms_processed += 1

                # Delay entre gimnasios
                scraper.wait_between_requests()

            except Exception as e:
                error_msg = f"Error procesando {gym_name}: {str(e)}"
                logger.error(error_msg)
                errors.append(error_msg)

        # Fase 2: Análisis
        logger.info("\nIniciando análisis de cambios...")

        # Obtener precios de la última ejecución (7 días atrás)
        previous_prices = repository.get_latest_prices(days_ago=7)

        if previous_prices:
            logger.info(f"Comparando con {len(previous_prices)} precios de la ejecución anterior")

            # Analizar cambios de precios
            price_changes = price_analyzer.analyze_changes(all_current_prices, previous_prices)

            # Analizar cambios de promociones
            promo_changes = promo_detector.detect_promo_changes(all_current_prices, previous_prices)

            changes_detected = price_changes['summary']['total_changes']
        else:
            logger.info("Primera ejecución: no hay datos previos para comparar")
            price_changes = {
                'increases': [],
                'decreases': [],
                'new_plans': [],
                'removed_plans': [],
                'unchanged': [],
                'summary': {
                    'total_changes': 0,
                    'significant_changes': 0,
                    'total_current': len(all_current_prices),
                    'total_previous': 0
                }
            }
            promo_changes = {
                'new_promos': promo_detector.get_active_promos(all_current_prices),
                'removed_promos': [],
                'modified_promos': [],
                'summary': {
                    'total_current_promos': len(promo_detector.get_active_promos(all_current_prices)),
                    'total_previous_promos': 0,
                    'new_count': 0,
                    'removed_count': 0,
                    'modified_count': 0
                }
            }
            changes_detected = 0

        # Fase 3: Reportes
        logger.info("\nGenerando reportes...")

        # Reporte en consola
        execution_summary = {
            'status': 'OK' if not errors else ('WARNING' if gyms_processed > 0 else 'ERROR'),
            'gyms_processed': gyms_processed,
            'prices_captured': prices_captured,
            'changes_detected': changes_detected,
            'errors': '; '.join(errors) if errors else None
        }

        console_reporter.print_execution_summary(execution_summary)

        if all_current_prices:
            console_reporter.print_current_prices(all_current_prices)

        if previous_prices:
            console_reporter.print_price_changes(price_changes)
            console_reporter.print_promo_changes(promo_changes)

        # Exportar a archivos
        file_reporter.save_prices_csv(all_current_prices)

        if previous_prices:
            file_reporter.save_analysis_json(
                all_current_prices,
                price_changes,
                promo_changes
            )

        # Limpiar reportes antiguos
        file_reporter.cleanup_old_reports(days=30)

        # Registrar ejecución
        status = execution_summary['status']
        repository.log_execution(
            status=status,
            gyms_processed=gyms_processed,
            changes_detected=changes_detected,
            errors=execution_summary['errors']
        )

        console_reporter.print_footer(status)

        logger.info("Ejecución completada exitosamente")

        return status

    except Exception as e:
        logger.error(f"Error fatal en ejecución: {str(e)}", exc_info=True)

        # Registrar ejecución fallida
        repository.log_execution(
            status='ERROR',
            gyms_processed=gyms_processed,
            changes_detected=0,
            errors=str(e)
        )

        console_reporter.print_footer('ERROR')

        return 'ERROR'


if __name__ == '__main__':
    exit_status = main()

    # Código de salida
    exit_codes = {
        'OK': 0,
        'WARNING': 1,
        'ERROR': 2
    }

    sys.exit(exit_codes.get(exit_status, 2))
