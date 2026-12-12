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

DICC_MODELOS = {
    "estandar oem" : "Estándar OEM",
    "heavy duty" : "Heavy Duty",
    "linea industrial" : "Línea Industrial",
    "modular pro" : "Modular Pro",
    "serie estanca" : "Serie Estanca"
}

DICC_MATERIALES = {
    "acero forjado" : "Acero Forjado",
    "acero inoxidable 304" : "Acero Inoxidable 304",
    "aluminio" : "Aluminio",
    "chapa dd" : "Chapa DD",
    "chapa galvanizada" : "Chapa Galvanizada",
    "poliuretano" : "Poliuretano",
    "zamak" : "Zamak"
}

DICC_GRADOS_IP = {
    "ip54" : "IP54",
    "ip65" : "IP65",
    "ip66" : "IP66",
    "ip40" : "IP40",
}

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

MAPEO_DICCIONARIOS = {
    "categoria" : DICC_CATEGORIAS,
    "marca" : DICC_MARCAS,
    "modelo" : DICC_MODELOS,
    "material" : DICC_MATERIALES,
    "grado_ip" : DICC_GRADOS_IP,
    "tipo_fijacion" : DICC_TIPOS_FIJACION,
    "unidad_medida" : DICC_UNIDADES_MEDIDA
}

CAMPOS_OBLIGATORIOS = ["codigo", "descripcion", "categoria", "marca", "material", "unidad_medida"]

OBLIGATORIOS_POR_CATEGORIA = {
    "Accesorios" : CAMPOS_OBLIGATORIOS,
    "Cajas Metálicas" : CAMPOS_OBLIGATORIOS + ["ancho", "alto", "profundidad", "espesor", "grado_ip"],
    "Gabinetes" : CAMPOS_OBLIGATORIOS + ["ancho", "alto", "profundidad", "espesor", "grado_ip"],
    "Soportes" : CAMPOS_OBLIGATORIOS + ["ancho", "alto", "profundidad", "espesor", "carga_max_kg"],
    "Tableros Eléctricos" : CAMPOS_OBLIGATORIOS + ["ancho", "alto", "profundidad", "espesor", "grado_ip"]
}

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

CAMPOS_NUMERICOS = [
        "ancho",
        "alto",
        "profundidad",
        "espesor",
        "carga_max_kg"
]

NULOS =  {"", "-", "s/d", "n/a"}