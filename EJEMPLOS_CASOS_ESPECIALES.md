# Casos Especiales - Sitios Bancarios Mexicanos

Esta guía documenta casos especiales y soluciones para situaciones comunes al scrapear sitios web de bancos mexicanos.

## 1. Manejo de Modales y Popups

### Caso: Modal de Cookies (Común en todos los bancos)

```python
from scrapers.banco_scraper import BancoScraper

with BancoScraper('BBVA', headless=False) as scraper:
    scraper.get_page('https://www.bbva.mx/personas/productos/tarjetas-de-credito.html')

    # El método get_page automáticamente intenta cerrar modales
    # Si necesitas hacerlo manualmente:
    scraper.accept_cookies()
    scraper.close_modal()
```

### Caso: Modal de Bienvenida con Video

```python
from selenium.webdriver.common.by import By
import time

with BancoScraper('Santander', headless=False) as scraper:
    scraper.get_page(url)

    # Esperar y cerrar modal de video
    try:
        video_close = scraper.wait_for_element('[data-dismiss="modal"]', timeout=5)
        if video_close:
            video_close.click()
            time.sleep(1)
    except:
        pass
```

## 2. Contenido en Carruseles

### Caso: Productos en Slider/Carousel

```python
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

with BancoScraper('Banorte', headless=False) as scraper:
    scraper.get_page(url)

    productos_totales = []

    # Método 1: Click en botón "Siguiente"
    while True:
        # Extraer productos visibles
        productos_visibles = scraper.driver.find_elements(
            By.CSS_SELECTOR,
            '.carousel-item.active .product-card'
        )

        for producto in productos_visibles:
            # Extraer datos...
            productos_totales.append(producto)

        # Intentar ir al siguiente slide
        try:
            next_button = scraper.driver.find_element(
                By.CSS_SELECTOR,
                '.carousel-control-next'
            )
            next_button.click()
            time.sleep(2)
        except:
            break  # No hay más slides

    # Método 2: Forzar mostrar todos los items
    scraper.driver.execute_script("""
        document.querySelectorAll('.carousel-item').forEach(item => {
            item.classList.add('active');
        });
    """)
```

## 3. Tabs y Contenido Oculto

### Caso: Productos Organizados en Tabs

```python
with BancoScraper('HSBC', headless=False) as scraper:
    scraper.get_page(url)

    todos_productos = []

    # Encontrar todos los tabs
    tabs = scraper.driver.find_elements(By.CSS_SELECTOR, '[role="tab"]')

    for i, tab in enumerate(tabs):
        # Click en el tab
        scraper.scroll_to_element(tab)
        tab.click()
        time.sleep(2)  # Esperar carga de contenido

        # Extraer productos del tab activo
        soup = scraper.get_soup()
        productos = soup.select('.tab-pane.active .product-item')

        for producto in productos:
            # Extraer datos...
            todos_productos.append(producto)
```

### Caso: Acordeones (Collapsibles)

```python
with BancoScraper('Banamex', headless=False) as scraper:
    scraper.get_page(url)

    # Expandir todos los acordeones
    acordeones = scraper.driver.find_elements(
        By.CSS_SELECTOR,
        '.accordion-button.collapsed'
    )

    for acordeon in acordeones:
        try:
            scraper.scroll_to_element(acordeon)
            acordeon.click()
            time.sleep(1)
        except:
            pass

    # Ahora todo el contenido está visible
    soup = scraper.get_soup()
    # Extraer datos...
```

## 4. Lazy Loading y Scroll Infinito

### Caso: Contenido que se carga al hacer scroll

```python
with BancoScraper('BancoAzteca', headless=False) as scraper:
    scraper.get_page(url)

    last_height = scraper.driver.execute_script("return document.body.scrollHeight")

    while True:
        # Scroll hacia abajo
        scraper.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(3)  # Esperar carga

        # Calcular nueva altura
        new_height = scraper.driver.execute_script("return document.body.scrollHeight")

        if new_height == last_height:
            break  # No hay más contenido

        last_height = new_height

    # Extraer todos los productos cargados
    soup = scraper.get_soup()
    productos = soup.select('.product-item')
```

## 5. Datos en PDFs

### Caso: Tabla de comisiones en PDF

```python
import pdfplumber
import requests
from io import BytesIO

def extraer_comisiones_pdf(url_pdf):
    """Extraer tabla de comisiones de PDF"""

    # Descargar PDF
    response = requests.get(url_pdf)
    pdf_file = BytesIO(response.content)

    comisiones = []

    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages:
            # Extraer tablas
            tables = page.extract_tables()

            for table in tables:
                # Procesar tabla
                headers = table[0]
                for row in table[1:]:
                    if len(row) >= 2:
                        comision = {
                            'concepto': row[0],
                            'monto': limpiar_monto(row[1])
                        }
                        comisiones.append(comision)

    return comisiones

# Uso
with BancoScraper('BBVA', headless=True) as scraper:
    scraper.get_page(url)

    # Encontrar enlace a PDF
    pdf_link = scraper.driver.find_element(
        By.XPATH,
        "//a[contains(text(), 'Tabla de comisiones')]"
    )
    pdf_url = pdf_link.get_attribute('href')

    # Extraer datos del PDF
    comisiones = extraer_comisiones_pdf(pdf_url)
```

## 6. Contenido Generado por JavaScript

### Caso: Datos cargados vía AJAX/API

```python
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

with BancoScraper('Scotiabank', headless=False) as scraper:
    scraper.get_page(url)

    # Esperar a que aparezca elemento específico
    WebDriverWait(scraper.driver, 15).until(
        EC.presence_of_element_located((By.CLASS_NAME, "product-loaded"))
    )

    # Alternativamente, interceptar llamadas a API
    # (Requiere configuración avanzada con Selenium Wire)
```

### Caso: Datos en atributos data-*

```python
with BancoScraper('Inbursa', headless=True) as scraper:
    scraper.get_page(url)

    soup = scraper.get_soup()

    for producto in soup.select('.product-card'):
        # Datos en atributos data-*
        nombre = producto.get('data-product-name')
        tasa = producto.get('data-interest-rate')
        cat = producto.get('data-cat')

        producto_data = {
            'nombre': nombre,
            'tasa_interes_anual': float(tasa) if tasa else None,
            'cat_promedio': float(cat) if cat else None
        }
```

## 7. Detección de Estructura Automática

### Caso: Sitio sin selectores conocidos

```python
from scrapers.utils import normalizar_texto

def extraer_producto_generico(container):
    """Extractor genérico cuando no hay selectores específicos"""

    producto = {}

    # Buscar título (h1, h2, h3, etc.)
    for tag in ['h1', 'h2', 'h3', 'h4']:
        titulo = container.find(tag)
        if titulo:
            producto['nombre'] = normalizar_texto(titulo.get_text())
            break

    # Buscar elementos con palabras clave
    texto_completo = container.get_text().lower()

    # Buscar tasa
    import re
    tasa_match = re.search(r'tasa[:\s]+(\d+\.?\d*)%', texto_completo)
    if tasa_match:
        producto['tasa_interes_anual'] = float(tasa_match.group(1))

    # Buscar CAT
    cat_match = re.search(r'cat[:\s]+(\d+\.?\d*)%', texto_completo)
    if cat_match:
        producto['cat_promedio'] = float(cat_match.group(1))

    # Buscar anualidad
    anualidad_match = re.search(r'anualidad[:\s]+\$\s*([\d,]+)', texto_completo)
    if anualidad_match:
        from scrapers.utils import limpiar_monto
        producto['anualidad'] = limpiar_monto(anualidad_match.group(1))

    return producto
```

## 8. Comparadores de Productos en Sitios Web

### Caso: Usar comparador del propio banco

```python
with BancoScraper('Banorte', headless=False) as scraper:
    # Navegar al comparador
    scraper.get_page('https://www.banorte.com/comparador-tarjetas')

    # Seleccionar todas las tarjetas para comparar
    checkboxes = scraper.driver.find_elements(
        By.CSS_SELECTOR,
        'input[type="checkbox"][name="tarjeta"]'
    )

    for checkbox in checkboxes[:5]:  # Comparar hasta 5
        if not checkbox.is_selected():
            checkbox.click()
            time.sleep(0.5)

    # Click en comparar
    scraper.click_element('#btnComparar')
    time.sleep(3)

    # Extraer tabla comparativa
    soup = scraper.get_soup()
    tabla = soup.select_one('.comparison-table')

    # Procesar tabla...
```

## 9. Autenticación y Contenido Protegido

### Caso: Productos solo visibles después de login

```python
# ADVERTENCIA: Solo usar con autorización explícita

from selenium.webdriver.common.by import By

with BancoScraper('BancoXYZ', headless=False) as scraper:
    # Login
    scraper.get_page('https://www.banco.com/login')

    username_field = scraper.driver.find_element(By.ID, 'username')
    password_field = scraper.driver.find_element(By.ID, 'password')

    # NO almacenar credenciales en código
    # Usar variables de entorno
    import os
    username_field.send_keys(os.getenv('BANCO_USER'))
    password_field.send_keys(os.getenv('BANCO_PASS'))

    submit_btn = scraper.driver.find_element(By.ID, 'submit')
    submit_btn.click()

    time.sleep(5)

    # Navegar a productos
    scraper.get_page('https://www.banco.com/productos')

    # Extraer datos...
```

## 10. Manejo de Rate Limiting

### Caso: Banco bloquea después de muchos requests

```python
import random
from time import sleep

def scrape_con_rate_limiting(bancos, tipo_producto):
    """Scrape con delays variables para evitar detección"""

    for banco in bancos:
        try:
            with BancoScraper(banco, headless=True) as scraper:
                # Delay aleatorio entre bancos (5-15 segundos)
                sleep(random.uniform(5, 15))

                productos = scraper.scrape_productos(tipo_producto)

                # Guardar inmediatamente
                db.guardar_productos_bulk(productos)

        except Exception as e:
            logger.error(f"Error con {banco}: {e}")

            # Si hay error, esperar más tiempo
            sleep(30)
```

## 11. Captura de Screenshots para Debug

### Caso: Necesitas ver qué está scrapeando

```python
with BancoScraper('BBVA', headless=False) as scraper:
    scraper.get_page(url)

    # Tomar screenshot
    scraper.driver.save_screenshot('debug_bbva.png')

    # Screenshot de elemento específico
    element = scraper.driver.find_element(By.CLASS_NAME, 'product-card')
    element.screenshot('debug_product.png')
```

## 12. Limpieza Avanzada de Datos

### Caso: Múltiples formatos de tasa

```python
from scrapers.utils import limpiar_porcentaje

ejemplos_tasas = [
    "12.5%",
    "Tasa anual: 15.99%",
    "CAT promedio: 18.5% sin IVA",
    "15.99% + IVA",
    "Desde 12% hasta 25%",
    "12.5 (porcentaje anual)"
]

for ejemplo in ejemplos_tasas:
    tasa = limpiar_porcentaje(ejemplo)
    print(f"{ejemplo} -> {tasa}")
```

### Caso: Múltiples formatos de monto

```python
from scrapers.utils import limpiar_monto

ejemplos_montos = [
    "$1,500.00",
    "$10,000 MXN",
    "Desde $5,000 hasta $50,000",
    "1500 pesos",
    "$ 2,500.00 M.N."
]

for ejemplo in ejemplos_montos:
    monto = limpiar_monto(ejemplo)
    print(f"{ejemplo} -> {monto}")
```

## 13. Validación de Datos Extraídos

### Caso: Verificar que los datos son razonables

```python
from scrapers.utils import validar_tasa, validar_monto

def validar_producto(producto):
    """Validar que un producto tiene datos coherentes"""

    errores = []

    # Validar nombre
    if not producto.get('nombre'):
        errores.append("Nombre faltante")

    # Validar tasa
    tasa = producto.get('tasa_interes_anual')
    if tasa and not validar_tasa(tasa):
        errores.append(f"Tasa inválida: {tasa}")

    # Validar monto
    monto = producto.get('anualidad')
    if monto and not validar_monto(monto):
        errores.append(f"Monto inválido: {monto}")

    # Validar CAT vs Tasa (CAT debe ser >= Tasa)
    cat = producto.get('cat_promedio')
    if tasa and cat and cat < tasa:
        errores.append(f"CAT ({cat}) menor que tasa ({tasa})")

    return errores

# Uso
productos_validados = []
for producto in productos:
    errores = validar_producto(producto)
    if not errores:
        productos_validados.append(producto)
    else:
        logger.warning(f"Producto inválido: {producto['nombre']}, errores: {errores}")
```

## Consejos Generales

1. **Siempre usar headless=False primero** para ver qué está pasando
2. **Incrementar timeouts** si el sitio es lento
3. **Guardar HTML** de la página para análisis offline
4. **Usar try-except** para manejar variaciones en estructura
5. **Implementar logging detallado** para debug
6. **Probar con múltiples productos** del mismo banco
7. **Verificar robots.txt** antes de scrapear
8. **Respetar rate limits** con delays apropiados

## Herramientas Útiles

### Browser Developer Tools

```python
# En Chrome DevTools:
# - Inspeccionar elemento (F12)
# - Network tab para ver llamadas AJAX
# - Console para probar selectores: document.querySelector('.class')
```

### Selector Gadget

Extensión de Chrome para encontrar selectores CSS óptimos.

### Postman

Para analizar APIs que cargan datos dinámicamente.

## Recursos Adicionales

- [Selenium Documentation](https://selenium-python.readthedocs.io/)
- [BeautifulSoup Documentation](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [CSS Selectors Reference](https://www.w3schools.com/cssref/css_selectors.asp)
- [Regex101](https://regex101.com/) - Para probar expresiones regulares
