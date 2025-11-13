"""
Data schemas for banking products
"""
from datetime import datetime
from typing import Optional, Dict, Any
from dataclasses import dataclass, field, asdict


@dataclass
class ProductoFinanciero:
    """Base class for financial products"""
    banco: str
    tipo_producto: str  # 'tarjeta_credito', 'cuenta_ahorro', 'credito_hipotecario', 'inversion'
    nombre: str
    descripcion: Optional[str] = None
    url: Optional[str] = None
    fecha_extraccion: datetime = field(default_factory=datetime.now)
    datos_adicionales: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self):
        """Convert to dictionary"""
        data = asdict(self)
        data['fecha_extraccion'] = self.fecha_extraccion.isoformat()
        return data


@dataclass
class TarjetaCredito(ProductoFinanciero):
    """Credit card product schema"""
    tipo_producto: str = 'tarjeta_credito'
    tasa_interes_anual: Optional[float] = None  # Percentage
    anualidad: Optional[float] = None  # MXN
    cat_promedio: Optional[float] = None  # Percentage
    credito_minimo: Optional[float] = None  # MXN
    credito_maximo: Optional[float] = None  # MXN
    beneficios: list = field(default_factory=list)
    requisitos: list = field(default_factory=list)
    comisiones: Dict[str, float] = field(default_factory=dict)
    programa_recompensas: Optional[str] = None


@dataclass
class CuentaAhorro(ProductoFinanciero):
    """Savings account product schema"""
    tipo_producto: str = 'cuenta_ahorro'
    tasa_interes_anual: Optional[float] = None  # Percentage
    gat_nominal: Optional[float] = None  # Percentage
    gat_real: Optional[float] = None  # Percentage
    saldo_minimo: Optional[float] = None  # MXN
    comision_apertura: Optional[float] = None  # MXN
    comision_mensual: Optional[float] = None  # MXN
    retiros_gratis_cajero: Optional[int] = None
    beneficios: list = field(default_factory=list)
    requisitos: list = field(default_factory=list)


@dataclass
class CreditoHipotecario(ProductoFinanciero):
    """Mortgage loan product schema"""
    tipo_producto: str = 'credito_hipotecario'
    tasa_interes_anual: Optional[float] = None  # Percentage
    cat_promedio: Optional[float] = None  # Percentage
    plazo_minimo_meses: Optional[int] = None
    plazo_maximo_meses: Optional[int] = None
    monto_minimo: Optional[float] = None  # MXN
    monto_maximo: Optional[float] = None  # MXN
    porcentaje_financiamiento: Optional[float] = None  # Percentage
    enganche_minimo: Optional[float] = None  # Percentage
    comision_apertura: Optional[float] = None  # Percentage
    tipo_tasa: Optional[str] = None  # 'fija', 'variable', 'mixta'
    requisitos: list = field(default_factory=list)
    seguro_requerido: bool = False


@dataclass
class Inversion(ProductoFinanciero):
    """Investment product schema"""
    tipo_producto: str = 'inversion'
    tipo_inversion: Optional[str] = None  # 'cetes', 'pagare', 'fondo', 'otro'
    rendimiento_anual: Optional[float] = None  # Percentage
    gat_nominal: Optional[float] = None  # Percentage
    gat_real: Optional[float] = None  # Percentage
    plazo_dias: Optional[int] = None
    inversion_minima: Optional[float] = None  # MXN
    inversion_maxima: Optional[float] = None  # MXN
    liquidez: Optional[str] = None  # 'inmediata', 'al_vencimiento'
    riesgo: Optional[str] = None  # 'bajo', 'medio', 'alto'
    garantizado: bool = False


def crear_producto_desde_tipo(tipo: str, **kwargs) -> ProductoFinanciero:
    """Factory function to create product based on type"""
    productos = {
        'tarjeta_credito': TarjetaCredito,
        'cuenta_ahorro': CuentaAhorro,
        'credito_hipotecario': CreditoHipotecario,
        'inversion': Inversion
    }

    producto_class = productos.get(tipo, ProductoFinanciero)
    return producto_class(**kwargs)
