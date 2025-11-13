"""
Data export functionality for banking products
"""
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional
import pandas as pd

logger = logging.getLogger(__name__)


class DataExporter:
    """Export scraped data to various formats"""

    def __init__(self, export_dir: str = 'data/exports'):
        """Initialize exporter"""
        self.export_dir = Path(export_dir)
        self.export_dir.mkdir(parents=True, exist_ok=True)

    def _generar_nombre_archivo(
        self,
        banco: Optional[str] = None,
        tipo_producto: Optional[str] = None,
        formato: str = 'json'
    ) -> str:
        """Generate filename for export"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        parts = ['productos_financieros']

        if banco:
            parts.append(banco.lower().replace(' ', '_'))

        if tipo_producto:
            parts.append(tipo_producto)

        parts.append(timestamp)

        filename = '_'.join(parts) + f'.{formato}'
        return str(self.export_dir / filename)

    def exportar_json(
        self,
        datos: List[Dict[str, Any]],
        banco: Optional[str] = None,
        tipo_producto: Optional[str] = None,
        indent: int = 2
    ) -> str:
        """
        Export data to JSON format

        Args:
            datos: List of product dictionaries
            banco: Bank name (optional)
            tipo_producto: Product type (optional)
            indent: JSON indentation level

        Returns:
            Path to exported file
        """
        filepath = self._generar_nombre_archivo(banco, tipo_producto, 'json')

        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(datos, f, ensure_ascii=False, indent=indent, default=str)

            logger.info(f"Exported {len(datos)} records to JSON: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Error exporting to JSON: {e}")
            raise

    def exportar_csv(
        self,
        datos: List[Dict[str, Any]],
        banco: Optional[str] = None,
        tipo_producto: Optional[str] = None
    ) -> str:
        """
        Export data to CSV format

        Args:
            datos: List of product dictionaries
            banco: Bank name (optional)
            tipo_producto: Product type (optional)

        Returns:
            Path to exported file
        """
        filepath = self._generar_nombre_archivo(banco, tipo_producto, 'csv')

        try:
            df = self._crear_dataframe(datos)
            df.to_csv(filepath, index=False, encoding='utf-8-sig')

            logger.info(f"Exported {len(datos)} records to CSV: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Error exporting to CSV: {e}")
            raise

    def exportar_excel(
        self,
        datos: List[Dict[str, Any]],
        banco: Optional[str] = None,
        tipo_producto: Optional[str] = None,
        sheet_name: str = 'Productos'
    ) -> str:
        """
        Export data to Excel format

        Args:
            datos: List of product dictionaries
            banco: Bank name (optional)
            tipo_producto: Product type (optional)
            sheet_name: Excel sheet name

        Returns:
            Path to exported file
        """
        filepath = self._generar_nombre_archivo(banco, tipo_producto, 'xlsx')

        try:
            df = self._crear_dataframe(datos)

            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name=sheet_name, index=False)

                # Auto-adjust column widths
                worksheet = writer.sheets[sheet_name]
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter

                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass

                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width

            logger.info(f"Exported {len(datos)} records to Excel: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Error exporting to Excel: {e}")
            raise

    def exportar_todos_formatos(
        self,
        datos: List[Dict[str, Any]],
        banco: Optional[str] = None,
        tipo_producto: Optional[str] = None
    ) -> Dict[str, str]:
        """
        Export data to all formats (JSON, CSV, Excel)

        Returns:
            Dictionary with format as key and filepath as value
        """
        exports = {}

        try:
            exports['json'] = self.exportar_json(datos, banco, tipo_producto)
            exports['csv'] = self.exportar_csv(datos, banco, tipo_producto)
            exports['excel'] = self.exportar_excel(datos, banco, tipo_producto)

            logger.info(f"Exported data to all formats: {len(exports)} files created")
            return exports

        except Exception as e:
            logger.error(f"Error exporting to all formats: {e}")
            raise

    def exportar_por_banco(
        self,
        datos_por_banco: Dict[str, List[Dict[str, Any]]],
        formato: str = 'excel'
    ) -> str:
        """
        Export data organized by bank to a single Excel file with multiple sheets

        Args:
            datos_por_banco: Dictionary with bank name as key and products as value
            formato: Export format ('excel' only for now)

        Returns:
            Path to exported file
        """
        filepath = self._generar_nombre_archivo(formato=formato)

        try:
            if formato == 'excel':
                with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                    for banco, datos in datos_por_banco.items():
                        if datos:
                            df = self._crear_dataframe(datos)
                            sheet_name = banco[:31]  # Excel sheet name limit
                            df.to_excel(writer, sheet_name=sheet_name, index=False)

                logger.info(f"Exported data for {len(datos_por_banco)} banks to: {filepath}")
                return filepath
            else:
                raise ValueError(f"Formato no soportado: {formato}")

        except Exception as e:
            logger.error(f"Error exporting by bank: {e}")
            raise

    def exportar_comparativa(
        self,
        datos: List[Dict[str, Any]],
        tipo_producto: str,
        campos_comparar: Optional[List[str]] = None
    ) -> str:
        """
        Export comparative data for a product type across banks

        Args:
            datos: List of product dictionaries
            tipo_producto: Product type
            campos_comparar: Fields to include in comparison

        Returns:
            Path to exported file
        """
        filepath = self._generar_nombre_archivo(
            tipo_producto=f'{tipo_producto}_comparativa',
            formato='xlsx'
        )

        try:
            df = self._crear_dataframe(datos)

            # Define default comparison fields by product type
            if campos_comparar is None:
                campos_base = ['banco', 'nombre', 'descripcion']

                if tipo_producto == 'tarjeta_credito':
                    campos_comparar = campos_base + [
                        'tasa_interes_anual', 'anualidad', 'cat_promedio'
                    ]
                elif tipo_producto == 'cuenta_ahorro':
                    campos_comparar = campos_base + [
                        'tasa_interes_anual', 'gat_nominal', 'saldo_minimo',
                        'comision_mensual'
                    ]
                elif tipo_producto == 'credito_hipotecario':
                    campos_comparar = campos_base + [
                        'tasa_interes_anual', 'cat_promedio', 'plazo_maximo_meses',
                        'enganche_minimo'
                    ]
                elif tipo_producto == 'inversion':
                    campos_comparar = campos_base + [
                        'rendimiento_anual', 'gat_nominal', 'plazo_dias',
                        'inversion_minima'
                    ]

            # Filter dataframe to comparison fields
            campos_disponibles = [c for c in campos_comparar if c in df.columns]
            df_comparativa = df[campos_disponibles]

            # Sort by relevant metric
            if tipo_producto == 'tarjeta_credito' and 'tasa_interes_anual' in df_comparativa.columns:
                df_comparativa = df_comparativa.sort_values('tasa_interes_anual')
            elif tipo_producto in ['cuenta_ahorro', 'inversion']:
                if 'rendimiento_anual' in df_comparativa.columns:
                    df_comparativa = df_comparativa.sort_values('rendimiento_anual', ascending=False)
                elif 'tasa_interes_anual' in df_comparativa.columns:
                    df_comparativa = df_comparativa.sort_values('tasa_interes_anual', ascending=False)

            # Export to Excel with formatting
            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                df_comparativa.to_excel(writer, sheet_name='Comparativa', index=False)

            logger.info(f"Exported comparative data to: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Error exporting comparative data: {e}")
            raise

    def _crear_dataframe(self, datos: List[Dict[str, Any]]) -> pd.DataFrame:
        """Create pandas DataFrame from data"""
        if not datos:
            return pd.DataFrame()

        df = pd.DataFrame(datos)

        # Convert lists and dicts to strings for CSV/Excel compatibility
        for col in df.columns:
            if df[col].dtype == 'object':
                df[col] = df[col].apply(
                    lambda x: json.dumps(x, ensure_ascii=False) if isinstance(x, (list, dict)) else x
                )

        return df

    def generar_resumen_estadistico(
        self,
        datos: List[Dict[str, Any]],
        tipo_producto: str
    ) -> Dict[str, Any]:
        """
        Generate statistical summary of products

        Args:
            datos: List of product dictionaries
            tipo_producto: Product type

        Returns:
            Dictionary with statistical summary
        """
        if not datos:
            return {}

        df = pd.DataFrame(datos)

        resumen = {
            'total_productos': len(datos),
            'bancos': df['banco'].nunique() if 'banco' in df.columns else 0,
            'fecha_analisis': datetime.now().isoformat()
        }

        # Type-specific statistics
        if tipo_producto == 'tarjeta_credito':
            if 'tasa_interes_anual' in df.columns:
                resumen['tasa_promedio'] = float(df['tasa_interes_anual'].mean())
                resumen['tasa_minima'] = float(df['tasa_interes_anual'].min())
                resumen['tasa_maxima'] = float(df['tasa_interes_anual'].max())

            if 'anualidad' in df.columns:
                resumen['anualidad_promedio'] = float(df['anualidad'].mean())
                resumen['tarjetas_sin_anualidad'] = int((df['anualidad'] == 0).sum())

        elif tipo_producto == 'cuenta_ahorro':
            if 'tasa_interes_anual' in df.columns:
                resumen['rendimiento_promedio'] = float(df['tasa_interes_anual'].mean())
                resumen['rendimiento_maximo'] = float(df['tasa_interes_anual'].max())

        return resumen
