import pandas as pd
import reglas as rg
from reporte import generar_reporte
from normalizacion import normalizar
from validacion import validar
from pathlib import Path
from formato import formatear_hoja_excel


def inicio():
    # Armo ruta relativa al directorio raiz y las rutas hacia la carpeta donde están los archivos a leer y la carpeta donde guardo los archivos generados
    directorio_raiz = Path(__file__).resolve().parent.parent
    datos = directorio_raiz/"datos"/"catalogo_metalurgica_sucio.xlsx"
    salidas = directorio_raiz/"salidas"

    try:
        df_original = pd.read_excel(
            io=datos,
            sheet_name="Catalogo_Productos", 
            engine="openpyxl", 
            dtype={"codigo": str}, 
            keep_default_na=False, 
            na_values=[""]
        )
    except FileNotFoundError:
        print(f"No se encontró el archivo en {datos}")
        return
    else:
        print("Archivo cargado correctamente")

    # Estandarizo los campos de la tabla y elimino los registros que están exactamente duplicados y los guardo en otra tabla
    df_normalizado, df_eliminados = normalizar(df_original)

    # Valido los datos guardados en la tabla normalizada y registro observaciones
    df_validado = validar(df_normalizado)

    # Preparo carpeta
    salidas.mkdir(parents=True, exist_ok=True)

    try:
        # Genero un archivo con dos hojas, guardando en cada hoja los registros procesados y en la otra los eliminados
        with pd.ExcelWriter(salidas/"catalogo_procesado.xlsx", engine="openpyxl") as writer:
            # Columnas a exportar
            columnas = rg.CAMPOS_CATALOGO + ["estado", "observacion"]
        
            # Genero primera hoja
            df_validado[columnas].to_excel(
                writer,
                sheet_name="Catalogo_Productos_Procesados",
                index=False
            )
            formatear_hoja_excel(
                writer.sheets["Catalogo_Productos_Procesados"],
                df_validado,
            )

            # Genero la segunda hoja
            df_eliminados.to_excel(
                writer,
                sheet_name="Registros_Eliminados",
                index=False
            )
            formatear_hoja_excel(
                writer.sheets["Registros_Eliminados"],
                df_eliminados,
            )
            print(f"Archivo excel generado correctamente en: {salidas/"catalogo_procesado.xlsx"}")

    except PermissionError:
        print(f"El archivo {salidas.name} no se pudo guardar. Cerrar y volver a ejecutar.")
        return

    generar_reporte(df_original, df_validado, df_eliminados, ruta_reporte=salidas/"Reporte_Auditoría.md")
    print("Proceso finalizado. Archivos creados correctamente")


if __name__== "__main__":
    inicio()