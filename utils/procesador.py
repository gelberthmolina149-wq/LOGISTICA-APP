import json
import os

from config import CARPETA_DATA, CARPETA_HISTORIAL, CARPETA_MEMORIA, CARPETA_OUTPUT

COLUMNAS_RECOMENDADAS = [
    "NUMERO_GUIA",
    "TRANSPORTADORA",
    "CIUDAD_DESTINO",
    "DEPARTAMENTO_DESTINO",
    "TOTAL_ORDEN",
    "PRECIO_FLETE",
    "COSTO_DEVOLUCION_FLETE",
    "COSTO_PROVEEDOR",
    "PRODUCTO",
]


def validar_columnas(df):
    """Retorna una lista de mensajes por cada columna recomendada ausente en df."""
    return [
        f"Columna '{col}' no encontrada en el archivo de origen."
        for col in COLUMNAS_RECOMENDADAS
        if col not in df.columns
    ]


def asegurar_carpetas():
    for carpeta in (CARPETA_DATA, CARPETA_MEMORIA, CARPETA_HISTORIAL, CARPETA_OUTPUT):
        os.makedirs(carpeta, exist_ok=True)


def cargar_json(ruta, default):
    asegurar_carpetas()
    if not os.path.exists(ruta):
        return default
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return default


def guardar_json(ruta, data):
    asegurar_carpetas()
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
