import streamlit as st
import pandas as pd
import os
import sys

# Agregar raíz del proyecto al path para imports
sys.path.insert(0, os.path.dirname(__file__))

from procesador import cargar_y_limpiar_datos, procesar_seguimiento_diario
from utils.procesador import validar_columnas
from modulos import tablero, salud_operativa, historial, tareas, equipo, laboratorio, historial_cliente, semaforo, zonas_excluidas, motor_cobertura, trazabilidad

st.set_page_config(page_title="NeoLogis - BI Logística", page_icon="📦", layout="wide")

# ============================================================
# FUNCIÓN DE FILTROS — DEFINIDA ANTES DE USARSE
# ============================================================
def _aplicar_filtros_sidebar(df):
    """Agrega filtros interactivos en el sidebar y retorna el dataframe filtrado."""
    st.sidebar.markdown("---")
    st.sidebar.subheader("🔍 Filtros Globales")

    if "TRANSPORTADORA" in df.columns:
        opciones = ["Todas"] + sorted(df["TRANSPORTADORA"].dropna().unique().tolist())
        sel = st.sidebar.selectbox("Transportadora", opciones, key="filtro_trans")
        if sel != "Todas":
            df = df[df["TRANSPORTADORA"] == sel]

    if "CIUDAD_DESTINO" in df.columns:
        opciones = ["Todas"] + sorted(df["CIUDAD_DESTINO"].dropna().unique().tolist())
        sel = st.sidebar.selectbox("Ciudad Destino", opciones, key="filtro_ciudad")
        if sel != "Todas":
            df = df[df["CIUDAD_DESTINO"] == sel]

    if "ESTATUS_BASE" in df.columns:
        opciones = ["Todos"] + sorted(df["ESTATUS_BASE"].dropna().unique().tolist())
        sel = st.sidebar.selectbox("Estatus Estandarizado", opciones, key="filtro_estatus")
        if sel != "Todos":
            df = df[df["ESTATUS_BASE"] == sel]

    return df

# ============================================================
# INTERFAZ LATERAL (SIDEBAR) & NAVEGACIÓN CENTRAL
# ============================================================
st.sidebar.title("📦 NeoLogis")
st.sidebar.markdown("*Business Intelligence para Dropshipping*")
st.sidebar.markdown("---")

modulos = {
    "📊 Tablero Financiero": "tablero",
    "🕵️ Trazabilidad (Sin Cambios)": "trazabilidad",
    "🏥 Salud Operativa": "salud_operativa",
    "🚦 Semáforo por Zona": "semaforo",
    "🌍 Cobertura de Transportadoras": "motor_cobertura",
    "🛑 Zonas Excluidas": "zonas_excluidas",
    "👥 Historial por Cliente": "historial_cliente",
    "📁 Historial de Cargas": "historial",
    "🧪 Laboratorio de Productos": "laboratorio",
    "✅ Tareas del Equipo": "tareas",
    "💼 Gestión de Equipo": "equipo"
}

modulo_sel = st.sidebar.radio("Módulos del Sistema", list(modulos.keys()))
modulo_key = modulos[modulo_sel]

# ---- CONTROL DE CARGA DE ARCHIVOS DUAL MANUAL ----
st.sidebar.markdown("---")
st.sidebar.subheader("📥 Carga de Reportes")

archivo_hoy = st.sidebar.file_uploader("1. Reporte de HOY", type=["xlsx", "csv"], key="file_hoy")
archivo_ayer = st.sidebar.file_uploader("2. Reporte de AYER (Seguimiento)", type=["xlsx", "csv"], key="file_ayer")

df = None
ruta_maestra = "data/base_maestra.csv"

# Lógica inteligente de Ingesta
if archivo_hoy is not None and archivo_ayer is not None:
    df, error = procesar_seguimiento_diario(archivo_hoy, archivo_ayer)
    if error:
        st.sidebar.error(error)
        st.stop()
    else:
        st.sidebar.success(f"✅ Seguimiento diario activo: {len(df)} órdenes.")
elif archivo_hoy is not None:
    df, error = cargar_y_limpiar_datos(archivo_hoy)
    if error:
        st.sidebar.error(error)
        st.stop()
    else:
        st.sidebar.warning("⚠️ Sube el reporte de ayer para activar el algoritmo 'Sin Cambios'.")
else:
    if os.path.exists(ruta_maestra):
        try:
            df = pd.read_csv(ruta_maestra)
            st.sidebar.info("💡 Visualizando datos de la Base Maestra histórica.")
        except:
            pass

if df is None or df.empty:
    st.info("👈 Sube los reportes analíticos de Dropy (Hoy y Ayer) en la barra lateral para inicializar los motores de NeoLogis.")
    st.stop()

# Validación visual de integridad de columnas
faltantes = validar_columnas(df)
if faltantes and archivo_hoy is not None:
    with st.expander(f"⚠️ {len(faltantes)} Columnas recomendadas omitidas en el origen"):
        for msg in faltantes:
            st.write(f"- {msg}")

# Inyección de los filtros globales dinámicos
df = _aplicar_filtros_sidebar(df)

# ============================================================
# ROUTER DE ENRUTAMIENTO UNIFICADO
# ============================================================
if modulo_key == "tablero":
    tablero.render(df)

elif modulo_key == "trazabilidad":
    trazabilidad.render(df)  # Llama de forma nativa a tu nuevo módulo interactivo

elif modulo_key == "salud_operativa":
    salud_operativa.render(df)

elif modulo_key == "semaforo":
    semaforo.render(df)

elif modulo_key == "motor_cobertura":
    motor_cobertura.render(df)

elif modulo_key == "zonas_excluidas":
    zonas_excluidas.render(df)

elif modulo_key == "historial_cliente":
    historial_cliente.render(df)

elif modulo_key == "historial":
    historial.render(df)

elif modulo_key == "laboratorio":
    laboratorio.render()

elif modulo_key == "tareas":
    tareas.render()

elif modulo_key == "equipo":
    equipo.render()