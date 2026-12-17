# Análisis inicial y propuestas para normalizar campos
## Descripción técnica
- codigo: String - Obligatorio - Puede tener cero al inicio.
- descripcion: String - Obligatorio.
- categoria: String - Obligatorio - Categoría - Familia: Gabinetes, Tableros Eléctricos, Cajas Metálicas, Soportes, Accesorios.
- marca: String - Obligatorio - Categoría
- modelo: String - Opcional / Condicional
- ancho: int/float - Obligatorio salvo Accesorios
- alto: int/float - Obligatorio salvo Accesorios
- profundidad: int/float - Obligatorio en envolventes y soportes
- material: String - Obligatorio - Categoría
- espesor: float - Obligatorio salvo accesorios menores
- grado_ip: String - Obligatorio en Gabinetes, Tableros y Cajas
- carga_max_kg: int/float - Obligatorio sólo en soportes
- tipo_fijacion: String - Recomendado - Categoría
- unidad_medida: String - Obligatorio - Categoría - Unidad logística estándar: UN (Unidad), PZA (Pieza), MT (Metro).
### Campos numéricos
- Los campos "ancho", "alto", "produndidad", "espesor" y "carga_max_kg" tienen que ser int o float.
- Todos tienen valores vacios.
- "ancho" y "espesor" tienen valores cargados como str.
- "alto", "profundidad" y "carga_max_kg" tienen valores numéricos dentro del rango aceptable.
    - Verificar "alto" y "espesor"
### Código y duplicados
- El campo "codigo" tiene valores duplicados y no tiene campos vacíos.
- Los códigos tienen una longitud entre 5 y 9 caracteres.
- Hay registros que están completamente duplicados con los datos iniciales (240 filas en total, son 120 registros con duplicados)
- Hay un total de 200 registros que tienen duplicados el código y tienen al menos un campo diferente.
- Hay descripciones repetidas
- No hay descripciones vacías o completadas con "-" u otra forma.
### Campos categóricos
#### Categoría
- No hay campos vacíos, pero tiene valores registrados de diferentes formas.
- Es obligatorio.
- Diccionario propuesto para normalizar:
categorias = {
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
#### Marca
- Tiene campos vacíos. Tiene valores registrados de diferentes formas.
- Es obligatorio
- Diccionario propuesto para normalizar:
marcas = {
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
- Revisar notificar que no se especificó la marca.
#### Modelo
- Tiene campos vacíos y diferntes formas de registrar.
- Es opcional.
- Diccionario propuesto para normalizar:
modelos = {
    "estandar oem" : "Estándar OEM",
    "heavy duty" : "Heavy Duty",
    "linea industrial" : "Línea Industrial",
    "modular pro" : "Modular Pro",
    "serie estanca" : "Serie Estanca"
}
#### Material
- Es obligatorio
- Tiene campos vacíos
- Diccionario propuesto para normalización:
materiales = {
    "acero forjado" : "Acero Forjado",
    "acero inoxidable 304" : "Acero Inoxidable 304",
    "aluminio" : "Aluminio",
    "chapa dd" : "Chapa DD",
    "chapa galvanizada" : "Chapa Galvanizada",
    "poliuretano" : "Poliuretano",
    "zamak" : "Zamak"
}
#### Grado IP
- Obligatorio en Gabinetes, Tableros y Cajas
- Tiene campos vacíos - Controlar esas filas y poner "No Aplica" si corresponde
- Diccionario propuesto para normalización:
grados_ip = {
    "ip54" : "IP54",
    "ip65" : "IP65",
    "ip66" : "IP66",
    "ip40" : "IP40",
}
#### Tipo fijación
- Es opcional
- Tiene campos vacíos
- Diccionario para normalización:
tipos_fijacion = {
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
#### Unidad de medida
- Es obligatorio
- No tiene campos vacíos
- Diccionario para normalización:
unidades_medida = {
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
# Establecimiento de reglas, limpieza de datos y segundo análisis
- Agregar 2 columnas al final, una de "estado" y otra de "observaciones".
    - En "estado" completar con:
        - Validado: en aquellos que todos los campos respeten con las reglas establecidas.
        - Pendiente de revisión: en aquellos que no se cumpla con las reglas establecidas de al menos un campo.
        - Eliminado: aquellos registros que fueron eliminados, ya sea porque son duplicados exactos detectados en el primer análisis o duplicados exactos detectados en la limpieza de datos.
            Estos últimos en otro reporte y no en el archivo catálogo limpio.
    - En "observaciones" completar con los cambios y/o problemas detectados. Por ejemplo: "Registro eliminado por ser duplicado exacto en análisis inicial", "Falta campo categoría - Falta campo unidad_medida - Estandarización en campos: tipo_fijacion, grado_ip - Modificación tipo de dato en campo "espesor"", "Código duplicado"
## Campos categóricos
- Reemplazar todos los valores de cada campo por sus valores correspondientes (Normalizar)
    - Aquellos valores vacíos reemplazarlos cuando corresponda
## Campos numéricos
- Igualar todos los campos a float
- Los campos alto y espesor normalizarlos y controlar que los rangos de datos sean válidos (no sea 0 o menor por ejemplo)
## Detectar duplicados
- Normalizar todos los datos y volve a comparar todos los registros
- Eliminar aquellos que sean duplicados exactos
## Descripciones
- Corroborar si en las descripciones hay datos pertinentes de otros campos y comparar para detectar posibles errores.
- (Esta no estoy seguro si es correcto, en caso de no serlo sólo notificar) Completar datos faltantes si en descripcion hay datos pertinentes del campo faltante.