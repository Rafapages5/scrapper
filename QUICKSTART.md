# Quick Start Guide - Banking Scraper

Guía rápida de 5 minutos para comenzar a usar el scraper.

## Instalación Rápida

```bash
# 1. Navegar al directorio
cd scrapers

# 2. Crear entorno virtual
python -m venv venv

# 3. Activar entorno virtual
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 4. Instalar dependencias
pip install -r requirements.txt

# 5. Configurar variables de entorno
cp .env.example .env

# 6. Probar instalación
python test_scraper.py
```

## Primer Scraping en 30 Segundos

### Opción 1: Menú Interactivo

```bash
python main.py
```

Luego selecciona una opción del menú (1-9).

### Opción 2: Script Directo

```python
# crear archivo: mi_primer_scraper.py
from scrapers.banco_scraper import BancoScraper

# Scrape tarjetas de crédito de BBVA
with BancoScraper('BBVA', headless=True) as scraper:
    productos = scraper.scrape_productos('tarjeta_credito')

    print(f"Encontrados {len(productos)} productos:")
    for p in productos[:3]:  # Mostrar primeros 3
        print(f"- {p['nombre']}: {p.get('tasa_interes_anual', 'N/A')}%")
```

```bash
python mi_primer_scraper.py
```

## Ejemplos Pre-hechos

Ejecuta cualquiera de estos:

```bash
# Ejemplo 1: Scrape banco completo
python main.py 1

# Ejemplo 2: Scrape tipo específico
python main.py 2

# Ejemplo 5: Comparar productos
python main.py 5

# Ejemplo 9: Workflow completo
python main.py 9
```

## Casos de Uso Comunes

### 1. Scrape un Banco Específico

```python
from scrapers.banco_scraper import BancoScraper

with BancoScraper('Santander', headless=True) as scraper:
    productos = scraper.scrape_productos('cuenta_ahorro')
    print(f"Cuentas encontradas: {len(productos)}")
```

### 2. Comparar Tasas Entre Bancos

```python
from scrapers.banco_scraper import BancoScraper
from exports.comparador import ComparadorProductos

todos = []
for banco in ['BBVA', 'Santander', 'Banorte']:
    with BancoScraper(banco, headless=True) as scraper:
        productos = scraper.scrape_productos('tarjeta_credito')
        todos.extend(productos)

comparador = ComparadorProductos()
ordenados = comparador.comparar_productos(todos, 'tasa_interes_anual', 'asc')
print(ordenados.head())
```

### 3. Exportar a Excel

```python
from scrapers.banco_scraper import BancoScraper
from exports.exporter import DataExporter

with BancoScraper('BBVA', headless=True) as scraper:
    productos = scraper.scrape_productos('inversion')

exporter = DataExporter()
archivo = exporter.exportar_excel(productos, 'BBVA', 'inversion')
print(f"Exportado a: {archivo}")
```

### 4. Detectar Cambios

```python
from scrapers.banco_scraper import BancoScraper
from exports.comparador import ComparadorProductos

with BancoScraper('BBVA', headless=True) as scraper:
    productos = scraper.scrape_productos('cuenta_ahorro')

comparador = ComparadorProductos()
cambios, reporte = comparador.detectar_y_reportar_cambios(
    productos, 'BBVA', 'cuenta_ahorro'
)

if cambios:
    print(f"¡{len(cambios)} cambios detectados!")
```

## Bancos Soportados

- BBVA México
- Santander México
- Banamex (Citibanamex)
- Banorte
- HSBC México
- Scotiabank México
- Inbursa
- Banco Azteca
- BanBajío
- Banregio

## Tipos de Productos

- `tarjeta_credito` - Tarjetas de crédito
- `cuenta_ahorro` - Cuentas de ahorro
- `credito_hipotecario` - Créditos hipotecarios
- `inversion` - Productos de inversión

## Configuración Básica

### Modo Headless vs Visual

```python
# Headless (más rápido, sin ventana)
with BancoScraper('BBVA', headless=True) as scraper:
    # ...

# Visual (para debug, ver navegador)
with BancoScraper('BBVA', headless=False) as scraper:
    # ...
```

### Timeouts y Delays

Edita [.env](.env):

```env
TIMEOUT=30                    # Timeout en segundos
MAX_RETRIES=3                 # Intentos máximos
DELAY_BETWEEN_REQUESTS=2      # Delay entre requests
```

## Solución de Problemas

### ChromeDriver no encontrado

```bash
# El scraper instala automáticamente ChromeDriver
# Si falla, instalar manualmente:
pip install --upgrade webdriver-manager
```

### No se encuentran productos

1. Verificar con `headless=False` para ver el navegador
2. Revisar logs en `logs/scraper.log`
3. Verificar que la URL del banco sea correcta en `config/urls.json`

### Selectores no funcionan

1. Inspeccionar el sitio web actual
2. Actualizar selectores en `config/selectors.json`
3. Usar selectores genéricos en `selectors.json` -> `"generic"`

### Timeout errors

Aumentar timeout en `.env`:
```env
TIMEOUT=60
```

## Estructura de Datos

### Tarjeta de Crédito

```python
{
    'banco': 'BBVA',
    'tipo_producto': 'tarjeta_credito',
    'nombre': 'Infinite',
    'tasa_interes_anual': 15.99,
    'anualidad': 3500.0,
    'cat_promedio': 18.5,
    'beneficios': ['Cashback', 'Meses sin intereses'],
    'url': 'https://...'
}
```

### Cuenta de Ahorro

```python
{
    'banco': 'Santander',
    'tipo_producto': 'cuenta_ahorro',
    'nombre': 'Cuenta Básica',
    'tasa_interes_anual': 2.5,
    'gat_nominal': 2.53,
    'saldo_minimo': 1000.0,
    'comision_mensual': 0.0
}
```

## Próximos Pasos

1. **Explorar ejemplos**: Revisar [main.py](main.py) para ver todos los ejemplos
2. **Casos especiales**: Revisar [EJEMPLOS_CASOS_ESPECIALES.md](EJEMPLOS_CASOS_ESPECIALES.md)
3. **Documentación completa**: Leer [README.md](README.md)
4. **Personalizar**: Agregar tus propios bancos en `config/urls.json`

## Comandos Útiles

```bash
# Ver estructura del proyecto
tree scrapers/  # Linux/Mac
dir /s scrapers\  # Windows

# Limpiar cache de Python
find . -type d -name "__pycache__" -exec rm -r {} +  # Linux/Mac
del /s /q __pycache__  # Windows

# Ver logs en tiempo real
tail -f logs/scraper.log  # Linux/Mac
Get-Content logs\scraper.log -Wait  # Windows PowerShell

# Ejecutar test rápido
python test_scraper.py

# Ejecutar ejemplo específico
python main.py 1
```

## Recursos Adicionales

- **Selenium Docs**: https://selenium-python.readthedocs.io/
- **BeautifulSoup Docs**: https://www.crummy.com/software/BeautifulSoup/
- **Pandas Docs**: https://pandas.pydata.org/docs/
- **CSS Selectors**: https://www.w3schools.com/cssref/css_selectors.asp

## Soporte

¿Problemas? Revisa:
1. Logs en `logs/scraper.log`
2. Documentación completa en [README.md](README.md)
3. Casos especiales en [EJEMPLOS_CASOS_ESPECIALES.md](EJEMPLOS_CASOS_ESPECIALES.md)

---

**¡Listo para scrapear!** 🚀

Comienza con:
```bash
python main.py
```
