import plotly.express as px
import streamlit as st

from config import RUTA_CRECIMIENTO
from utils.procesador import cargar_json, guardar_json


def _calcular_desde_df(df):
    if "ESTATUS_BASE" not in df.columns or "TOTAL_ORDEN" not in df.columns:
        return {"facturacion": 0, "ventas_totales": 0, "utilidad": 0, "utilidad_real": 0, "gasto_pauta": 0}
    entregados = df[df["ESTATUS_BASE"] == "ENTREGADO"]
    facturacion = df["TOTAL_ORDEN"].sum()
    ventas_totales = entregados["TOTAL_ORDEN"].sum()
    costo_proveedor = entregados["COSTO_PROVEEDOR"].sum() if "COSTO_PROVEEDOR" in entregados.columns else 0
    fletes = entregados["PRECIO_FLETE"].sum() if "PRECIO_FLETE" in entregados.columns else 0
    utilidad = ventas_totales - costo_proveedor - fletes
    return {"facturacion": facturacion, "ventas_totales": ventas_totales, "utilidad": utilidad, "utilidad_real": utilidad, "gasto_pauta": 0}


def render(df):
    st.title("📈 Crecimiento")
    st.caption("Guarda tu cierre mensual para ver la evolución de tu operación en el tiempo.")

    registros = cargar_json(RUTA_CRECIMIENTO, [])

    with st.expander("➕ Guardar mes"):
        auto = _calcular_desde_df(df)
        mes = st.text_input("Mes (formato YYYY-MM)")
        c1, c2 = st.columns(2)
        facturacion = c1.number_input("Facturación total", min_value=0.0, value=float(auto["facturacion"]), step=10000.0)
        ventas_totales = c2.number_input("Ventas totales (entregado)", min_value=0.0, value=float(auto["ventas_totales"]), step=10000.0)
        c3, c4 = st.columns(2)
        utilidad = c3.number_input("Utilidad", min_value=0.0, value=float(auto["utilidad"]), step=10000.0)
        gasto_pauta = c4.number_input("Gasto en Pauta", min_value=0.0, step=10000.0)
        utilidad_real = utilidad - gasto_pauta

        if st.button("Guardar mes") and mes.strip():
            registros = [r for r in registros if r["mes"] != mes.strip()]
            registros.append({
                "mes": mes.strip(), "facturacion": facturacion, "ventas_totales": ventas_totales,
                "utilidad": utilidad, "gasto_pauta": gasto_pauta, "utilidad_real": utilidad_real,
            })
            guardar_json(RUTA_CRECIMIENTO, registros)
            st.success(f"Mes {mes} guardado.")
            st.rerun()

    if not registros:
        st.info("Aún no has guardado ningún cierre mensual.")
        return

    registros_ordenados = sorted(registros, key=lambda r: r["mes"])
    import pandas as pd
    tabla = pd.DataFrame(registros_ordenados)

    st.dataframe(tabla, use_container_width=True)

    metricas = st.multiselect("Métricas a graficar", ["facturacion", "ventas_totales", "utilidad", "utilidad_real", "gasto_pauta"], default=["facturacion", "utilidad_real"])
    if metricas:
        fig = px.line(tabla, x="mes", y=metricas, markers=True)
        st.plotly_chart(fig, use_container_width=True)

    if len(tabla) >= 2 and "% de margen" not in tabla.columns:
        tabla["% Margen"] = (tabla["utilidad_real"] / tabla["facturacion"] * 100).round(1)
        st.caption("Catálogo público suele moverse entre 10-20% de margen real.")
        st.dataframe(tabla[["mes", "% Margen"]], use_container_width=True)
