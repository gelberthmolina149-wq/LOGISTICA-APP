import os
from datetime import datetime

import pandas as pd
import streamlit as st

from config import CARPETA_HISTORIAL, RUTA_HISTORIAL_CARGAS
from utils.procesador import cargar_json, guardar_json


def _kpis(df):
    if "ESTATUS_BASE" not in df.columns:
        return {}
    entregados_df = df[df["ESTATUS_BASE"] == "ENTREGADO"]
    devolucion_df = df[df["ESTATUS_BASE"].isin(["DEVOLUCION", "SOLICITUD_DEVOLUCION"])]
    ventas_entregadas = entregados_df["TOTAL_ORDEN"].sum() if "TOTAL_ORDEN" in df.columns else 0
    costo_proveedor = entregados_df["COSTO_PROVEEDOR"].sum() if "COSTO_PROVEEDOR" in df.columns else 0
    fletes_entrega = entregados_df["PRECIO_FLETE"].sum() if "PRECIO_FLETE" in df.columns else 0
    fletes_devolucion = devolucion_df["COSTO_DEVOLUCION_FLETE"].sum() if "COSTO_DEVOLUCION_FLETE" in df.columns else 0
    utilidad_neta = ventas_entregadas - costo_proveedor - fletes_entrega - fletes_devolucion
    confirmados = int((~df["ESTATUS_BASE"].isin(["PENDIENTE_CONFIRMACION", "CANCELADO", "RECHAZADO"])).sum())
    por_confirmar = int((df["ESTATUS_BASE"] == "PENDIENTE_CONFIRMACION").sum())
    return {
        "Ventas entregadas": ventas_entregadas,
        "Utilidad neta": utilidad_neta,
        "Pérdida en flete (devoluciones)": fletes_devolucion,
        "Confirmados": confirmados,
        "Por confirmar": por_confirmar,
    }


def render(df):
    st.title("📁 Historial de Cargas")

    log = cargar_json(RUTA_HISTORIAL_CARGAS, [])

    st.subheader("💾 Guardar reporte actual")
    with st.form("guardar_reporte", clear_on_submit=True):
        nombre = st.text_input("Nombre del reporte", value=f"reporte_{datetime.now().strftime('%Y-%m-%d')}")
        if st.form_submit_button("Guardar en historial") and nombre.strip():
            os.makedirs(CARPETA_HISTORIAL, exist_ok=True)
            slug = "".join(c if c.isalnum() or c in "-_" else "_" for c in nombre.strip())
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            archivo = f"{slug}_{timestamp}.csv"
            df.to_csv(os.path.join(CARPETA_HISTORIAL, archivo), index=False, encoding="utf-8-sig")
            log.append({"nombre": nombre.strip(), "archivo": archivo, "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"), "filas": len(df)})
            guardar_json(RUTA_HISTORIAL_CARGAS, log)
            st.success(f"Reporte guardado: {nombre}")
            st.rerun()

    st.markdown("---")
    st.subheader("📚 Reportes guardados")
    if not log:
        st.info("Aún no has guardado ningún reporte.")
        return

    tabla = pd.DataFrame(log)
    st.dataframe(tabla[["nombre", "fecha", "filas"]].iloc[::-1], use_container_width=True)

    for i, entrada in reversed(list(enumerate(log))):
        ruta = os.path.join(CARPETA_HISTORIAL, entrada["archivo"])
        c1, c2 = st.columns([5, 1])
        c1.write(f"**{entrada['nombre']}** — {entrada['fecha']} ({entrada['filas']} filas)")
        if os.path.exists(ruta) and c2.button("🗑️", key=f"del_hist_{i}"):
            os.remove(ruta)
            log.pop(i)
            guardar_json(RUTA_HISTORIAL_CARGAS, log)
            st.rerun()

    st.markdown("---")
    st.subheader("⚖️ Comparar Global (dos reportes guardados)")
    nombres_disponibles = [e["nombre"] for e in log]
    if len(nombres_disponibles) < 2:
        st.caption("Guarda al menos dos reportes para poder compararlos.")
        return

    c1, c2 = st.columns(2)
    anterior = c1.selectbox("Reporte anterior", nombres_disponibles, index=max(len(nombres_disponibles) - 2, 0))
    actual = c2.selectbox("Reporte actual", nombres_disponibles, index=len(nombres_disponibles) - 1)

    if st.button("Comparar"):
        entrada_ant = next(e for e in log if e["nombre"] == anterior)
        entrada_act = next(e for e in log if e["nombre"] == actual)
        df_ant = pd.read_csv(os.path.join(CARPETA_HISTORIAL, entrada_ant["archivo"]))
        df_act = pd.read_csv(os.path.join(CARPETA_HISTORIAL, entrada_act["archivo"]))

        kpis_ant, kpis_act = _kpis(df_ant), _kpis(df_act)
        if not kpis_ant or not kpis_act:
            st.warning("Alguno de los reportes no tiene columna ESTATUS_BASE.")
            return

        cols = st.columns(len(kpis_act))
        for col, (nombre_kpi, valor_act) in zip(cols, kpis_act.items()):
            valor_ant = kpis_ant.get(nombre_kpi, 0)
            delta = valor_act - valor_ant
            if "Ventas" in nombre_kpi or "Utilidad" in nombre_kpi or "Pérdida" in nombre_kpi:
                col.metric(nombre_kpi, f"${valor_act:,.0f}", f"${delta:,.0f}")
            else:
                col.metric(nombre_kpi, valor_act, delta)
