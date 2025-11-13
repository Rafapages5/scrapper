# Web Scraper de Productos Financieros - Bancos Mexicanos

Web scraper profesional en Python para extraer y analizar productos financieros de bancos mexicanos (tarjetas de crédito, cuentas de ahorro, créditos hipotecarios e inversiones).

## Características

- **Scraping robusto**: Selenium + BeautifulSoup4 para manejar contenido dinámico
- **Múltiples bancos**: Soporte para BBVA, Santander, Banamex, Banorte, HSBC, Scotiabank, y más
- **Tipos de productos**:
  - Tarjetas de crédito
  - Cuentas de ahorro
  - Créditos hipotecarios
  - Inversiones
- **Almacenamiento**: Base de datos SQLite con SQLAlchemy
- **Exportación**: JSON, CSV, Excel con análisis comparativos
- **Detección de cambios**: Monitoreo automático de modificaciones en productos
- **Limpieza de datos**: Procesamiento inteligente de tasas, montos y comisiones

## Requisitos

- Python 3.10+
- Chrome/Chromium (para Selenium)

## Instalación

### 1. Clonar el repositorio

```bash
git clone <repository-url>
cd scrapers
```

### 2. Crear entorno virtual

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

```bash
# Copiar archivo de ejemplo
cp .env.example .env

# Editar .env según sea necesario
```

## Estructura del Proyecto

```
scrapers/
├── main.py                 # Script principal con ejemplos
├── config/
│   ├── settings.py        # Configuración general
│   ├── urls.json          # URLs de bancos
│   └── selectors.json     # Selectores CSS
├── scrapers/
│   ├── base_scraper.py    # Scraper base con métodos reutilizables
│   ├── banco_scraper.py   # Scraper específico para bancos
│   └── utils.py           # Utilidades de limpieza de datos
├── models/
│   ├── database.py        # Modelos de base de datos
│   └── schemas.py         # Esquemas de datos
├── exports/
│   ├── exporter.py        # Exportación de datos
│   └── comparador.py      # Comparación y detección de cambios
├── logs/                  # Archivos de log
├── data/                  # Base de datos y exportaciones
│   ├── exports/          # Archivos exportados
│   └── historical/       # Snapshots históricos
├── requirements.txt       # Dependencias
├── .env.example          # Ejemplo de configuración
└── README.md             # Esta documentación
```

## Uso Rápido

### Menú Interactivo

```bash
python main.py
```

### Ejecutar ejemplo específico

```bash
# Ejemplo 1: Scrape banco completo
python main.py 1

# Ejemplo 5: Comparar productos
python main.py 5

# Ejemplo 9: Caso real completo
python main.py 9
```

## Ejemplos de Uso

### 1. Scraping básico de un banco

```python
from scrapers.banco_scraper import BancoScraper

# Crear scraper para BBVA
with BancoScraper('BBVA', headless=True) as scraper:
    # Scrape tarjetas de crédito
    productos = scraper.scrape_productos('tarjeta_credito')

    for producto in productos:
        print(f"{producto['nombre']}: {producto['tasa_interes_anual']}%")
```

### 2. Guardar en base de datos

```python
from scrapers.banco_scraper import BancoScraper
from models.database import DatabaseManager

db = DatabaseManager()

with BancoScraper('Santander', headless=True) as scraper:
    productos = scraper.scrape_productos('cuenta_ahorro')

    # Guardar en base de datos
    db.guardar_productos_bulk(productos)

    # Consultar de base de datos
    productos_db = db.obtener_productos(banco='Santander')
```

### 3. Exportar datos

```python
from scrapers.banco_scraper import BancoScraper
from exports.exporter import DataExporter

with BancoScraper('Banorte', headless=True) as scraper:
    productos = scraper.scrape_productos('credito_hipotecario')

exporter = DataExporter()

# Exportar a todos los formatos
archivos = exporter.exportar_todos_formatos(productos, 'Banorte', 'credito_hipotecario')
# Retorna: {'json': 'path/to/file.json', 'csv': '...', 'excel': '...'}

# O exportar solo a un formato
archivo_excel = exporter.exportar_excel(productos, 'Banorte', 'credito_hipotecario')
```

### 4. Comparar productos entre bancos

```python
from scrapers.banco_scraper import BancoScraper
from exports.comparador import ComparadorProductos

todos_productos = []

# Scrape múltiples bancos
for banco in ['BBVA', 'Santander', 'Banorte']:
    with BancoScraper(banco, headless=True) as scraper:
        productos = scraper.scrape_productos('tarjeta_credito')
        todos_productos.extend(productos)

# Comparar
comparador = ComparadorProductos()

# Ordenar por tasa de interés
productos_ordenados = comparador.comparar_productos(
    todos_productos,
    campo_comparacion='tasa_interes_anual',
    orden='asc'
)

print("Mejores tarjetas (menor tasa):")
print(productos_ordenados.head(5))

# Comparar por banco (promedio)
comparacion_banco = comparador.comparar_por_banco(
    todos_productos,
    campo_agregacion='tasa_interes_anual',
    funcion='mean'
)
print(comparacion_banco)
```

### 5. Detectar cambios en productos

```python
from scrapers.banco_scraper import BancoScraper
from exports.comparador import ComparadorProductos

banco = 'BBVA'
tipo = 'cuenta_ahorro'

with BancoScraper(banco, headless=True) as scraper:
    productos_actuales = scraper.scrape_productos(tipo)

comparador = ComparadorProductos()

# Detectar cambios vs scraping anterior
cambios, reporte = comparador.detectar_y_reportar_cambios(
    productos_actuales,
    banco,
    tipo
)

if cambios:
    print(f"Se detectaron {len(cambios)} cambios")
    print(f"Reporte guardado en: {reporte}")

    for cambio in cambios:
        if cambio['tipo_cambio'] == 'modificado':
            print(f"{cambio['producto']}: {cambio['campo']} cambió de "
                  f"{cambio['valor_anterior']} a {cambio['valor_actual']}")
```

### 6. Exportar análisis comparativo

```python
from scrapers.banco_scraper import BancoScraper
from exports.exporter import DataExporter

todos_productos = []

for banco in ['BBVA', 'Santander']:
    with BancoScraper(banco, headless=True) as scraper:
        productos = scraper.scrape_productos('inversion')
        todos_productos.extend(productos)

exporter = DataExporter()

# Exportar comparativa
archivo = exporter.exportar_comparativa(
    todos_productos,
    'inversion',
    campos_comparar=['banco', 'nombre', 'rendimiento_anual', 'plazo_dias', 'inversion_minima']
)

# Generar resumen estadístico
resumen = exporter.generar_resumen_estadistico(todos_productos, 'inversion')
print(resumen)
```

## Manejo de Casos Comunes en Sitios Bancarios

### 1. Modales y Popups

El scraper maneja automáticamente:
- Ventanas modales de bienvenida
- Avisos de cookies
- Popups de suscripción

```python
# Configurado en base_scraper.py
def close_modal(self):
    """Cierra modales automáticamente"""
    # Intenta múltiples selectores comunes

def accept_cookies(self):
    """Acepta cookies automáticamente"""
    # Intenta múltiples selectores comunes
```

### 2. Contenido Dinámico (Carruseles, Tabs)

```python
# Carruseles - scroll automático
scraper.scroll_to_bottom(pause_time=1.0)

# Tabs - extracción de todos los tabs
tab_contents = scraper.handle_tabs()
```

### 3. Contenido Lazy-Loading

```python
# Scroll progresivo para cargar contenido
with BancoScraper('BBVA', headless=False) as scraper:
    scraper.get_page(url)
    scraper.scroll_to_bottom(pause_time=2.0)  # Espera 2s entre scrolls
    productos = scraper.scrape_productos('tarjeta_credito')
```

### 4. Limpieza de Datos

El módulo `utils.py` proporciona funciones especializadas:

```python
from scrapers.utils import (
    limpiar_porcentaje,
    limpiar_monto,
    limpiar_plazo
)

# Tasas de interés
limpiar_porcentaje("12.5%")  # -> 12.5
limpiar_porcentaje("CAT: 18.5%")  # -> 18.5

# Montos en MXN
limpiar_monto("$1,500.00")  # -> 1500.0
limpiar_monto("Desde $10,000 MXN")  # -> 10000.0

# Plazos
limpiar_plazo("12 meses")  # -> 12
limpiar_plazo("2 años")  # -> 24
limpiar_plazo("180 días")  # -> 6
```

## Configuración Avanzada

### Personalizar URLs y Selectores

#### URLs (`config/urls.json`)

```json
{
  "NuevoBanco": {
    "base_url": "https://www.nuevobanco.com.mx",
    "productos": {
      "tarjeta_credito": "https://www.nuevobanco.com.mx/tarjetas",
      "cuenta_ahorro": "https://www.nuevobanco.com.mx/cuentas"
    }
  }
}
```

#### Selectores CSS (`config/selectors.json`)

```json
{
  "NuevoBanco": {
    "tarjeta_credito": {
      "container": ".card-product",
      "nombre": "h3.card-name",
      "tasa": ".interest-rate",
      "anualidad": ".annual-fee",
      "beneficios": ".benefits li"
    }
  }
}
```

### Configuración de Selenium

En `config/settings.py`:

```python
SELENIUM_OPTIONS = {
    'headless': True,           # Modo headless
    'disable_gpu': True,        # Desactivar GPU
    'window_size': '1920,1080', # Tamaño de ventana
    # Agregar más opciones según necesidad
}
```

## Base de Datos

### Esquema

La base de datos SQLite almacena:

- **productos_financieros**: Productos scraped
- **historial_cambios**: Registro de cambios detectados

### Consultas comunes

```python
from models.database import DatabaseManager

db = DatabaseManager()

# Obtener todos los productos de un banco
productos = db.obtener_productos(banco='BBVA')

# Obtener productos por tipo
tarjetas = db.obtener_productos(tipo_producto='tarjeta_credito')

# Obtener productos recientes (últimos N días)
recientes = db.obtener_ultimos_productos(dias=7)

# Limpiar datos antiguos
db.limpiar_datos_antiguos(dias=90)
```

## Logging

Los logs se guardan en `logs/scraper.log` con el siguiente formato:

```
2025-01-15 10:30:45 - banco_scraper - INFO - Scraping tarjeta_credito from BBVA
2025-01-15 10:30:48 - banco_scraper - INFO - Found 15 product containers
2025-01-15 10:30:52 - banco_scraper - INFO - Extracted product 1: BBVA Infinite
```

Niveles de log configurables en `.env`:

```
LOG_LEVEL=DEBUG  # DEBUG, INFO, WARNING, ERROR, CRITICAL
```

## Manejo de Errores

### Reintentos automáticos

```python
# Configurado en settings.py
MAX_RETRIES = 3
DELAY_BETWEEN_REQUESTS = 2  # segundos
```

### Manejo de excepciones

```python
from scrapers.banco_scraper import BancoScraper

try:
    with BancoScraper('BBVA', headless=True) as scraper:
        productos = scraper.scrape_productos('tarjeta_credito')
except Exception as e:
    logger.error(f"Error scraping: {e}")
    # Manejar error apropiadamente
```

## Mejores Prácticas

1. **Usar modo headless en producción**
   ```python
   with BancoScraper('BBVA', headless=True) as scraper:
       # ...
   ```

2. **Implementar delays apropiados**
   ```python
   # En config/settings.py
   DELAY_BETWEEN_REQUESTS = 2  # 2 segundos entre requests
   ```

3. **Guardar snapshots para detección de cambios**
   ```python
   comparador = ComparadorProductos()
   comparador.guardar_snapshot(productos, banco, tipo)
   ```

4. **Limpiar datos antiguos periódicamente**
   ```python
   db.limpiar_datos_antiguos(dias=90)
   ```

5. **Validar datos extraídos**
   ```python
   from scrapers.utils import validar_tasa, validar_monto

   if validar_tasa(tasa) and validar_monto(monto):
       # Procesar datos
   ```

## Bancos Soportados

- BBVA
- Santander
- Banamex (Citibanamex)
- Banorte
- HSBC
- Scotiabank
- Inbursa
- Banco Azteca
- BanBajío
- Banregio

*Nota: Las URLs pueden cambiar. Verificar y actualizar `config/urls.json` según sea necesario.*

## Limitaciones y Consideraciones

1. **Robots.txt**: Respetar las políticas de robots.txt de cada sitio
2. **Rate limiting**: Implementar delays apropiados entre requests
3. **Cambios en sitios**: Los bancos pueden cambiar su estructura HTML
4. **Términos de servicio**: Revisar TOS de cada banco antes de scraping masivo
5. **Datos dinámicos**: Algunos datos pueden cargarse vía API (requiere análisis adicional)

## Troubleshooting

### ChromeDriver no encontrado

```bash
# El script usa webdriver-manager para instalar automáticamente
# Si hay problemas, instalar manualmente:
pip install --upgrade webdriver-manager
```

### Selectores no funcionan

1. Inspeccionar el sitio web manualmente
2. Actualizar selectores en `config/selectors.json`
3. Usar selectores genéricos si no se encuentran específicos

### Datos no se extraen correctamente

1. Verificar con modo headless=False para ver el navegador
2. Revisar logs en `logs/scraper.log`
3. Ajustar tiempos de espera (TIMEOUT en settings.py)

## Contribuir

Para agregar soporte para un nuevo banco:

1. Agregar URLs en `config/urls.json`
2. Agregar selectores en `config/selectors.json`
3. Probar el scraper
4. Documentar cualquier caso especial

## Licencia

Este proyecto es para fines educativos y de investigación. Asegúrate de cumplir con los términos de servicio de cada sitio web antes de realizar scraping.

## Contacto

Para reportar problemas o sugerencias, abrir un issue en el repositorio.

---

**Disclaimer**: Este scraper es para fines educativos. El uso de web scraping debe cumplir con las leyes locales y los términos de servicio de los sitios web objetivo. El autor no se hace responsable del uso indebido de esta herramienta.
