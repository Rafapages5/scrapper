"""
Bank-specific scraper implementation for Mexican banks
"""
import json
import logging
import time
from typing import List, Dict, Optional, Any
from pathlib import Path
from bs4 import BeautifulSoup

from base_scraper import BaseScraper
from utils import (
    limpiar_porcentaje,
    limpiar_monto,
    limpiar_numero,
    limpiar_plazo,
    normalizar_texto,
    extraer_beneficios,
    extraer_requisitos,
    limpiar_url,
    extraer_texto_seguro,
    detectar_comisiones,
    convertir_a_entero
)
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.schemas import crear_producto_desde_tipo

logger = logging.getLogger(__name__)


class BancoScraper(BaseScraper):
    """Scraper for Mexican banking products"""

    def __init__(self, banco: str, headless: bool = True):
        """Initialize bank scraper"""
        super().__init__(headless)
        self.banco = banco

        # Load URLs and selectors
        config_dir = Path(__file__).parent.parent / 'config'

        with open(config_dir / 'urls.json', 'r', encoding='utf-8') as f:
            self.urls_config = json.load(f)

        with open(config_dir / 'selectors.json', 'r', encoding='utf-8') as f:
            self.selectors_config = json.load(f)

        # Get bank-specific configuration
        self.banco_urls = self.urls_config.get(banco, {})
        self.banco_selectors = self.selectors_config.get(banco, self.selectors_config.get('generic', {}))

    def scrape_productos(self, tipo_producto: str) -> List[Dict[str, Any]]:
        """
        Scrape products of a specific type from the bank

        Args:
            tipo_producto: 'tarjeta_credito', 'cuenta_ahorro', 'credito_hipotecario', 'inversion'

        Returns:
            List of product dictionaries
        """
        productos = []

        # Get URL for product type
        url = self.banco_urls.get('productos', {}).get(tipo_producto)
        if not url:
            logger.warning(f"No URL configured for {self.banco} - {tipo_producto}")
            return productos

        # Navigate to page
        logger.info(f"Scraping {tipo_producto} from {self.banco}: {url}")
        if not self.get_page(url):
            logger.error(f"Failed to load page: {url}")
            return productos

        # Wait for page to load
        time.sleep(3)

        # Scroll to load dynamic content
        self.scroll_to_bottom()

        # Get page content
        soup = self.get_soup()

        # Get selectors for this product type
        selectors = self.banco_selectors.get(tipo_producto, {})

        # Find product containers
        container_selector = selectors.get('container', '.product-item')
        containers = soup.select(container_selector)

        if not containers:
            logger.warning(f"No product containers found with selector: {container_selector}")
            # Try generic selector
            containers = soup.select('.product-item, .card, .producto, [class*="product"]')

        logger.info(f"Found {len(containers)} product containers")

        # Extract data from each container
        for i, container in enumerate(containers):
            try:
                producto_data = self._extraer_datos_producto(
                    container,
                    tipo_producto,
                    selectors,
                    url
                )

                if producto_data:
                    productos.append(producto_data)
                    logger.info(f"Extracted product {i+1}: {producto_data.get('nombre', 'Unknown')}")

            except Exception as e:
                logger.error(f"Error extracting product {i+1}: {e}")

        return productos

    def _extraer_datos_producto(
        self,
        container: BeautifulSoup,
        tipo_producto: str,
        selectors: Dict[str, str],
        base_url: str
    ) -> Optional[Dict[str, Any]]:
        """Extract data from a product container"""

        # Base data
        data = {
            'banco': self.banco,
            'tipo_producto': tipo_producto,
        }

        # Extract name (required)
        nombre = self._extraer_campo(container, selectors.get('nombre', 'h1, h2, h3'))
        if not nombre:
            logger.warning("Product name not found, skipping")
            return None

        data['nombre'] = nombre

        # Extract description
        descripcion = self._extraer_campo(container, selectors.get('descripcion', '.descripcion, .description, p'))
        data['descripcion'] = descripcion

        # Extract URL
        url_element = container.select_one('a')
        if url_element and url_element.has_attr('href'):
            data['url'] = limpiar_url(url_element['href'], base_url)

        # Extract type-specific data
        if tipo_producto == 'tarjeta_credito':
            data.update(self._extraer_datos_tarjeta(container, selectors))
        elif tipo_producto == 'cuenta_ahorro':
            data.update(self._extraer_datos_cuenta(container, selectors))
        elif tipo_producto == 'credito_hipotecario':
            data.update(self._extraer_datos_hipotecario(container, selectors))
        elif tipo_producto == 'inversion':
            data.update(self._extraer_datos_inversion(container, selectors))

        return data

    def _extraer_campo(self, container: BeautifulSoup, selector: str) -> Optional[str]:
        """Extract a field using selector"""
        element = container.select_one(selector)
        if element:
            return normalizar_texto(element.get_text())
        return None

    def _extraer_datos_tarjeta(
        self,
        container: BeautifulSoup,
        selectors: Dict[str, str]
    ) -> Dict[str, Any]:
        """Extract credit card specific data"""
        data = {}

        # Interest rate
        tasa_text = self._extraer_campo(container, selectors.get('tasa', '[class*="tasa"]'))
        if tasa_text:
            data['tasa_interes_anual'] = limpiar_porcentaje(tasa_text)

        # Annual fee
        anualidad_text = self._extraer_campo(container, selectors.get('anualidad', '[class*="anualidad"]'))
        if anualidad_text:
            data['anualidad'] = limpiar_monto(anualidad_text)

        # CAT
        cat_text = self._extraer_campo(container, selectors.get('cat', '[class*="cat"]'))
        if cat_text:
            data['cat_promedio'] = limpiar_porcentaje(cat_text)

        # Benefits
        beneficios_selector = selectors.get('beneficios', '[class*="beneficio"] li, [class*="ventaja"] li')
        beneficios_elements = container.select(beneficios_selector)
        if beneficios_elements:
            data['beneficios'] = [normalizar_texto(el.get_text()) for el in beneficios_elements]

        # Requirements
        requisitos_selector = selectors.get('requisitos', '[class*="requisito"] li')
        requisitos_elements = container.select(requisitos_selector)
        if requisitos_elements:
            data['requisitos'] = [normalizar_texto(el.get_text()) for el in requisitos_elements]

        # Commissions
        comisiones_text = self._extraer_campo(container, selectors.get('comisiones', '[class*="comision"]'))
        if comisiones_text:
            data['comisiones'] = detectar_comisiones(comisiones_text)

        return data

    def _extraer_datos_cuenta(
        self,
        container: BeautifulSoup,
        selectors: Dict[str, str]
    ) -> Dict[str, Any]:
        """Extract savings account specific data"""
        data = {}

        # Interest rate
        tasa_text = self._extraer_campo(container, selectors.get('tasa', '[class*="tasa"]'))
        if tasa_text:
            data['tasa_interes_anual'] = limpiar_porcentaje(tasa_text)

        # GAT
        gat_text = self._extraer_campo(container, selectors.get('gat', '[class*="gat"]'))
        if gat_text:
            data['gat_nominal'] = limpiar_porcentaje(gat_text)

        # Minimum balance
        saldo_text = self._extraer_campo(container, selectors.get('saldo_minimo', '[class*="saldo"]'))
        if saldo_text:
            data['saldo_minimo'] = limpiar_monto(saldo_text)

        # Commissions
        comision_text = self._extraer_campo(container, selectors.get('comisiones', '[class*="comision"]'))
        if comision_text:
            data['comision_mensual'] = limpiar_monto(comision_text)

        # Free withdrawals
        retiros_text = self._extraer_campo(container, selectors.get('retiros', '[class*="retiro"]'))
        if retiros_text:
            data['retiros_gratis_cajero'] = convertir_a_entero(limpiar_numero(retiros_text))

        return data

    def _extraer_datos_hipotecario(
        self,
        container: BeautifulSoup,
        selectors: Dict[str, str]
    ) -> Dict[str, Any]:
        """Extract mortgage specific data"""
        data = {}

        # Interest rate
        tasa_text = self._extraer_campo(container, selectors.get('tasa', '[class*="tasa"]'))
        if tasa_text:
            data['tasa_interes_anual'] = limpiar_porcentaje(tasa_text)

        # CAT
        cat_text = self._extraer_campo(container, selectors.get('cat', '[class*="cat"]'))
        if cat_text:
            data['cat_promedio'] = limpiar_porcentaje(cat_text)

        # Term
        plazo_text = self._extraer_campo(container, selectors.get('plazo', '[class*="plazo"]'))
        if plazo_text:
            data['plazo_maximo_meses'] = limpiar_plazo(plazo_text)

        # Amount
        monto_text = self._extraer_campo(container, selectors.get('monto', '[class*="monto"]'))
        if monto_text:
            data['monto_maximo'] = limpiar_monto(monto_text)

        # Down payment
        enganche_text = self._extraer_campo(container, selectors.get('enganche', '[class*="enganche"]'))
        if enganche_text:
            data['enganche_minimo'] = limpiar_porcentaje(enganche_text)

        return data

    def _extraer_datos_inversion(
        self,
        container: BeautifulSoup,
        selectors: Dict[str, str]
    ) -> Dict[str, Any]:
        """Extract investment specific data"""
        data = {}

        # Return rate
        rendimiento_text = self._extraer_campo(container, selectors.get('rendimiento', '[class*="rendimiento"]'))
        if rendimiento_text:
            data['rendimiento_anual'] = limpiar_porcentaje(rendimiento_text)

        # GAT
        gat_text = self._extraer_campo(container, selectors.get('gat', '[class*="gat"]'))
        if gat_text:
            data['gat_nominal'] = limpiar_porcentaje(gat_text)

        # Term
        plazo_text = self._extraer_campo(container, selectors.get('plazo', '[class*="plazo"]'))
        if plazo_text:
            data['plazo_dias'] = convertir_a_entero(limpiar_numero(plazo_text))

        # Minimum investment
        minimo_text = self._extraer_campo(container, selectors.get('monto_minimo', '[class*="minimo"]'))
        if minimo_text:
            data['inversion_minima'] = limpiar_monto(minimo_text)

        return data

    def scrape_all_productos(self) -> Dict[str, List[Dict[str, Any]]]:
        """Scrape all product types from the bank"""
        all_productos = {}

        tipos = ['tarjeta_credito', 'cuenta_ahorro', 'credito_hipotecario', 'inversion']

        for tipo in tipos:
            logger.info(f"Scraping {tipo}...")
            productos = self.scrape_productos(tipo)
            all_productos[tipo] = productos
            logger.info(f"Scraped {len(productos)} {tipo} products")

            # Delay between different product types
            time.sleep(3)

        return all_productos


def scrape_banco_completo(banco: str, headless: bool = True) -> Dict[str, List[Dict[str, Any]]]:
    """
    Convenience function to scrape all products from a bank

    Args:
        banco: Bank name (e.g., 'BBVA', 'Santander')
        headless: Run browser in headless mode

    Returns:
        Dictionary with all scraped products by type
    """
    with BancoScraper(banco, headless) as scraper:
        return scraper.scrape_all_productos()
