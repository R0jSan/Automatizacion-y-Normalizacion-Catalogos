# Automatización y Normalización de Catálogos Metalúrgicos

Flujo de trabajo automatizado de ingeniería y calidad de datos desarrollado en **Python** para auditar, normalizar, detectar inconsistencias e identificar posibles duplicados en catálogos de productos industriales.

El objetivo es transformar planillas con datos sucios e inconsistentes en un catálogo confiable, **sin sobrescribir los datos originales** ni realizar borrados silenciosos, derivando únicamente los casos ambiguos a revisión humana.

---

## El Problema

En empresas metalúrgicas (como en cualquier otra donde se administre inventario) con miles de códigos únicos por producto cargados por distintos operadores o proveedores, los catálogos suelen acumular problemas que impactan directamente en stock, compras y producción:
* Duplicados exactos y colisiones de código (mismo código asignado a productos físicamente distintos).
* Productos equivalentes cargados con distinto código y variaciones de escritura.
* Formatos heterogéneos en categorías, marcas, unidades de medida (`"un"`, `"UN"`, `"Unidad"`) y valores numéricos (`"600 mm"`, `"1,6"`).
* Nulos encubiertos (`"-"`, `"S/D"`, `"N/A"`) mezclados con atributos opcionales y obligatorios.
* Contradicciones internas entre la descripción comercial y las columnas técnicas (por ejemplo, distinto espesor o dimensiones).

---

## Características y Decisiones Técnicas

* **Ingesta de datos (`openpyxl` + `pandas`):** Lectura explícita de `codigo` como texto (`dtype={"codigo": str}`) para preservar ceros iniciales, y uso de `keep_default_na=False` con `na_values=[""]` para evitar que Pandas destruya siglas técnicas como `"NA"` (podría ser un código propio del fabricante o proveedor) y mantener trazabilidad de los nulos encubiertos.
* **Reglas desacopladas (`src/reglas.py`):** Diccionarios de equivalencias, unidades, dominios y matriz de obligatoriedad condicional por categoría (`OBLIGATORIOS_POR_CATEGORIA`) centralizados fuera de la lógica de procesamiento.
* **Normalización de bajo riesgo (`src/normalizacion.py`):** Limpieza de espacios, unificación de valores categóricos y eliminación de acentos mediante `unicodedata` para claves de búsqueda, conversión de dimensiones y espesores a `float64`, y conservación de `descripcion` legible junto a `descripcion_normalizada`.
* **Eliminar duplicados en dos pasadas con trazabilidad:** Se registra `fila_origen` (`index + 2`) antes de eliminar duplicados exactos, aislando cada registro descartado en una pestaña separada (`Registros_Eliminados`) con su `motivo_eliminacion`.
* **Validación y detección de duplicados difusos (`src/validacion.py`):**
  1. Campos obligatorios según categoría y validación de dominios/rangos numéricos (`> 0`).
  2. Detección de colisiones de `codigo`.
  3. Extracción con expresiones regulares (*regex*) sobre `descripcion` para detectar contradicciones en las dimensiones cargadas.
  4. *Bloqueo* por atributos físicos críticos (`groupby(..., dropna=False)`) + **RapidFuzz** (`process.cdist` con `fuzz.token_sort_ratio` y umbral `>= 85%`) para detectar duplicados con variaciones de texto sin mezclar productos de distintas dimensiones.

---

## Estructura del Proyecto

```text
proyecto/
├── datos/
│   └── catalogo_metalurgica_sucio.xlsx   # Dataset de entrada (no se sobrescribe)
├── docs/
│   └── analisis_inicial.md               # Análisis exploratorio previo a la implementación
├── salidas/
│   ├── catalogo_procesado.xlsx           # Excel con 2 hojas: procesados y eliminados
│   └── reporte_auditoria.md              # Resumen ejecutivo de métricas y alertas
├── src/
│   ├── __init__.py
│   ├── main.py                           # Orquestador del pipeline y exportación
│   ├── reglas.py                         # Configuración, diccionarios y obligatoriedad
│   ├── normalizacion.py                  # Limpieza determinística y deduplicación exacta
│   └── validacion.py                     # Reglas de negocio, regex y RapidFuzz
├── pyproject.toml
├── requirements.txt
└── README.md
```

---

## Resultados de la ejecución (v1.0)

Sobre un catálogo de prueba de **5.500 registros**:

| Indicador | Cantidad | % sobre procesados |
| :--- | :---: | :---: |
| Registros leídos | 5.500 | - |
| Duplicados exactos eliminados | 120 | - |
| Registros activos procesados | 5.380 | 100 % |
| Registros validados | 3.793 | 70,5 % |
| Registros pendientes de revisión | 1.587 | 29,5 % |

**Desglose de alertas detectadas** *(una misma fila puede acumular múltiples observaciones; los posibles duplicados se registran en ambos extremos del par)*:
* **Posible duplicado (RapidFuzz):** 1.464 ocurrencias
* **Código duplicado (colisión):** 200 ocurrencias (100 pares)
* **Incongruencia entre descripción y otro campo:** 180 ocurrencias
* **Falta campo obligatorio:** 255 ocurrencias (`marca`: 91, `grado_ip`: 72, `espesor`: 61, `material`: 31)

**Hallazgo de análisis de datos:** En la categoría **Accesorios** el porcentaje de filas pendientes llegó al **67,09 %** (frente a ~23–30 % en el resto). Esto ocurre porque la mayoría de los accesorios no tienen dimensiones ni espesor (`NaN`) y, al agrupar con `dropna=False`, comparten el mismo bloque con descripciones base muy similares, elevando los cruces de RapidFuzz.

---

## Instalación y Uso

1. **Clonar el repositorio y crear el entorno virtual:**
    git clone [https://github.com/R0jSan/Proyecto-Automatizacion.git](https://github.com/R0jSan/Proyecto-Automatizacion.git)
    cd tu-repositorio
    ```bash
    python3 -m venv .venv

    # Linux / macOS
    source .venv/bin/activate

    # Windows (PowerShell)
    .venv\Scripts\Activate.ps1
    ```

2. **Instalar dependencias y el paquete en modo editable:**
    ```bash
    pip install -r requirements.txt
    pip install -e .
    ```

3. **Ejecutar el pipeline:**
    ```bash
    python src/main.py
    ```
    Los archivos de salida se generarán automáticamente en la carpeta `salidas/`:
    * `catalogo_procesado.xlsx` (hojas `Catalogo_Productos_Procesados` y `Registros_Eliminados`).
    * `reporte_auditoria.md` (resumen de la ejecución).

---

## Próximos Pasos (Roadmap)

* **v1.1 (Ajuste de precisión):** Incorporar `modelo` o ajustar dinámicamente el umbral de similitud de RapidFuzz en la categoría *Accesorios* para reducir falsos positivos.
* **v2.0 (Integración y BI):** Soporte para ingesta desde bases de datos SQL / APIs y exportación preparada para tableros en Power BI.
* **v2.1 (IA Semántica):** Evaluación de *embeddings* / NLP para detectar equivalencias semánticas que superen a las reglas determinísticas.

---

## Tecnologías Utilizadas

* **Python 3.11+**
* **Pandas** (manipulación, limpieza y auditoría)
* **Openpyxl** (lectura y escritura de archivos `.xlsx` multi-hoja)
* **RapidFuzz** (comparación vectorizada de similitud textual)