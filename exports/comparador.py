"""
Product comparison and change detection functionality
"""
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
import pandas as pd

logger = logging.getLogger(__name__)


class ComparadorProductos:
    """Compare financial products across banks and detect changes over time"""

    def __init__(self, historial_dir: str = 'data/historical'):
        """Initialize comparator"""
        self.historial_dir = Path(historial_dir)
        self.historial_dir.mkdir(parents=True, exist_ok=True)

    def comparar_productos(
        self,
        productos: List[Dict[str, Any]],
        campo_comparacion: str = 'tasa_interes_anual',
        orden: str = 'asc'
    ) -> pd.DataFrame:
        """
        Compare products by a specific field

        Args:
            productos: List of product dictionaries
            campo_comparacion: Field to compare by
            orden: Sort order ('asc' or 'desc')

        Returns:
            Sorted DataFrame with comparison
        """
        if not productos:
            return pd.DataFrame()

        df = pd.DataFrame(productos)

        # Check if comparison field exists
        if campo_comparacion not in df.columns:
            logger.warning(f"Field '{campo_comparacion}' not found in products")
            return df

        # Filter out None values in comparison field
        df_filtered = df[df[campo_comparacion].notna()].copy()

        # Sort
        ascending = orden == 'asc'
        df_sorted = df_filtered.sort_values(by=campo_comparacion, ascending=ascending)

        return df_sorted

    def encontrar_mejor_producto(
        self,
        productos: List[Dict[str, Any]],
        criterios: Dict[str, str]
    ) -> Optional[Dict[str, Any]]:
        """
        Find best product based on multiple criteria

        Args:
            productos: List of product dictionaries
            criterios: Dictionary with field name and optimization direction
                       Example: {'tasa_interes_anual': 'min', 'anualidad': 'min'}

        Returns:
            Best product or None
        """
        if not productos:
            return None

        df = pd.DataFrame(productos)

        # Apply filters and scoring
        scores = pd.Series([0.0] * len(df))

        for campo, direccion in criterios.items():
            if campo not in df.columns:
                continue

            # Normalize field to 0-1 scale
            values = df[campo].fillna(df[campo].mean())
            if values.max() == values.min():
                continue

            normalized = (values - values.min()) / (values.max() - values.min())

            # Invert if minimizing
            if direccion == 'min':
                normalized = 1 - normalized

            scores += normalized

        # Get best product
        best_idx = scores.idxmax()
        return productos[best_idx]

    def comparar_por_banco(
        self,
        productos: List[Dict[str, Any]],
        campo_agregacion: str = 'tasa_interes_anual',
        funcion: str = 'mean'
    ) -> pd.DataFrame:
        """
        Compare products aggregated by bank

        Args:
            productos: List of product dictionaries
            campo_agregacion: Field to aggregate
            funcion: Aggregation function ('mean', 'min', 'max', 'count')

        Returns:
            DataFrame with aggregated comparison by bank
        """
        if not productos:
            return pd.DataFrame()

        df = pd.DataFrame(productos)

        if 'banco' not in df.columns:
            logger.warning("'banco' field not found in products")
            return df

        # Group by bank
        grouped = df.groupby('banco')

        if campo_agregacion in df.columns:
            if funcion == 'mean':
                result = grouped[campo_agregacion].mean()
            elif funcion == 'min':
                result = grouped[campo_agregacion].min()
            elif funcion == 'max':
                result = grouped[campo_agregacion].max()
            elif funcion == 'count':
                result = grouped[campo_agregacion].count()
            else:
                result = grouped[campo_agregacion].mean()

            result_df = result.reset_index()
            result_df.columns = ['banco', f'{campo_agregacion}_{funcion}']
            return result_df.sort_values(by=f'{campo_agregacion}_{funcion}')

        return pd.DataFrame()

    def guardar_snapshot(
        self,
        productos: List[Dict[str, Any]],
        banco: str,
        tipo_producto: str
    ) -> str:
        """
        Save snapshot of products for change detection

        Args:
            productos: List of product dictionaries
            banco: Bank name
            tipo_producto: Product type

        Returns:
            Path to saved snapshot
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'{banco}_{tipo_producto}_{timestamp}.json'
        filepath = self.historial_dir / filename

        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(productos, f, ensure_ascii=False, indent=2, default=str)

            logger.info(f"Saved snapshot: {filepath}")
            return str(filepath)

        except Exception as e:
            logger.error(f"Error saving snapshot: {e}")
            raise

    def cargar_ultimo_snapshot(
        self,
        banco: str,
        tipo_producto: str
    ) -> Optional[List[Dict[str, Any]]]:
        """
        Load most recent snapshot for comparison

        Args:
            banco: Bank name
            tipo_producto: Product type

        Returns:
            List of products from snapshot or None
        """
        pattern = f'{banco}_{tipo_producto}_*.json'
        snapshots = list(self.historial_dir.glob(pattern))

        if not snapshots:
            logger.info(f"No previous snapshots found for {banco} - {tipo_producto}")
            return None

        # Get most recent snapshot
        latest_snapshot = max(snapshots, key=lambda p: p.stat().st_mtime)

        try:
            with open(latest_snapshot, 'r', encoding='utf-8') as f:
                productos = json.load(f)

            logger.info(f"Loaded snapshot: {latest_snapshot}")
            return productos

        except Exception as e:
            logger.error(f"Error loading snapshot: {e}")
            return None

    def detectar_cambios(
        self,
        productos_actuales: List[Dict[str, Any]],
        productos_anteriores: List[Dict[str, Any]],
        campos_comparar: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Detect changes between current and previous products

        Args:
            productos_actuales: Current products
            productos_anteriores: Previous products
            campos_comparar: Fields to compare (if None, compare all numeric fields)

        Returns:
            List of changes detected
        """
        cambios = []

        # Create lookup dictionaries by product name
        productos_ant_dict = {p['nombre']: p for p in productos_anteriores}

        for producto_actual in productos_actuales:
            nombre = producto_actual.get('nombre')
            if not nombre:
                continue

            producto_anterior = productos_ant_dict.get(nombre)

            if not producto_anterior:
                # New product
                cambios.append({
                    'tipo_cambio': 'nuevo',
                    'producto': nombre,
                    'banco': producto_actual.get('banco'),
                    'fecha_deteccion': datetime.now().isoformat()
                })
                continue

            # Compare fields
            if campos_comparar is None:
                campos_comparar = [
                    'tasa_interes_anual', 'anualidad', 'cat_promedio',
                    'gat_nominal', 'rendimiento_anual', 'comision_mensual',
                    'saldo_minimo', 'inversion_minima'
                ]

            for campo in campos_comparar:
                valor_anterior = producto_anterior.get(campo)
                valor_actual = producto_actual.get(campo)

                if valor_anterior != valor_actual and valor_anterior is not None and valor_actual is not None:
                    cambios.append({
                        'tipo_cambio': 'modificado',
                        'producto': nombre,
                        'banco': producto_actual.get('banco'),
                        'campo': campo,
                        'valor_anterior': valor_anterior,
                        'valor_actual': valor_actual,
                        'diferencia': valor_actual - valor_anterior,
                        'diferencia_porcentual': self._calcular_diferencia_porcentual(
                            valor_anterior, valor_actual
                        ),
                        'fecha_deteccion': datetime.now().isoformat()
                    })

        # Detect removed products
        productos_act_dict = {p['nombre']: p for p in productos_actuales}
        for nombre, producto_ant in productos_ant_dict.items():
            if nombre not in productos_act_dict:
                cambios.append({
                    'tipo_cambio': 'eliminado',
                    'producto': nombre,
                    'banco': producto_ant.get('banco'),
                    'fecha_deteccion': datetime.now().isoformat()
                })

        logger.info(f"Detected {len(cambios)} changes")
        return cambios

    def _calcular_diferencia_porcentual(
        self,
        valor_anterior: float,
        valor_actual: float
    ) -> float:
        """Calculate percentage difference"""
        if valor_anterior == 0:
            return 100.0 if valor_actual != 0 else 0.0

        return ((valor_actual - valor_anterior) / valor_anterior) * 100

    def generar_reporte_cambios(
        self,
        cambios: List[Dict[str, Any]],
        output_path: Optional[str] = None
    ) -> str:
        """
        Generate change report in various formats

        Args:
            cambios: List of detected changes
            output_path: Output file path (if None, auto-generate)

        Returns:
            Path to generated report
        """
        if not cambios:
            logger.info("No changes to report")
            return ""

        if output_path is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_path = self.historial_dir / f'reporte_cambios_{timestamp}.xlsx'

        df = pd.DataFrame(cambios)

        # Group by change type
        df_nuevos = df[df['tipo_cambio'] == 'nuevo']
        df_modificados = df[df['tipo_cambio'] == 'modificado']
        df_eliminados = df[df['tipo_cambio'] == 'eliminado']

        # Export to Excel with multiple sheets
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            if not df_nuevos.empty:
                df_nuevos.to_excel(writer, sheet_name='Nuevos', index=False)

            if not df_modificados.empty:
                df_modificados.to_excel(writer, sheet_name='Modificados', index=False)

            if not df_eliminados.empty:
                df_eliminados.to_excel(writer, sheet_name='Eliminados', index=False)

            # Summary sheet
            resumen = pd.DataFrame([{
                'Total Cambios': len(cambios),
                'Productos Nuevos': len(df_nuevos),
                'Productos Modificados': len(df_modificados),
                'Productos Eliminados': len(df_eliminados),
                'Fecha Reporte': datetime.now().isoformat()
            }])
            resumen.to_excel(writer, sheet_name='Resumen', index=False)

        logger.info(f"Generated change report: {output_path}")
        return str(output_path)

    def detectar_y_reportar_cambios(
        self,
        productos_actuales: List[Dict[str, Any]],
        banco: str,
        tipo_producto: str,
        campos_comparar: Optional[List[str]] = None
    ) -> Tuple[List[Dict[str, Any]], str]:
        """
        Convenience method to detect changes and generate report

        Args:
            productos_actuales: Current products
            banco: Bank name
            tipo_producto: Product type
            campos_comparar: Fields to compare

        Returns:
            Tuple of (changes list, report path)
        """
        # Load previous snapshot
        productos_anteriores = self.cargar_ultimo_snapshot(banco, tipo_producto)

        # Save current snapshot
        self.guardar_snapshot(productos_actuales, banco, tipo_producto)

        if productos_anteriores is None:
            logger.info("No previous data for comparison")
            return [], ""

        # Detect changes
        cambios = self.detectar_cambios(
            productos_actuales,
            productos_anteriores,
            campos_comparar
        )

        # Generate report if changes found
        reporte_path = ""
        if cambios:
            reporte_path = self.generar_reporte_cambios(cambios)

        return cambios, reporte_path
