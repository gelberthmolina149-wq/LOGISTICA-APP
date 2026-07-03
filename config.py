"""
config.py — Configuración centralizada de NeoLogis.

Todas las rutas, nombres de archivos y parámetros del sistema están aquí.
Si necesitas cambiar una ruta o nombre, solo toca este archivo.
"""

import os

# ============================================================
# DIRECTORIOS BASE
# ============================================================
RAIZ = os.path.dirname(os.path.abspath(__file__))
CARPETA_MEMORIA = os.path.join(RAIZ, "memoria")
CARPETA_DATA = os.path.join(RAIZ, "data")
CARPETA_HISTORIAL = os.path.join(RAIZ, "historial_reportes")
CARPETA_OUTPUT = os.path.join(RAIZ, "output")

# ============================================================
# ARCHIVOS DE MEMORIA
# ============================================================
RUTA_CEREBRO_MAESTRO = os.path.join(CARPETA_MEMORIA, "Cerebro_Maestro.xlsx")
RUTA_COBERTURA = os.path.join(CARPETA_MEMORIA, "Cobertura_Maestra.csv")
RUTA_PRODUCTOS_DB = os.path.join(RAIZ, "productos_db.json")
RUTA_NOTAS_PEDIDOS = os.path.join(RAIZ, "notas_pedidos.json")
RUTA_NOTAS_CLIENTES = os.path.join(RAIZ, "notas_clientes.json")

# ============================================================
# ARCHIVOS DATA (JSONs internos)
# ============================================================
RUTA_TAREAS = os.path.join(CARPETA_DATA, "tareas.json")
RUTA_SEMAFORO = os.path.join(CARPETA_DATA, "semaforo.json")
RUTA_EQUIPO = os.path.join(CARPETA_DATA, "equipo.json")
RUTA_ZONAS_EXCLUIDAS = os.path.join(CARPETA_DATA, "zonas_excluidas.json")
RUTA_IDS_EXCLUIDOS = os.path.join(CARPETA_DATA, "ids_excluidos.json")
RUTA_DIARIO_PAUTA = os.path.join(CARPETA_DATA, "diario_pauta.json")
RUTA_CRECIMIENTO = os.path.join(CARPETA_DATA, "crecimiento.json")
RUTA_BASE_MAESTRA = os.path.join(CARPETA_DATA, "base_maestra.csv")
RUTA_HISTORIAL_CARGAS = os.path.join(CARPETA_HISTORIAL, "historial_cargas.json")
RUTA_GASTOS_ADICIONALES = os.path.join(CARPETA_DATA, "gastos_adicionales.json")
RUTA_CANCELADOS_MANUAL = os.path.join(CARPETA_DATA, "cancelados_manual.json")
RUTA_GASTO_PAUTA_PRODUCTO = os.path.join(CARPETA_DATA, "gasto_pauta_producto.json")

# ============================================================
# PARÁMETROS DEL SISTEMA
# ============================================================
SHEET_MAESTRO = "Datos"
UMBRAL_ESTANCAMIENTO_DEFAULT = 3  # días sin movimiento para alerta
MONEDA_DEFAULT = "COP"
SIMBOLO_MONEDA_DEFAULT = "$"
