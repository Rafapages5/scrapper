"""
Models package for banking scraper
"""
from .database import DatabaseManager, ProductoDB, HistorialCambios
from .schemas import (
    ProductoFinanciero,
    TarjetaCredito,
    CuentaAhorro,
    CreditoHipotecario,
    Inversion,
    crear_producto_desde_tipo
)

__all__ = [
    'DatabaseManager',
    'ProductoDB',
    'HistorialCambios',
    'ProductoFinanciero',
    'TarjetaCredito',
    'CuentaAhorro',
    'CreditoHipotecario',
    'Inversion',
    'crear_producto_desde_tipo'
]
