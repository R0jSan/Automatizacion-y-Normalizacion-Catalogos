# Diccionario para normalizar la columna "categoria" en la tabla
DICC_CATEGORIAS = {
    "accesorios" : "Accesorios",
    "accesorio" : "Accesorios",
    "caja metalica" : "Cajas Metálicas",
    "cajas metalicas" : "Cajas Metálicas",
    "gabinete" : "Gabinetes",
    "gabinetes" : "Gabinetes",
    "soporte" : "Soportes",
    "soportes" : "Soportes",
    "tablero electrico" : "Tableros Eléctricos",
    "tableros electricos" : "Tableros Eléctricos"
}

# Diccionario para normalizar la columna "marca" en la tabla
DICC_MARCAS = {
    "a.b.b." : "A.B.B.",
    "abb" : "A.B.B.",
    "gen-rod" : "GEN-ROD",
    "genrod" : "GEN-ROD",
    "met. sur" : "Metalúrgica Sur",
    "metalurgica sur" : "Metalúrgica Sur",
    "rittal" : "Rittal",
    "schneider" : "Schneider Electric",
    "schneider electric" : "Schneider Electric",
    "sica" : "Sica",
    "zoloda" : "Zoloda"
}

# Diccionario para normalizar la columna "modelo" en la tabla
DICC_MODELOS = {
    "estandar oem" : "Estándar OEM",
    "heavy duty" : "Heavy Duty",
    "linea industrial" : "Línea Industrial",
    "modular pro" : "Modular Pro",
    "serie estanca" : "Serie Estanca"
}

# Diccionario para normalizar la columna "material" en la tabla
DICC_MATERIALES = {
    "acero forjado" : "Acero Forjado",
    "acero inoxidable 304" : "Acero Inoxidable 304",
    "aluminio" : "Aluminio",
    "chapa dd" : "Chapa DD",
    "chapa galvanizada" : "Chapa Galvanizada",
    "poliuretano" : "Poliuretano",
    "zamak" : "Zamak"
}

# Diccionario para normalizar la columna "grado_ip" en la tabla
DICC_GRADOS_IP = {
    "ip54" : "IP54",
    "ip65" : "IP65",
    "ip66" : "IP66",
    "ip40" : "IP40",
}

# Diccionario para normalizar la columna "tipo_fijacion" en la tabla
DICC_TIPOS_FIJACION = {
    "anclaje quimico": "Anclaje Químico",
    "autosoportado": "Autosoportado",
    "bulon": "Bulón",
    "embutir": "Embutir",
    "encastre": "Encastre",
    "mural": "Mural",
    "piso": "Piso",
    "riel din": "Riel DIN",
    "sobre pedestal": "Sobre Pedestal",
    "tornillo": "Tornillo"
}

# Diccionario para normalizar la columna "unidad_medida" en la tabla
DICC_UNIDADES_MEDIDA = {
    "metro": "MT",
    "mt": "MT",
    "mts": "MT",
    "mts.": "MT",
    "pieza": "PZA",
    "pza": "PZA",
    "pza.": "PZA",
    "u.": "UN",
    "un": "UN",
    "un.": "UN",
    "unidad": "UN"
}

# Diccionario para asociar cada columna con datos categóricos a sus diccionarios
MAPEO_DICCIONARIOS = {
    "categoria" : DICC_CATEGORIAS,
    "marca" : DICC_MARCAS,
    "modelo" : DICC_MODELOS,
    "material" : DICC_MATERIALES,
    "grado_ip" : DICC_GRADOS_IP,
    "tipo_fijacion" : DICC_TIPOS_FIJACION,
    "unidad_medida" : DICC_UNIDADES_MEDIDA
}

# Lista con las columnas que tienen que estar obligatoriamente cargadas en la tabla
CAMPOS_OBLIGATORIOS = ["codigo", "descripcion", "categoria", "marca", "material", "unidad_medida"]

# Diccionario para determinar los campos obligatorios según qué categoría
OBLIGATORIOS_POR_CATEGORIA = {
    "Accesorios" : CAMPOS_OBLIGATORIOS,
    "Cajas Metálicas" : CAMPOS_OBLIGATORIOS + ["ancho", "alto", "profundidad", "espesor", "grado_ip"],
    "Gabinetes" : CAMPOS_OBLIGATORIOS + ["ancho", "alto", "profundidad", "espesor", "grado_ip"],
    "Soportes" : CAMPOS_OBLIGATORIOS + ["ancho", "alto", "profundidad", "espesor", "carga_max_kg"],
    "Tableros Eléctricos" : CAMPOS_OBLIGATORIOS + ["ancho", "alto", "profundidad", "espesor", "grado_ip"]
}

# Lista con los encabezados de la tabla original
CAMPOS_CATALOGO = [
    "codigo", 
    "descripcion",
    "categoria",
    "marca",
    "modelo",
    "ancho",
    "alto",
    "profundidad",
    "material",
    "espesor",
    "grado_ip",
    "carga_max_kg",
    "tipo_fijacion",
    "unidad_medida"
]

# Lista de las columnas que tienen que contener datos numéricos
CAMPOS_NUMERICOS = [
        "ancho",
        "alto",
        "profundidad",
        "espesor",
        "carga_max_kg"
]

# Lista de valores registrados para referenciar campos vacios o no necesarios
NULOS =  {"", "-", "s/d", "n/a"}

# Los campos que necesariamente tienen que ser iguales para empezar a considerar que son el mismo producto
# codigo y descripcion no entran porque queremos ver que productos con distinto codigo pueden llegar a representar el mismo
# los demás campos no los considero porque o son campos opcionales, o pueden estar vacios en sus posibles copias
# Con esto, al agrupar, garantizo que esos campos son iguales
COLUMNAS_BLOQUEO = [
    "categoria",
    "marca",
    "ancho",
    "alto",
    "profundidad",
    "material",
    "espesor",
]

# El porcentaje mínimo en el que tienen que coincidir dos filas para considerar la posibilidad de que son duplicados
PORCENTAJE_COINCIDENCIA = 85    