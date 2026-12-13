import pandas as pd
import numpy as np
import unicodedata as ucd
import reglas as rg


#  Para estandarizar textos
def normalizar_texto(texto):
    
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
def normalizar_numeros(serie: pd.Series):
    serie_limpia = (
        serie.astype("string")
        .str.strip()
        .str.replace(",", ".", regex=False)
        .str.extract(r"([+-]?\d+(?:\.\d+)?)", expand=False)
    )
    return pd.to_numeric(serie_limpia, errors="coerce").astype("float")


# Estandarizar códigos
def normalizar_codigo(serie: pd.Series):
    serie_limpia = (
        serie.astype("string")
        .str.strip()
        .str.replace(r"\s+", "", regex=True)
        .str.upper()
    )
    return serie_limpia


def normalización(df: pd.DataFrame):

    # Creo copia
    df_normalizada = df.copy()

    # Elimino duplicados exactos antes de limpiar
    df_normalizada = df_normalizada.drop_duplicates(keep="first")

    # Limpio el campo de código de la tabla
    df_normalizada["codigo"] = normalizar_codigo(df_normalizada["codigo"])

    # Transformo las columnas a tipo numérico
    for campo_numerico in rg.CAMPOS_NUMERICOS:
        df_normalizada[campo_numerico] = normalizar_numeros(df_normalizada[campo_numerico])
    
    # Elimino espacios de más, quito tildes y paso todo a minúsculas
    # Lo valores vacios o similares los transforma a nan.
    for campo_texto in rg.MAPEO_DICCIONARIOS:
        df_normalizada[campo_texto] = df_normalizada[campo_texto].apply(normalizar_texto)

    # Estandarizo las columnas categóricas
    for clave in rg.MAPEO_DICCIONARIOS:
        df_normalizada[clave] = df_normalizada[clave].replace(rg.MAPEO_DICCIONARIOS[clave])

    # Genero columna auxiliar con la descripción limpia para comparar
    df_normalizada["descripcion_normalizada"] = df_normalizada["descripcion"].apply(normalizar_texto)

    # Elimino duplicados exactos que surgieron luego de normalizar todos los datos
    df_normalizada = df_normalizada.drop_duplicates(keep="first")

    return df_normalizada


# Configuración de pandas
pd.set_option("display.max_colwidth", None)
pd.set_option("display.width", None)

df_original = pd.read_excel(
    "datos/catalogo_metalurgica_sucio.xlsx", 
    sheet_name="Catalogo_Productos", 
    dtype={"codigo":str}, 
    engine="openpyxl", 
    keep_default_na=False, 
    na_values=[""]
)

print(df_original.info())

df_normalizado = normalización(df_original)

print(df_normalizado.info())
print(df_normalizado["descripcion"].head(5))
print(df_normalizado["descripcion_normalizada"].head(5))