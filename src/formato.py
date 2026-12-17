import pandas as pd
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


def formatear_hoja_excel(
    ws,
    df: pd.DataFrame,
) -> None:
    
    # 1. Activa filtros automáticos en todo el rango y fija la fila de encabezados
    ws.auto_filter.ref = ws.dimensions
    ws.freeze_panes = "A2"

    # 2. Da estilo visual solo a la fila 1 (encabezados)
    fill_header = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    font_header = Font(color="FFFFFF", bold=True)
    align_header = Alignment(horizontal="center", vertical="center")

    for celda in ws[1]:
        celda.fill = fill_header
        celda.font = font_header
        celda.alignment = align_header
    ws.row_dimensions[1].height = 24

    # 3. Ajusta el ancho de columnas calculándolo en Pandas (sin recorrer celda por celda)
    for idx_col, nombre_col in enumerate(df.columns, start=1):
        letra = get_column_letter(idx_col)
        largo_header = len(str(nombre_col)) + 4  # margen para la flecha del filtro
        max_dato = df[nombre_col].dropna().astype(str).str.len().max()
        largo_datos = int(max_dato) + 2 if pd.notna(max_dato) else 0
        # Mínimo 12, máximo 55 para que descripciones u observaciones largas no se disparen
        ws.column_dimensions[letra].width = min(max(largo_header, largo_datos, 12), 55)
