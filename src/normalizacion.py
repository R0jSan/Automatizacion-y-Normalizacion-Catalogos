import pandas as pd
import numpy as np
import unicodedata as ucd
import src.reglas as rg


#  Para estandarizar textos
def _normalizar_texto(texto):
    
    # Controlo que el parámetro pasado sea texto
    if not isinstance(texto, str):
        # Si no es texto sale
        return texto

    # Quito espacios al inicio y al final y también espacios contiguos.
    texto = " ".join(texto.split()).lower()
    
    # Reemplazo la "ñ" y la guardo por un caracter de control
    texto = texto.replace("ñ", "\x00")

    # Separo todos los caracteres que tengan tildes en dos y me quedo con el caracter base, filtrando las tildes, diéresis, etc
    texto = "".join(
        c for c in ucd.normalize("NFD", texto)
        if ucd.category(c) != "Mn"
    )

    if texto in rg.NULOS:
        return np.nan
    
    # Devuelvo el texto en minúsculas, sin tildes y recupero la ñ
    return texto.replace("\x00", "ñ")


# Para estandarizar campos numéricos
def _normalizar_numeros(serie: pd.Series):
    serie_limpia = (
        serie.astype("string")
        .str.strip()
        .str.replace(",", ".", regex=False)
        .str.extract(r"([+-]?\d+(?:\.\d+)?)", expand=False)
    )
    return pd.to_numeric(serie_limpia, errors="coerce").astype("float")


# Estandarizar códigos
def _normalizar_codigo(serie: pd.Series):
    serie_limpia = (
        serie.astype("string")
        .str.strip()
        .str.replace(r"\s+", "", regex=True)
        .str.upper()
    )
    return serie_limpia


def normalizar(df: pd.DataFrame):

    # Creo copia y guardo la referencia de la fila de origen
    df_normalizado = df.copy()
    df_normalizado["fila_origen"] = df_normalizado.index + 2

    # Extraigo las filas eliminadas en la primera comparación de duplicados exactos
    eliminados_inicial = df_normalizado.duplicated(subset=rg.CAMPOS_CATALOGO, keep="first")
    df_eliminados_inicial = df_normalizado[eliminados_inicial].copy().reset_index(drop=True)
    df_eliminados_inicial["motivo_eliminacion"] = "Duplicado exacto en datos originales"

    # Elimino duplicados exactos antes de limpiar
    df_normalizado = df_normalizado.drop_duplicates(subset=rg.CAMPOS_CATALOGO, keep="first", ignore_index=True)

    # Limpio el campo de código de la tabla
    df_normalizado["codigo"] = _normalizar_codigo(df_normalizado["codigo"])

    # Transformo las columnas que deberían ser datos numéricos a tipo numérico
    for campo_numerico in rg.CAMPOS_NUMERICOS:
        df_normalizado[campo_numerico] = _normalizar_numeros(df_normalizado[campo_numerico])
    
    # Elimino espacios de más, quito tildes y paso todo a minúsculas
    # Lo valores vacios o similares los transforma a nan.
    for campo_texto in rg.MAPEO_DICCIONARIOS:
        df_normalizado[campo_texto] = df_normalizado[campo_texto].apply(_normalizar_texto)

    # Estandarizo las columnas categóricas
    for clave in rg.MAPEO_DICCIONARIOS:
        df_normalizado[clave] = df_normalizado[clave].replace(rg.MAPEO_DICCIONARIOS[clave])

    # Genero columna auxiliar con la descripción limpia para comparar
    df_normalizado["descripcion_normalizada"] = df_normalizado["descripcion"].apply(_normalizar_texto)

    # Genero lista de campos para poder comparar los duplicados luego de normalizar los datos
    campos_comparar = []
    for col in rg.CAMPOS_CATALOGO:
        if col == "descripcion":
            campos_comparar.append("descripcion_normalizada")
        else:
            campos_comparar.append(col)

    # Extraigo duplicados posteriores a la normalización
    eliminados_post = df_normalizado.duplicated(subset=campos_comparar, keep="first")
    df_eliminados_post = df_normalizado[eliminados_post].copy().reset_index(drop=True).drop(columns=["descripcion_normalizada"])
    df_eliminados_post["motivo_eliminacion"] = "Duplicados exacto tras normalización"

    # Unifico los dataframe eliminados en uno solo
    df_eliminados = pd.concat([df_eliminados_inicial, df_eliminados_post], ignore_index=True)

    # Elimino duplicados exactos que surgieron luego de normalizar todos los datos
    df_normalizado = df_normalizado.drop_duplicates(subset=campos_comparar, keep="first", ignore_index=True)

    return df_normalizado, df_eliminados