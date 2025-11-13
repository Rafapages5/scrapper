"""
Utility functions for data cleaning and processing
"""
import re
import logging
from typing import Optional, Union, List
from datetime import datetime
from decimal import Decimal, InvalidOperation

logger = logging.getLogger(__name__)


def limpiar_porcentaje(texto: str) -> Optional[float]:
    """
    Extract and clean percentage values
    Examples:
        "12.5%" -> 12.5
        "15.99 %" -> 15.99
        "CAT: 18.5%" -> 18.5
    """
    if not texto:
        return None

    try:
        # Remove common text patterns
        texto = texto.lower().replace('cat', '').replace('tasa', '').replace('anual', '')

        # Extract number with percentage
        match = re.search(r'(\d+\.?\d*)\s*%', texto)
        if match:
            return float(match.group(1))

        # Try to extract just the number if no % sign
        match = re.search(r'(\d+\.?\d*)', texto)
        if match:
            value = float(match.group(1))
            # If value is very large, it might be in basis points
            if value > 100:
                return value / 100
            return value

    except (ValueError, AttributeError) as e:
        logger.warning(f"Error parsing percentage '{texto}': {e}")

    return None


def limpiar_monto(texto: str) -> Optional[float]:
    """
    Extract and clean currency amounts in MXN
    Examples:
        "$1,500.00" -> 1500.0
        "$10,000" -> 10000.0
        "1500 MXN" -> 1500.0
        "Desde $5,000" -> 5000.0
    """
    if not texto:
        return None

    try:
        # Remove currency symbols and text
        texto = texto.replace('$', '').replace('MXN', '').replace('pesos', '')
        texto = texto.replace('desde', '').replace('hasta', '').replace('aproximadamente', '')

        # Remove commas used as thousands separator
        texto = texto.replace(',', '')

        # Extract number
        match = re.search(r'(\d+\.?\d*)', texto)
        if match:
            return float(match.group(1))

    except (ValueError, AttributeError) as e:
        logger.warning(f"Error parsing amount '{texto}': {e}")

    return None


def limpiar_numero(texto: str) -> Optional[float]:
    """
    Extract and clean generic numbers
    Examples:
        "12 meses" -> 12
        "3 retiros gratis" -> 3
        "360 días" -> 360
    """
    if not texto:
        return None

    try:
        # Extract first number found
        match = re.search(r'(\d+\.?\d*)', texto)
        if match:
            return float(match.group(1))
    except (ValueError, AttributeError) as e:
        logger.warning(f"Error parsing number '{texto}': {e}")

    return None


def limpiar_plazo(texto: str) -> Optional[int]:
    """
    Extract and normalize term/period in months
    Examples:
        "12 meses" -> 12
        "1 año" -> 12
        "30 años" -> 360
        "180 días" -> 6
    """
    if not texto:
        return None

    try:
        texto = texto.lower()

        # Extract number
        match = re.search(r'(\d+\.?\d*)', texto)
        if not match:
            return None

        numero = float(match.group(1))

        # Determine unit
        if 'año' in texto or 'year' in texto:
            return int(numero * 12)
        elif 'día' in texto or 'day' in texto:
            return int(numero / 30)  # Approximate
        elif 'mes' in texto or 'month' in texto:
            return int(numero)

        # If no unit specified, assume months
        return int(numero)

    except (ValueError, AttributeError) as e:
        logger.warning(f"Error parsing term '{texto}': {e}")

    return None


def normalizar_texto(texto: str) -> str:
    """
    Normalize text by removing extra whitespace and special characters
    """
    if not texto:
        return ""

    # Remove extra whitespace
    texto = re.sub(r'\s+', ' ', texto)

    # Remove leading/trailing whitespace
    texto = texto.strip()

    return texto


def extraer_beneficios(texto: str) -> List[str]:
    """
    Extract benefits from text, splitting by common delimiters
    """
    if not texto:
        return []

    # Split by common delimiters
    delimiters = r'[•\n\r\|]'
    beneficios = re.split(delimiters, texto)

    # Clean and filter
    beneficios = [normalizar_texto(b) for b in beneficios if b.strip()]

    return beneficios


def extraer_requisitos(texto: str) -> List[str]:
    """
    Extract requirements from text
    """
    return extraer_beneficios(texto)  # Same logic


def detectar_tipo_tarjeta(nombre: str) -> Optional[str]:
    """
    Detect credit card type from name
    """
    nombre = nombre.lower()

    if any(word in nombre for word in ['oro', 'gold', 'clasica', 'classic']):
        return 'clasica'
    elif any(word in nombre for word in ['platinum', 'platino', 'preferente']):
        return 'platinum'
    elif any(word in nombre for word in ['infinite', 'signature', 'black', 'exclusiva']):
        return 'premium'
    elif any(word in nombre for word in ['garantizada', 'secured', 'basica']):
        return 'garantizada'
    elif any(word in nombre for word in ['universitaria', 'estudiante', 'joven']):
        return 'estudiante'

    return None


def validar_tasa(tasa: Optional[float]) -> bool:
    """
    Validate if interest rate is reasonable
    """
    if tasa is None:
        return True

    # Interest rates in Mexico typically range from 0% to 100%
    return 0 <= tasa <= 100


def validar_monto(monto: Optional[float]) -> bool:
    """
    Validate if amount is reasonable
    """
    if monto is None:
        return True

    # Amounts should be positive and reasonable
    return 0 <= monto <= 100_000_000  # Max 100 million MXN


def formatear_fecha(fecha: Union[str, datetime]) -> str:
    """
    Format date to ISO format
    """
    if isinstance(fecha, datetime):
        return fecha.isoformat()
    elif isinstance(fecha, str):
        try:
            dt = datetime.fromisoformat(fecha)
            return dt.isoformat()
        except:
            pass

    return datetime.now().isoformat()


def calcular_diferencia_porcentual(valor_anterior: float, valor_nuevo: float) -> float:
    """
    Calculate percentage difference between two values
    """
    if valor_anterior == 0:
        return 100.0 if valor_nuevo != 0 else 0.0

    return ((valor_nuevo - valor_anterior) / valor_anterior) * 100


def es_cambio_significativo(
    valor_anterior: Optional[float],
    valor_nuevo: Optional[float],
    umbral: float = 5.0
) -> bool:
    """
    Determine if change is significant (>5% by default)
    """
    if valor_anterior is None or valor_nuevo is None:
        return False

    if valor_anterior == valor_nuevo:
        return False

    diferencia = abs(calcular_diferencia_porcentual(valor_anterior, valor_nuevo))
    return diferencia >= umbral


def limpiar_url(url: str, base_url: Optional[str] = None) -> str:
    """
    Clean and normalize URL
    """
    if not url:
        return ""

    url = url.strip()

    # If relative URL and base_url provided, make it absolute
    if base_url and not url.startswith('http'):
        if not url.startswith('/'):
            url = '/' + url
        url = base_url.rstrip('/') + url

    return url


def extraer_texto_seguro(element, attr: Optional[str] = None) -> str:
    """
    Safely extract text or attribute from element
    """
    try:
        if element is None:
            return ""

        if attr:
            return element.get(attr, "")
        else:
            return element.get_text(strip=True)
    except Exception as e:
        logger.warning(f"Error extracting text: {e}")
        return ""


def convertir_a_entero(valor: Optional[float]) -> Optional[int]:
    """
    Safely convert float to integer
    """
    if valor is None:
        return None

    try:
        return int(round(valor))
    except (ValueError, TypeError):
        return None


def crear_slug(texto: str) -> str:
    """
    Create URL-friendly slug from text
    """
    texto = texto.lower()
    texto = re.sub(r'[^a-z0-9]+', '-', texto)
    texto = texto.strip('-')
    return texto


def detectar_comisiones(texto: str) -> dict:
    """
    Detect and extract different types of commissions
    """
    comisiones = {}

    texto_lower = texto.lower()

    # Common commission patterns
    patterns = {
        'apertura': r'apertura[:\s]+\$?\s*([\d,]+\.?\d*)',
        'mensual': r'mensual[:\s]+\$?\s*([\d,]+\.?\d*)',
        'anual': r'anual[:\s]+\$?\s*([\d,]+\.?\d*)',
        'disposicion': r'disposici[oó]n[:\s]+\$?\s*([\d,]+\.?\d*)',
        'retiro': r'retiro[:\s]+\$?\s*([\d,]+\.?\d*)',
    }

    for tipo, pattern in patterns.items():
        match = re.search(pattern, texto_lower)
        if match:
            try:
                monto = limpiar_monto(match.group(1))
                if monto is not None:
                    comisiones[tipo] = monto
            except:
                pass

    return comisiones
