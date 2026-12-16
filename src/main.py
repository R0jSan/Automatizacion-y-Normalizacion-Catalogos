import pandas as pd
import reglas as rg
from normalizacion import normalizar
from validacion import validar
from pathlib import Path


def inicio():
    # Armo ruta relativa al directorio raiz y las rutas hacia la carpeta donde están los archivos a leer y la carpeta donde guardo los archivos generados
    directorio_raiz = Path(__file__).resolve().parent.parent
    datos = directorio_raiz/"datos"/"catalogo_metalurgica_sucio.xlsx"
    salidas = directorio_raiz/"salidas"/"catalogo_procesado.xlsx"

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
        print("Archivo cargado exitosamente")

    # Estandarizo los campos de la tabla y elimino los registros que están exactamente duplicados y los guardo en otra tabla
    df_normalizado, df_eliminados = normalizar(df_original)

    # Valido los datos guardados en la tabla normalizada y registro observaciones
    df_validado = validar(df_normalizado)

    # Preparo carpeta
    salidas.parent.mkdir(parents=True, exist_ok=True)

    try:
        # Genero un archivo con dos hojas, guardando en cada hoja los registros procesados y en la otra los eliminados
        with pd.ExcelWriter(salidas, engine="openpyxl") as writer:
            # Columnas a exportar
            columnas = rg.CAMPOS_CATALOGO + ["estado", "observacion"]
        
            # Genero primera hoja
            df_validado[columnas].to_excel(
                writer,
                sheet_name="Catalogo_Productos_Procesados",
                index=False
            )

            # Genero la segunda hoja
            df_eliminados.to_excel(
                writer,
                sheet_name="Registros_Eliminados",
                index=False
            )
    except PermissionError:
        print(f"El archivo {salidas.name} no se pudo guardar. Cerralo y volvé a ejecutar")
        return
    print("Proceso finalizado. Archivos creados correctamente")
    print(df_validado.head(2))


if __name__== "__main__":
    inicio()