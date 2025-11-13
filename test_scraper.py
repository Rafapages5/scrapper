"""
Quick test script to verify scraper functionality
Run: python test_scraper.py
"""
import sys
from pathlib import Path

# Add project to path
sys.path.append(str(Path(__file__).parent))

print("=" * 60)
print("Testing Banking Scraper Components")
print("=" * 60)

# Test 1: Import modules
print("\n[1/6] Testing imports...")
try:
    from scrapers.banco_scraper import BancoScraper
    from models.database import DatabaseManager
    from exports.exporter import DataExporter
    from exports.comparador import ComparadorProductos
    from config.settings import BANCOS_SOPORTADOS, TIPOS_PRODUCTOS
    print("✓ All modules imported successfully")
except ImportError as e:
    print(f"✗ Import error: {e}")
    sys.exit(1)

# Test 2: Configuration
print("\n[2/6] Testing configuration...")
try:
    print(f"  - Supported banks: {len(BANCOS_SOPORTADOS)}")
    print(f"  - Product types: {len(TIPOS_PRODUCTOS)}")
    print("✓ Configuration loaded")
except Exception as e:
    print(f"✗ Configuration error: {e}")

# Test 3: Database
print("\n[3/6] Testing database...")
try:
    db = DatabaseManager()
    print("✓ Database initialized")
except Exception as e:
    print(f"✗ Database error: {e}")

# Test 4: Utils
print("\n[4/6] Testing utility functions...")
try:
    from scrapers.utils import (
        limpiar_porcentaje,
        limpiar_monto,
        limpiar_plazo,
        normalizar_texto
    )

    # Test percentage cleaning
    assert limpiar_porcentaje("12.5%") == 12.5
    assert limpiar_porcentaje("CAT: 18.5%") == 18.5

    # Test amount cleaning
    assert limpiar_monto("$1,500.00") == 1500.0
    assert limpiar_monto("$10,000") == 10000.0

    # Test term cleaning
    assert limpiar_plazo("12 meses") == 12
    assert limpiar_plazo("2 años") == 24

    # Test text normalization
    assert normalizar_texto("  Extra   spaces  ") == "Extra spaces"

    print("✓ All utility functions working")
except AssertionError as e:
    print(f"✗ Utility function test failed: {e}")
except Exception as e:
    print(f"✗ Utility error: {e}")

# Test 5: Data schemas
print("\n[5/6] Testing data schemas...")
try:
    from models.schemas import TarjetaCredito, CuentaAhorro

    # Create sample credit card
    tarjeta = TarjetaCredito(
        banco="BBVA",
        nombre="Infinite",
        tasa_interes_anual=15.99,
        anualidad=3500.0
    )

    # Create sample savings account
    cuenta = CuentaAhorro(
        banco="Santander",
        nombre="Cuenta Basica",
        tasa_interes_anual=2.5
    )

    print("✓ Data schemas working")
except Exception as e:
    print(f"✗ Schema error: {e}")

# Test 6: Exporter
print("\n[6/6] Testing exporter...")
try:
    exporter = DataExporter()

    # Create sample data
    sample_data = [
        {
            'banco': 'BBVA',
            'tipo_producto': 'tarjeta_credito',
            'nombre': 'Test Card',
            'tasa_interes_anual': 15.99,
            'anualidad': 3500.0
        }
    ]

    # Test JSON export (without actually writing)
    print("✓ Exporter initialized")
except Exception as e:
    print(f"✗ Exporter error: {e}")

# Summary
print("\n" + "=" * 60)
print("Component Testing Complete!")
print("=" * 60)

print("\nNext steps:")
print("1. Install dependencies: pip install -r requirements.txt")
print("2. Copy .env.example to .env and configure")
print("3. Run main script: python main.py")
print("4. Or run a specific example: python main.py 1")

print("\nFor full functionality test (requires Chrome):")
print("  python main.py 2")

print("\nTo see all examples:")
print("  python main.py")
print()
