"""
Main script for banking products scraper with usage examples
"""
import logging
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from scrapers.banco_scraper import BancoScraper, scrape_banco_completo
from models.database import DatabaseManager
from exports.exporter import DataExporter
from exports.comparador import ComparadorProductos
from config.settings import BANCOS_SOPORTADOS, TIPOS_PRODUCTOS

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/scraper.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def ejemplo_1_scrape_banco_completo():
    """Example 1: Scrape all products from a single bank"""
    logger.info("=== Example 1: Scraping all products from BBVA ===")

    banco = 'BBVA'

    with BancoScraper(banco, headless=True) as scraper:
        productos = scraper.scrape_all_productos()

        # Display results
        for tipo, lista_productos in productos.items():
            logger.info(f"Found {len(lista_productos)} {tipo} products")

        return productos


def ejemplo_2_scrape_tipo_especifico():
    """Example 2: Scrape specific product type from a bank"""
    logger.info("=== Example 2: Scraping credit cards from Santander ===")

    banco = 'Santander'
    tipo = 'tarjeta_credito'

    with BancoScraper(banco, headless=True) as scraper:
        productos = scraper.scrape_productos(tipo)

        logger.info(f"Found {len(productos)} credit cards")

        # Display first product details
        if productos:
            primer_producto = productos[0]
            logger.info(f"First product: {primer_producto.get('nombre')}")
            logger.info(f"Interest rate: {primer_producto.get('tasa_interes_anual')}%")
            logger.info(f"Annual fee: ${primer_producto.get('anualidad')}")

        return productos


def ejemplo_3_guardar_en_base_datos():
    """Example 3: Scrape and save to database"""
    logger.info("=== Example 3: Scraping and saving to database ===")

    banco = 'BBVA'
    db = DatabaseManager()

    with BancoScraper(banco, headless=True) as scraper:
        # Scrape savings accounts
        productos = scraper.scrape_productos('cuenta_ahorro')

        # Save to database
        count = db.guardar_productos_bulk(productos)
        logger.info(f"Saved {count} products to database")

        # Query from database
        productos_db = db.obtener_productos(banco=banco, tipo_producto='cuenta_ahorro')
        logger.info(f"Retrieved {len(productos_db)} products from database")

        return productos_db


def ejemplo_4_exportar_datos():
    """Example 4: Scrape and export to multiple formats"""
    logger.info("=== Example 4: Scraping and exporting data ===")

    banco = 'Banorte'
    tipo = 'tarjeta_credito'

    with BancoScraper(banco, headless=True) as scraper:
        productos = scraper.scrape_productos(tipo)

        # Export to all formats
        exporter = DataExporter()
        archivos = exporter.exportar_todos_formatos(productos, banco, tipo)

        for formato, ruta in archivos.items():
            logger.info(f"Exported to {formato}: {ruta}")

        return archivos


def ejemplo_5_comparar_productos():
    """Example 5: Compare products across banks"""
    logger.info("=== Example 5: Comparing credit cards across banks ===")

    todos_productos = []
    bancos_comparar = ['BBVA', 'Santander', 'Banorte']

    # Scrape from multiple banks
    for banco in bancos_comparar:
        try:
            with BancoScraper(banco, headless=True) as scraper:
                productos = scraper.scrape_productos('tarjeta_credito')
                todos_productos.extend(productos)
                logger.info(f"Scraped {len(productos)} products from {banco}")
        except Exception as e:
            logger.error(f"Error scraping {banco}: {e}")

    # Compare products
    comparador = ComparadorProductos()

    # Find products with lowest interest rate
    productos_ordenados = comparador.comparar_productos(
        todos_productos,
        campo_comparacion='tasa_interes_anual',
        orden='asc'
    )

    logger.info("\nTop 5 credit cards with lowest interest rates:")
    for i, row in productos_ordenados.head(5).iterrows():
        logger.info(f"{row['banco']} - {row['nombre']}: {row['tasa_interes_anual']}%")

    # Compare by bank (average rates)
    comparacion_banco = comparador.comparar_por_banco(
        todos_productos,
        campo_agregacion='tasa_interes_anual',
        funcion='mean'
    )

    logger.info("\nAverage interest rates by bank:")
    logger.info(comparacion_banco.to_string())

    return productos_ordenados


def ejemplo_6_detectar_cambios():
    """Example 6: Detect changes in products over time"""
    logger.info("=== Example 6: Detecting changes in products ===")

    banco = 'BBVA'
    tipo = 'cuenta_ahorro'

    with BancoScraper(banco, headless=True) as scraper:
        productos_actuales = scraper.scrape_productos(tipo)

    # Detect and report changes
    comparador = ComparadorProductos()
    cambios, reporte = comparador.detectar_y_reportar_cambios(
        productos_actuales,
        banco,
        tipo
    )

    if cambios:
        logger.info(f"Detected {len(cambios)} changes")
        logger.info(f"Report saved to: {reporte}")

        # Display changes
        for cambio in cambios[:5]:  # Show first 5 changes
            logger.info(f"Change: {cambio}")
    else:
        logger.info("No changes detected (or no previous data)")

    return cambios


def ejemplo_7_exportar_comparativa():
    """Example 7: Export comparative analysis"""
    logger.info("=== Example 7: Exporting comparative analysis ===")

    todos_productos = []
    bancos = ['BBVA', 'Santander']

    # Scrape mortgage products
    for banco in bancos:
        try:
            with BancoScraper(banco, headless=True) as scraper:
                productos = scraper.scrape_productos('credito_hipotecario')
                todos_productos.extend(productos)
        except Exception as e:
            logger.error(f"Error scraping {banco}: {e}")

    # Export comparative analysis
    exporter = DataExporter()
    archivo = exporter.exportar_comparativa(
        todos_productos,
        'credito_hipotecario',
        campos_comparar=['banco', 'nombre', 'tasa_interes_anual', 'cat_promedio', 'enganche_minimo']
    )

    logger.info(f"Comparative analysis exported to: {archivo}")

    # Generate statistical summary
    resumen = exporter.generar_resumen_estadistico(todos_productos, 'credito_hipotecario')
    logger.info(f"Statistical summary: {resumen}")

    return archivo


def ejemplo_8_multiples_bancos():
    """Example 8: Scrape multiple banks and export by bank"""
    logger.info("=== Example 8: Scraping multiple banks ===")

    datos_por_banco = {}

    for banco in ['BBVA', 'Santander', 'Banorte']:
        try:
            logger.info(f"Scraping {banco}...")
            with BancoScraper(banco, headless=True) as scraper:
                # Scrape only credit cards for this example
                productos = scraper.scrape_productos('tarjeta_credito')
                datos_por_banco[banco] = productos
                logger.info(f"Scraped {len(productos)} products from {banco}")
        except Exception as e:
            logger.error(f"Error scraping {banco}: {e}")
            datos_por_banco[banco] = []

    # Export all to single Excel file with multiple sheets
    exporter = DataExporter()
    archivo = exporter.exportar_por_banco(datos_por_banco, formato='excel')

    logger.info(f"Multi-bank data exported to: {archivo}")

    return datos_por_banco


def ejemplo_9_caso_real_completo():
    """Example 9: Complete real-world use case"""
    logger.info("=== Example 9: Complete real-world workflow ===")

    banco = 'BBVA'
    tipo = 'inversion'

    # Initialize components
    db = DatabaseManager()
    exporter = DataExporter()
    comparador = ComparadorProductos()

    # 1. Scrape data
    logger.info("Step 1: Scraping data...")
    with BancoScraper(banco, headless=True) as scraper:
        productos = scraper.scrape_productos(tipo)

    logger.info(f"Scraped {len(productos)} products")

    if not productos:
        logger.warning("No products found")
        return

    # 2. Save to database
    logger.info("Step 2: Saving to database...")
    count = db.guardar_productos_bulk(productos)
    logger.info(f"Saved {count} products")

    # 3. Detect changes
    logger.info("Step 3: Detecting changes...")
    cambios, reporte_cambios = comparador.detectar_y_reportar_cambios(
        productos, banco, tipo
    )

    if cambios:
        logger.info(f"Detected {len(cambios)} changes. Report: {reporte_cambios}")

    # 4. Export data
    logger.info("Step 4: Exporting data...")
    archivos = exporter.exportar_todos_formatos(productos, banco, tipo)

    for formato, ruta in archivos.items():
        logger.info(f"Exported {formato}: {ruta}")

    # 5. Generate summary
    logger.info("Step 5: Generating summary...")
    resumen = exporter.generar_resumen_estadistico(productos, tipo)
    logger.info(f"Summary: {resumen}")

    logger.info("Workflow completed successfully!")

    return {
        'productos': productos,
        'cambios': cambios,
        'archivos': archivos,
        'resumen': resumen
    }


def menu_interactivo():
    """Interactive menu for scraper"""
    print("\n" + "="*60)
    print("Web Scraper de Productos Financieros - Bancos Mexicanos")
    print("="*60)

    print("\nBancos soportados:")
    for i, banco in enumerate(BANCOS_SOPORTADOS, 1):
        print(f"  {i}. {banco}")

    print("\nTipos de productos:")
    for i, tipo in enumerate(TIPOS_PRODUCTOS, 1):
        print(f"  {i}. {tipo.replace('_', ' ').title()}")

    print("\nEjemplos disponibles:")
    print("  1. Scrape banco completo")
    print("  2. Scrape tipo específico")
    print("  3. Guardar en base de datos")
    print("  4. Exportar datos")
    print("  5. Comparar productos")
    print("  6. Detectar cambios")
    print("  7. Exportar comparativa")
    print("  8. Múltiples bancos")
    print("  9. Caso real completo")
    print("  0. Salir")

    try:
        opcion = int(input("\nSeleccione un ejemplo (0-9): "))

        if opcion == 1:
            ejemplo_1_scrape_banco_completo()
        elif opcion == 2:
            ejemplo_2_scrape_tipo_especifico()
        elif opcion == 3:
            ejemplo_3_guardar_en_base_datos()
        elif opcion == 4:
            ejemplo_4_exportar_datos()
        elif opcion == 5:
            ejemplo_5_comparar_productos()
        elif opcion == 6:
            ejemplo_6_detectar_cambios()
        elif opcion == 7:
            ejemplo_7_exportar_comparativa()
        elif opcion == 8:
            ejemplo_8_multiples_bancos()
        elif opcion == 9:
            ejemplo_9_caso_real_completo()
        elif opcion == 0:
            print("Saliendo...")
            sys.exit(0)
        else:
            print("Opción no válida")

    except ValueError:
        print("Por favor ingrese un número válido")
    except KeyboardInterrupt:
        print("\nOperación cancelada por el usuario")
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)


if __name__ == '__main__':
    # Create necessary directories
    import os
    os.makedirs('logs', exist_ok=True)
    os.makedirs('data', exist_ok=True)

    # Run interactive menu or specific example
    if len(sys.argv) > 1:
        ejemplo = sys.argv[1]
        if ejemplo == '1':
            ejemplo_1_scrape_banco_completo()
        elif ejemplo == '2':
            ejemplo_2_scrape_tipo_especifico()
        elif ejemplo == '3':
            ejemplo_3_guardar_en_base_datos()
        elif ejemplo == '4':
            ejemplo_4_exportar_datos()
        elif ejemplo == '5':
            ejemplo_5_comparar_productos()
        elif ejemplo == '6':
            ejemplo_6_detectar_cambios()
        elif ejemplo == '7':
            ejemplo_7_exportar_comparativa()
        elif ejemplo == '8':
            ejemplo_8_multiples_bancos()
        elif ejemplo == '9':
            ejemplo_9_caso_real_completo()
        else:
            print(f"Ejemplo '{ejemplo}' no encontrado")
    else:
        menu_interactivo()
