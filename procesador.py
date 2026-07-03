import pandas as pd
import os

from config import RUTA_BASE_MAESTRA

COLUMNAS_MAPEO = {
    "ID": ["ID", "ID PEDIDO", "ORDER ID"],
    "NUMERO_GUIA": ["NÚMERO GUIA", "NUMERO_GUIA", "NUMERO GUIA", "GUIA"],
    "ESTATUS": ["ESTATUS", "ESTADO", "STATUS"],
    "TIPO_ENVIO": ["TIPO DE ENVIO", "TIPO ENVIO"],
    "DEPARTAMENTO_DESTINO": ["DEPARTAMENTO DESTINO", "DEPARTAMENTO"],
    "CIUDAD_DESTINO": ["CIUDAD DESTINO", "CIUDAD"],
    "TRANSPORTADORA": ["TRANSPORTADORA", "CARRIER"],
    "TOTAL_ORDEN": ["TOTAL DE LA ORDEN", "TOTAL", "TOTAL_ORDEN"],
    "GANANCIA": ["GANANCIA", "UTILIDAD", "PROFIT"],
    "PRECIO_FLETE": ["PRECIO FLETE", "FLETE", "PRECIO_FLETE"],
    "COSTO_DEVOLUCION_FLETE": ["COSTO DEVOLUCION FLETE", "COSTO_DEVOLUCION_FLETE"],
    "PRECIO_PROVEEDOR": ["PRECIO PROVEEDOR", "PRECIO_PROVEEDOR"],
    "PRECIO_PROVEEDOR_X_CANTIDAD": ["PRECIO PROVEEDOR X CANTIDAD", "PRECIO_PROVEEDOR_X_CANTIDAD"],
    "PRODUCTO": ["PRODUCTO", "NOMBRE PRODUCTO", "ITEM"],
    "CANTIDAD": ["CANTIDAD"],
    "NOVEDAD": ["NOVEDAD"],
    "FECHA_ULTIMO_MOVIMIENTO": [
        "FECHA DE LTIMO MOVIMIENTO",
        "FECHA DE ÚLTIMO MOVIMIENTO",
        "FECHA ULTIMO MOVIMIENTO",
        "FECHA_ULTIMO_MOVIMIENTO"
    ],
    "FECHA_GUIA_GENERADA": ["FECHA GUIA GENERADA", "FECHA_GUIA_GENERADA"],
    "TELEFONO": ["TELÉFONO", "TELEFONO", "CELULAR", "PHONE"],
    "CLIENTE": ["CLIENTE", "NOMBRE CLIENTE", "NOMBRE_CLIENTE"],
    "DIRECCION": ["DIRECCION", "DIRECCIÓN", "DIRECCION DESTINO"]
}

def homologar_columnas(df):
    df_new = df.copy()
    columnas_actuales = df_new.columns.tolist()
    
    for col_estandar, variantes in COLUMNAS_MAPEO.items():
        for var in variantes:
            if var in columnas_actuales:
                df_new.rename(columns={var: col_estandar}, inplace=True)
                break
    return df_new

def convertir_numericas(df):
    df_new = df.copy()
    columnas_dinero = ["TOTAL_ORDEN", "GANANCIA", "PRECIO_FLETE", "COSTO_DEVOLUCION_FLETE", "PRECIO_PROVEEDOR", "PRECIO_PROVEEDOR_X_CANTIDAD"]
    for col in columnas_dinero:
        if col in df_new.columns:
            df_new[col] = pd.to_numeric(df_new[col], errors='coerce').fillna(0)
    return df_new

def normalizar_estatus(df):
    df_new = df.copy()
    if "ESTATUS" in df_new.columns:
        df_new["ESTATUS_ORIGINAL"] = df_new["ESTATUS"].astype(str).str.strip().str.upper()
        
        # Mapeo detallado solicitado para viñetas por separado
        mapeo_detallado = {
            'ENTREGADO': 'ENTREGADO',
            'DEVOLUCION': 'DEVOLUCION',
            'CANCELADO': 'CANCELADO',
            'RECHAZADO': 'RECHAZADO',
            'SOLICITUD DE DEVOLUCION': 'SOLICITUD_DEVOLUCION',
            'NOVEDAD': 'NOVEDAD',
            'EN REPARTO': 'EN_REPARTO',
            'EN BODEGA TRANSPORTADORA': 'EN_BODEGA_TRANSP',
            'REMANENTE / RECLAMAR EN OFICINA': 'RECLAMAR_OFICINA',
            'PENDIENTE': 'PENDIENTE_DESPACHO',
            'GUIA GENERADA': 'GUIA_GENERADA',
            'PENDIENTE DE CONFIRMACION': 'PENDIENTE_CONFIRMACION'
        }
        
        df_new["ESTATUS_BASE"] = df_new["ESTATUS_ORIGINAL"].map(mapeo_detallado).fillna("OTROS_TRANSITO")
    else:
        df_new["ESTATUS_BASE"] = "DESCONOCIDO"
    return df_new

def calcular_dias_sin_movimiento(df):
    df_new = df.copy()
    if "DIAS_SIN_MOVIMIENTO" not in df_new.columns:
        df_new["DIAS_SIN_MOVIMIENTO"] = 0
    return df_new

def guardar_en_memoria(df_nuevo, ruta_memoria=RUTA_BASE_MAESTRA):
    os.makedirs(os.path.dirname(ruta_memoria), exist_ok=True)
    
    if os.path.exists(ruta_memoria):
        try:
            df_historico = pd.read_csv(ruta_memoria, dtype={"ID": str})
            df_combinado = pd.concat([df_historico, df_nuevo], ignore_index=True)
            df_final = df_combinado.drop_duplicates(subset=["ID"], keep="last")
        except:
            df_final = df_nuevo
    else:
        df_final = df_nuevo
        
    df_final.to_csv(ruta_memoria, index=False, encoding="utf-8-sig")
    return ruta_memoria

def cargar_y_limpiar_datos(archivo):
    """Procesa un único archivo de Dropy manteniendo la compatibilidad original."""
    try:
        nombre = archivo.name.lower() if hasattr(archivo, "name") else str(archivo).lower()
        if nombre.endswith(".csv"):
            df = pd.read_csv(archivo, encoding="utf-8-sig")
        else:
            df = pd.read_excel(archivo)

        # 1. Homologar primero para que convertir_numericas encuentre las columnas correctas
        df = homologar_columnas(df)
        if "ID" not in df.columns or "ESTATUS" not in df.columns:
            return None, "El archivo no contiene las columnas mínimas ID y ESTATUS."

        # 2. Limpieza de formatos numéricos y estatus
        df = convertir_numericas(df)
        df = normalizar_estatus(df)
        df = calcular_dias_sin_movimiento(df)
        
        df['ID'] = df['ID'].astype(str).str.strip()
        
        # 3. Consolidación atómica por ID orden (Evita duplicados por items múltiples).
        # Solo agregamos las columnas que realmente vienen en el archivo, para no
        # reventar con KeyError cuando el origen no trae todas las columnas opcionales.
        posibles_columnas = {
            'NUMERO_GUIA': 'first',
            'ESTATUS_BASE': 'first',
            'TRANSPORTADORA': 'first',
            'CIUDAD_DESTINO': 'first',
            'DEPARTAMENTO_DESTINO': 'first',
            'TIPO_ENVIO': 'first',
            'FECHA_ULTIMO_MOVIMIENTO': 'first',
            'FECHA_GUIA_GENERADA': 'first',
            'PRODUCTO': 'first',
            'NOVEDAD': 'first',
            'TELEFONO': 'first',
            'CLIENTE': 'first',
            'DIRECCION': 'first',
            'TOTAL_ORDEN': 'first',
            'PRECIO_FLETE': 'first',
            'COSTO_DEVOLUCION_FLETE': 'first',
            'PRECIO_PROVEEDOR_X_CANTIDAD': 'sum',  # Sumamos el costo total del producto
            'CANTIDAD': 'sum',
            'DIAS_SIN_MOVIMIENTO': 'first',
        }
        agg_dict = {col: fn for col, fn in posibles_columnas.items() if col in df.columns}
        df_consolidado = df.groupby('ID').agg(agg_dict).reset_index()
        
        # 4. Forzamos el renombrado técnico definitivo para blindar el tablero financiero
        df_consolidado.rename(columns={'PRECIO_PROVEEDOR_X_CANTIDAD': 'COSTO_PROVEEDOR'}, inplace=True)
        
        guardar_en_memoria(df_consolidado)
        return df_consolidado, None
    except Exception as e:
        return None, f"Error en procesador: {str(e)}"

def procesar_seguimiento_diario(archivo_hoy, archivo_ayer=None):
    """Cruza el reporte de hoy contra el de ayer (o, si no se sube, contra el
    histórico persistido en RUTA_BASE_MAESTRA) y acumula los días consecutivos
    que cada guía lleva con el mismo ESTATUS_BASE. Esto evita depender de la
    'fecha de último movimiento' del reporte, que Dropy no siempre actualiza."""
    df_previo = None
    if archivo_ayer is not None:
        df_previo, err_ayer = cargar_y_limpiar_datos(archivo_ayer)
        if err_ayer:
            return None, f"Error en reporte de Ayer: {err_ayer}"
        df_previo['ID'] = df_previo['ID'].astype(str).str.strip()
    elif os.path.exists(RUTA_BASE_MAESTRA):
        try:
            df_previo = pd.read_csv(RUTA_BASE_MAESTRA, dtype={"ID": str})
        except Exception:
            df_previo = None

    df_hoy, err_hoy = cargar_y_limpiar_datos(archivo_hoy)
    if err_hoy:
        return None, f"Error en reporte de Hoy: {err_hoy}"
    df_hoy['ID'] = df_hoy['ID'].astype(str).str.strip()

    if df_previo is None or df_previo.empty:
        df_hoy['DIAS_SIN_MOVIMIENTO'] = 0
        return df_hoy, None

    columnas_previas = ['ID', 'ESTATUS_BASE']
    if 'DIAS_SIN_MOVIMIENTO' in df_previo.columns:
        columnas_previas.append('DIAS_SIN_MOVIMIENTO')

    # Cruce indexado por llave primaria ID
    df_cruce = pd.merge(
        df_hoy,
        df_previo[columnas_previas],
        on='ID',
        how='left',
        suffixes=('', '_ayer')
    )

    def calcular_estancamiento(row):
        if pd.isna(row.get('ESTATUS_BASE_ayer')):
            return 0
        if str(row['ESTATUS_BASE']) != str(row['ESTATUS_BASE_ayer']):
            return 0
        dias_previos = row.get('DIAS_SIN_MOVIMIENTO_ayer', 0)
        dias_previos = 0 if pd.isna(dias_previos) else int(dias_previos)
        return dias_previos + 1

    df_cruce['DIAS_SIN_MOVIMIENTO'] = df_cruce.apply(calcular_estancamiento, axis=1)
    if 'DIAS_SIN_MOVIMIENTO_ayer' in df_cruce.columns:
        df_cruce = df_cruce.drop(columns=['DIAS_SIN_MOVIMIENTO_ayer'])
    # Conservamos el estatus de ayer como ESTATUS_BASE_ANTERIOR para que Trazabilidad
    # pueda clasificar entradas/salidas de estado (novedad, oficina, nuevos, etc.)
    if 'ESTATUS_BASE_ayer' in df_cruce.columns:
        df_cruce = df_cruce.rename(columns={'ESTATUS_BASE_ayer': 'ESTATUS_BASE_ANTERIOR'})

    guardar_en_memoria(df_cruce.drop(columns=['ESTATUS_BASE_ANTERIOR'], errors='ignore'))
    return df_cruce, None