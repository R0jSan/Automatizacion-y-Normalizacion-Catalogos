import pandas as pd
from datetime import datetime
from pathlib import Path

def _resumen_observaciones(serie: pd.Series):
    observaciones = serie.fillna("").astype(str)
    observaciones_registradas = observaciones[observaciones != ""]
    if observaciones_registradas.empty:
        return {}

    # Genero una serie con todas las observaciones posibles
    alertas = observaciones_registradas.str.split(r"\s*;\s*", regex=True).explode().str.strip()
    alertas = alertas[alertas != ""]

    conteos: dict[str, int] = {}
    for alerta in alertas:
        alerta_min = alerta.lower()
        if "posible duplicado" in alerta_min:
            clave = "Posible duplicado"
        elif "incongruencia" in alerta_min:
            clave = "Incongruencia entre descripción y otro campo"
        elif "falta campo obligatorio" in alerta_min:
            clave = alerta
        elif "valor no reconocido" in alerta_min:
            clave = alerta
        elif "valor fuera de rango" in alerta_min:
            clave = alerta
        elif "código duplicado" in alerta_min:
            clave = "Código duplicado"
        else:
            clave = alerta

        conteos[clave] = conteos.get(clave, 0) + 1

    # Ordeno por el valor (repeticiones)
    conteos_ordenado = sorted(conteos, key= conteos.get, reverse=True)

    return {clave: conteos[clave] for clave in conteos_ordenado}


def generar_reporte(df_original: pd.DataFrame, df_procesado: pd.DataFrame, df_eliminados: pd.DataFrame, ruta_reporte: Path):
    
    # Obtengo cantidad de registros en cada dataframe y la fecha actual
    fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
    total_registros_originales = len(df_original)
    total_registros_procesados = len(df_procesado)
    total_registros_eliminados = len(df_eliminados)

    # Calculamos la cantidad de cada estado registrado en el dataframe procesado
    cant_estados = df_procesado["estado"].value_counts(dropna=False)
    validos = int(cant_estados.get("Validado", 0))
    pendientes = int(cant_estados.get("Pendiente de revisión", 0))

    # Calculamos porcentaje de cada uno con respecto del total
    porcentaje_validos = porcentaje_pendientes = 0
    if validos > 0:
        porcentaje_validos = round((validos/total_registros_procesados)*100, 2)
    if pendientes > 0:
        porcentaje_pendientes = round((pendientes/total_registros_procesados)*100, 2)

    # Generamos resumen general
    texto = [
        "# Reporte de Auditoría y Normalización de catálogo",
        "",
        f"**Fecha de generación**: {fecha}",
        "",
        "## Resumen General",
        "| Indicador | Cantidad | % sobre total procesado |",
        "| :--- | :--- | :--- |",
        f"| Registros leídos | {total_registros_originales} | - |",
        f"| Duplicados exactos eliminados | {total_registros_eliminados} | - |",
        f"| Registros procesados | {total_registros_procesados} | - |",
        f"| Registros válidos | {validos} | {porcentaje_validos} |",
        f"| Registros pendientes de revisión | {pendientes} | {porcentaje_pendientes} |",
        "## Registros Eliminados por Motivo",
        "",
    ]

    # Reportamos si hubo o no registros eliminados y el motivo
    if not df_eliminados.empty and "motivo_eliminacion" in df_eliminados.columns:
        for motivo, cantidad in df_eliminados["motivo_eliminacion"].value_counts().items():
            texto.append(f"- **{motivo}** - Cantidad: {cantidad}.",)
    else:
        texto.append(f"- No se eliminaron registros en esta ejecución.")

    # Mostramos todas las categorías que hay registradas y contabilizamos los estados en los que se encuentran
    texto += [
        "",
        "## Estado por Categoría",
        "| Categoría | Total | Validados | Pendientes | % Pendientes |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ]

    tabla_categorias = pd.crosstab(df_procesado["categoria"].fillna("Sin categoría"), df_procesado["estado"])
    for categoria, fila in tabla_categorias.iterrows():
        cat_validas = int(fila.get("Validado", 0))
        cat_pendientes = int(fila.get("Pendiente de revisión", 0))
        total_cat = cat_validas + cat_pendientes
        
        porcentaje_cat_pendientes = 0
        if total_cat > 0:
            porcentaje_cat_pendientes = round((cat_pendientes/total_cat)*100, 2)

        texto.append(
            f"| {categoria} | {total_cat} | {cat_validas} | {cat_pendientes} | {porcentaje_cat_pendientes} |"
        )

    # Mostramos las observaciones realizadas
    texto += [
        "## Observaciones Realizadas",
        "- Nota: Un mismo registro puede acumular múltiples observaciones. Los posibles duplicados se registran en ambas filas.",
        "",
    ]

    # Obtenemos diccionario con todas las observaciones contabilizadas
    observaciones = _resumen_observaciones(df_procesado["observacion"])

    if observaciones:
        texto += [
            "| Observación | Ocurrencias |",
            "| :--- | :--- |",
        ]
        for tipo, ocurrencia in observaciones.items():
            texto.append(
                f"| {tipo} | {ocurrencia} |"
            )    
    else:
        texto.append(
            "No se detectaron observaciones en esta ejecución."
        )

    contenido = "\n".join(texto) + "\n"
    ruta_reporte.write_text(contenido, encoding="utf-8")
    print(f"Reporte generado en: {ruta_reporte}")
