"""
Database models and operations using SQLAlchemy
"""
import os
from datetime import datetime
from typing import List, Optional
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, JSON, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

Base = declarative_base()


class ProductoDB(Base):
    """Database model for financial products"""
    __tablename__ = 'productos_financieros'

    id = Column(Integer, primary_key=True, autoincrement=True)
    banco = Column(String(100), nullable=False, index=True)
    tipo_producto = Column(String(50), nullable=False, index=True)
    nombre = Column(String(200), nullable=False)
    descripcion = Column(Text)
    url = Column(String(500))
    fecha_extraccion = Column(DateTime, default=datetime.now, index=True)

    # Financial attributes
    tasa_interes_anual = Column(Float)
    anualidad = Column(Float)
    cat_promedio = Column(Float)
    gat_nominal = Column(Float)
    gat_real = Column(Float)

    # Amounts
    monto_minimo = Column(Float)
    monto_maximo = Column(Float)
    credito_minimo = Column(Float)
    credito_maximo = Column(Float)
    saldo_minimo = Column(Float)
    inversion_minima = Column(Float)
    inversion_maxima = Column(Float)

    # Commissions
    comision_apertura = Column(Float)
    comision_mensual = Column(Float)

    # Terms
    plazo_minimo_meses = Column(Integer)
    plazo_maximo_meses = Column(Integer)
    plazo_dias = Column(Integer)

    # Additional fields
    porcentaje_financiamiento = Column(Float)
    enganche_minimo = Column(Float)
    retiros_gratis_cajero = Column(Integer)
    rendimiento_anual = Column(Float)

    # Text fields
    programa_recompensas = Column(String(200))
    tipo_tasa = Column(String(50))
    tipo_inversion = Column(String(50))
    liquidez = Column(String(50))
    riesgo = Column(String(50))

    # Boolean fields
    seguro_requerido = Column(Boolean, default=False)
    garantizado = Column(Boolean, default=False)

    # JSON fields for flexible data
    beneficios = Column(JSON)
    requisitos = Column(JSON)
    comisiones = Column(JSON)
    datos_adicionales = Column(JSON)

    def __repr__(self):
        return f"<ProductoDB(banco='{self.banco}', tipo='{self.tipo_producto}', nombre='{self.nombre}')>"


class HistorialCambios(Base):
    """Track changes in product data over time"""
    __tablename__ = 'historial_cambios'

    id = Column(Integer, primary_key=True, autoincrement=True)
    producto_id = Column(Integer, index=True)
    banco = Column(String(100), index=True)
    nombre_producto = Column(String(200))
    campo_modificado = Column(String(100))
    valor_anterior = Column(String(500))
    valor_nuevo = Column(String(500))
    fecha_cambio = Column(DateTime, default=datetime.now, index=True)

    def __repr__(self):
        return f"<HistorialCambios(producto='{self.nombre_producto}', campo='{self.campo_modificado}')>"


class DatabaseManager:
    """Manager for database operations"""

    def __init__(self, database_url: str = None):
        """Initialize database manager"""
        if database_url is None:
            # Default to SQLite in data directory
            os.makedirs('data', exist_ok=True)
            database_url = 'sqlite:///data/banking_products.db'

        # For SQLite, use StaticPool to avoid threading issues
        if database_url.startswith('sqlite'):
            self.engine = create_engine(
                database_url,
                connect_args={'check_same_thread': False},
                poolclass=StaticPool
            )
        else:
            self.engine = create_engine(database_url)

        Base.metadata.create_all(self.engine)
        self.SessionLocal = sessionmaker(bind=self.engine)

    def get_session(self) -> Session:
        """Get database session"""
        return self.SessionLocal()

    def guardar_producto(self, producto_data: dict) -> int:
        """Save product to database"""
        session = self.get_session()
        try:
            producto = ProductoDB(**producto_data)
            session.add(producto)
            session.commit()
            producto_id = producto.id
            return producto_id
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def guardar_productos_bulk(self, productos_data: List[dict]) -> int:
        """Save multiple products in bulk"""
        session = self.get_session()
        try:
            productos = [ProductoDB(**data) for data in productos_data]
            session.bulk_save_objects(productos)
            session.commit()
            return len(productos)
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def obtener_productos(
        self,
        banco: Optional[str] = None,
        tipo_producto: Optional[str] = None,
        limit: Optional[int] = None
    ) -> List[ProductoDB]:
        """Get products from database with filters"""
        session = self.get_session()
        try:
            query = session.query(ProductoDB)

            if banco:
                query = query.filter(ProductoDB.banco == banco)
            if tipo_producto:
                query = query.filter(ProductoDB.tipo_producto == tipo_producto)

            query = query.order_by(ProductoDB.fecha_extraccion.desc())

            if limit:
                query = query.limit(limit)

            return query.all()
        finally:
            session.close()

    def obtener_ultimos_productos(self, dias: int = 1) -> List[ProductoDB]:
        """Get products scraped in the last N days"""
        session = self.get_session()
        try:
            fecha_limite = datetime.now() - timedelta(days=dias)
            return session.query(ProductoDB).filter(
                ProductoDB.fecha_extraccion >= fecha_limite
            ).all()
        finally:
            session.close()

    def registrar_cambio(self, cambio_data: dict) -> int:
        """Register a change in product data"""
        session = self.get_session()
        try:
            cambio = HistorialCambios(**cambio_data)
            session.add(cambio)
            session.commit()
            return cambio.id
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def limpiar_datos_antiguos(self, dias: int = 90):
        """Clean old data from database"""
        session = self.get_session()
        try:
            fecha_limite = datetime.now() - timedelta(days=dias)
            session.query(ProductoDB).filter(
                ProductoDB.fecha_extraccion < fecha_limite
            ).delete()
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()


from datetime import timedelta
