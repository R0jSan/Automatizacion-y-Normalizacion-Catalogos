import pandas as pd
import rapidfuzz as rf
import src.normalizacion as norm
import src.reglas as r
import numpy as np

def _registrar_observaciones(df: pd.DataFrame, condicion: pd.Series, msj: str):
    
    if not condicion.any():
        return

    # Modifico la columna "estado", en caso de no existir la crea y le asigna ese valor
    df.loc[condicion, "estado"] = "Pendiente de revisión"

    # Extraigo el texto anterior en caso de que ya tenga algo para no perderlo.
    observacion_anterior = df.loc[condicion, "observacion"].apply(
        lambda texto: f"{texto}; " if texto else "" 
    )
    df.loc[condicion, "observacion"] = observacion_anterior + msj
    
    return


def _registrar_observacion_puntual(df: pd.DataFrame, indice: int, msj: str):
    df.at[indice, "estado"] = "Pendiente de revisión"
    observacion_actual = df.at[indice, "observacion"]
    
    if observacion_actual:
        df.at[indice, "observacion"] = f"{observacion_actual}; {msj}"
    else:
        df.at[indice, "observacion"] = msj
    
    return


def _validar_campos_obligatorios(df: pd.DataFrame):
    
    # Registro observaciones de las filas que no tengan cargado un valor en la columna de "categoria"
    valido = df["categoria"].isna()
    _registrar_observaciones(df, valido, "Falta campo obligatorio: categoria")

    # Registro observaciones sobre los campos faltantes en cada categoría.
    for categoria, campos_obligatorios in r.OBLIGATORIOS_POR_CATEGORIA.items():
        filtro_categoria = df["categoria"] == categoria

        # Por cada categoría, voy a ir controlando todos los campos obligatorios que tiene y voy a ir registrando las observaciones
        for campo in campos_obligatorios:
            filtro = filtro_categoria & df[campo].isna()
            _registrar_observaciones(df, filtro, f"Falta campo obligatorio: {campo}")
    
    return


# Es para controlar que no haya un valor de un campo categórico que no se haya tenido en cuenta
def _validar_campos_categoricos(df: pd.DataFrame):
    
    for campo, diccionario in r.MAPEO_DICCIONARIOS.items():
        valores_validos = set(diccionario.values())
        
        # Controlo que el campo no esté vacio y que el valor que esté guardado no esté dentro del diccionario para normalizar
        filtro = df[campo].notna() & ~df[campo].isin(valores_validos)
        _registrar_observaciones(df, filtro, f"Valor no reconocido en {campo}")
    
    return


def _validar_rango_numerico(df: pd.DataFrame):
    
    for campo in r.CAMPOS_NUMERICOS:
        # Me fijo que no esté vacio el campo y que el valor que tenga sea menor o igual a cero
        filtro = df[campo].notna() & (df[campo] <= 0)
        
        _registrar_observaciones(df, filtro, f"Valor numérico inválido en {campo}")
    
    return


def _detectar_codigos_repetidos(df: pd.DataFrame):

    # Busco las filas que no tengan el campo "codigo" vacio y que el codigo esté duplicado
    filtro = df["codigo"].notna() & df.duplicated(subset=["codigo"], keep=False)
    _registrar_observaciones(df, filtro, "Código duplicado")
    
    return


def _detectar_inconsistencias_dimensiones(df: pd.DataFrame, texto: pd.Series):
    # Extraer dimensiones de la descripcion
    dimensiones = texto.str.extract(
        pat=r"(\d+(?:[.,]\d+)?)\s*x\s*(\d+(?:[.,]\d+)?)(?:\s*x\s*(\d+(?:[.,]\d+)?))?",
        expand=True
    )
    columnas = ["ancho", "alto", "profundidad"]
    dimensiones.columns = columnas

    for campo in columnas:
        # Paso los valores a obtenidos como texto a números
        valor = pd.to_numeric(
            dimensiones[campo].str.replace(",", ".", regex=False), errors="coerce"
        )

        # Filtro las condiciones que tiene que tener una fila para poder comparar
        filtro = (
            valor.notna() & # Que la descripción no esté vacía
            df[campo].notna() & # Que el campo no esté vacío
            ~np.isclose(valor, df[campo], atol=1e-3) # Uso isclose() de numpy por si en el excel vienen los datos redondeados, con == busca exactos.
        )
        _registrar_observaciones(df, filtro, f"Incongruencia entre descripcion y {campo}")
    
    return


def _detectar_inconsistencias_espesor(df: pd.DataFrame, texto: pd.Series):
    # Extraer espesor, suele aparecer como esp., pero pruebo o controlo si no está como espesor
    espesor = texto.str.extract(
            pat=r"\b(?:espesor|esp\.?)\s*(\d+(?:[.,]\d+)?)",
            expand=True
        )
    espesor.columns = ["espesor"]
        # Paso a número el texto obtenido
    valor = pd.to_numeric(
            espesor["espesor"].str.replace(",", ".", regex=False), errors="coerce"
        )
    # Filtro para las observaciones con respecto al espesor
    filtro = (
        valor.notna() &
        df["espesor"].notna() &
        ~np.isclose(valor, df["espesor"], atol=1e-3)
    )
    _registrar_observaciones(df, filtro, "Incongruencia entre descripcion y espesor")
    
    return


def _detectar_inconsistencias_grado_ip(df: pd.DataFrame, texto: pd.Series):
    grado_ip = texto.str.extract(pat=r"\b(ip\s*\d{2})\b", expand=False).str.replace(r"\s+", "", regex=True).str.upper()
    grado_ip.columns = ["grado_ip"]
    filtro = grado_ip.notna() & df["grado_ip"].notna() & (grado_ip != df["grado_ip"])
    
    _registrar_observaciones(df, filtro, "Incongruencia entre descripcion y grado_ip")
    
    return


def _detectar_inconsistencias(df: pd.DataFrame):
    # Completo los campos en NaN con "". Uso esta columna para extraer los datos y comparar con las demás columnas
    descripciones = df["descripcion_normalizada"].fillna("")
    _detectar_inconsistencias_dimensiones(df, descripciones)
    _detectar_inconsistencias_espesor(df, descripciones)
    _detectar_inconsistencias_grado_ip(df, descripciones)

    return df


def _detectar_posibles_duplicados(df: pd.DataFrame):

    grupos = df.groupby(by=r.COLUMNAS_BLOQUEO, dropna=False)

    for _, grupo in grupos:
        
        n = len(grupo)
        if n < 2:
            continue

        # Guardo cada descripcion como elemento de una lista
        descripciones = grupo["descripcion_normalizada"].fillna("").tolist()

        # Genero una matriz nxn
        matriz = rf.process.cdist(descripciones, descripciones, scorer=rf.fuzz.token_sort_ratio)

        # Recorremos la matriz
        for i in range(0, n-1):
            for j in range(i+1, n):
                # Obtengo el porcentaje de similitud antes calculado
                similitud = round(float(matriz[i, j]), 2)

                if similitud >= r.PORCENTAJE_COINCIDENCIA:
                    # Obtengo los indices de las filas que son posibles duplicados
                    indice_i = grupo.index[i]
                    indice_j = grupo.index[j]

                    # Obtengo los códigos
                    codigo_i = df.at[indice_i, "codigo"]
                    codigo_j = df.at[indice_j, "codigo"]

                    # Controlo que no sean el mismo código, si es el mismo código ya lo reporté antes
                    if codigo_i == codigo_j:
                        continue

                    # Obtengo la referencia para el nuevo archivo
                    fila_i = indice_i + 2
                    fila_j = indice_j + 2

                    # Registro las observaciones en ambas filas
                    _registrar_observacion_puntual(df, indice_i, f"Posible duplicado con código {codigo_j} en fila {fila_j} con similitud del {similitud}%")
                    _registrar_observacion_puntual(df, indice_j, f"Posible duplicado con código {codigo_i} en fila {fila_i} con similitud del {similitud}%")

    return


def validar_catalogo(df: pd.DataFrame):
    df_validado = df.copy()

    # Creo las columnas "estado" y "observacion"
    df_validado["estado"] = "Validado" # Luego, a medida que se van haciendo las validaciones, puede cambiar a "Pendiente de revisión"
    df_validado["observacion"] = ""

    _validar_campos_obligatorios(df_validado)
    _validar_campos_categoricos(df_validado)
    _validar_rango_numerico(df_validado)
    _detectar_codigos_repetidos(df_validado)
    _detectar_inconsistencias(df_validado)
    _detectar_posibles_duplicados(df_validado)

    return df_validado