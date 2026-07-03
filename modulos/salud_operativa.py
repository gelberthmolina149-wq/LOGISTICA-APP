import pandas as pd
import plotly.express as px
import streamlit as st

from config import RUTA_SEMAFORO
from utils.procesador import cargar_json
from utils.ui import COLOR_EXITO, COLOR_ALERTA, COLOR_PELIGRO, style_column_df

MAPA_COLOR_ESTADO = {"🟢 Óptimo": COLOR_EXITO, "🟡 Riesgo": COLOR_ALERTA, "🔴 Crítico": COLOR_PELIGRO}

DEFAULT_UMBRALES = {"verde": 70, "amarillo": 50}
ESTADOS_TRANSITO = ["PENDIENTE_DESPACHO", "GUIA_GENERADA", "EN_BODEGA_TRANSP", "EN_REPARTO",
                    "NOVEDAD", "RECLAMAR_OFICINA", "PENDIENTE_CONFIRMACION", "OTROS_TRANSITO"]


def _clasificar(pct, umbrales):
    if pct >= umbrales["verde"]:
        return "🟢 Óptimo"
    if pct >= umbrales["amarillo"]:
        return "🟡 Riesgo"
    return "🔴 Crítico"


def _filtro_selectbox(label, opciones, key):
    return st.selectbox(label, ["Todos"] + sorted(opciones), key=key)


def render(df):
    st.title("🏥 Salud Operativa")

    if "ESTATUS_BASE" not in df.columns:
        st.warning("Faltan datos con columna ESTATUS_BASE.")
        return

    umbrales = cargar_json(RUTA_SEMAFORO, DEFAULT_UMBRALES)

    st.subheader("🔍 Filtros Operativos")
    fc1, fc2, fc3, fc4 = st.columns(4)
    with fc1:
        producto = _filtro_selectbox("Producto", df["PRODUCTO"].dropna().unique().tolist(), "so_producto") if "PRODUCTO" in df.columns else "Todos"
    with fc2:
        departamento = _filtro_selectbox("Departamento", df["DEPARTAMENTO_DESTINO"].dropna().unique().tolist(), "so_depto") if "DEPARTAMENTO_DESTINO" in df.columns else "Todos"
    with fc3:
        ciudad = _filtro_selectbox("Ciudad", df["CIUDAD_DESTINO"].dropna().unique().tolist(), "so_ciudad") if "CIUDAD_DESTINO" in df.columns else "Todos"
    with fc4:
        transportadora = _filtro_selectbox("Transportadora", df["TRANSPORTADORA"].dropna().unique().tolist(), "so_transp") if "TRANSPORTADORA" in df.columns else "Todos"

    vista = df.copy()
    if producto != "Todos":
        vista = vista[vista["PRODUCTO"] == producto]
    if departamento != "Todos":
        vista = vista[vista["DEPARTAMENTO_DESTINO"] == departamento]
    if ciudad != "Todos":
        vista = vista[vista["CIUDAD_DESTINO"] == ciudad]
    if transportadora != "Todos":
        vista = vista[vista["TRANSPORTADORA"] == transportadora]

    if vista.empty:
        st.info("No hay pedidos que coincidan con estos filtros.")
        return

    total = len(vista)
    entregados = int((vista["ESTATUS_BASE"] == "ENTREGADO").sum())
    en_transito = int(vista["ESTATUS_BASE"].isin(ESTADOS_TRANSITO).sum())
    devoluciones = int(vista["ESTATUS_BASE"].isin(["DEVOLUCION", "SOLICITUD_DEVOLUCION"]).sum())

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Pedidos Evaluados", total)
    c2.metric("Efectividad (Entregado)", f"{entregados / total * 100:.1f}%")
    c3.metric("Gestión Operativa (Tránsito)", f"{en_transito / total * 100:.1f}%")
    c4.metric("Tasa Devolución", f"{devoluciones / total * 100:.1f}%")

    st.markdown("---")

    # ============================================================
    # RECOMENDACIONES TÁCTICAS AUTOMÁTICAS
    # ============================================================
    st.subheader("💡 Recomendaciones Tácticas")
    recomendaciones = []
    if "CIUDAD_DESTINO" in vista.columns:
        por_ciudad = vista.groupby("CIUDAD_DESTINO").agg(
            total=("ESTATUS_BASE", "count"),
            entregados=("ESTATUS_BASE", lambda s: (s == "ENTREGADO").sum()),
        ).reset_index()
        por_ciudad = por_ciudad[por_ciudad["total"] >= 3]
        por_ciudad["% Efectividad"] = (por_ciudad["entregados"] / por_ciudad["total"] * 100).round(1)
        criticas = por_ciudad[por_ciudad["% Efectividad"] < umbrales["amarillo"]].sort_values("% Efectividad")
        if not criticas.empty:
            nombres = ", ".join(criticas["CIUDAD_DESTINO"].head(5).tolist())
            recomendaciones.append(f"🔴 Revisa **{nombres}**: efectividad por debajo del {umbrales['amarillo']}%.")

    if "TRANSPORTADORA" in vista.columns:
        por_transp = vista.groupby("TRANSPORTADORA").agg(
            total=("ESTATUS_BASE", "count"),
            entregados=("ESTATUS_BASE", lambda s: (s == "ENTREGADO").sum()),
        ).reset_index()
        por_transp = por_transp[por_transp["total"] >= 3]
        por_transp["% Efectividad"] = (por_transp["entregados"] / por_transp["total"] * 100).round(1)
        if not por_transp.empty:
            mejor = por_transp.sort_values("% Efectividad", ascending=False).iloc[0]
            recomendaciones.append(f"🟢 Tu mejor transportadora en esta vista es **{mejor['TRANSPORTADORA']}** con {mejor['% Efectividad']:.1f}% de efectividad.")

    if "PRODUCTO" in vista.columns:
        alertas_producto = vista[vista["ESTATUS_BASE"] == "NOVEDAD"].groupby("PRODUCTO").size().sort_values(ascending=False)
        if not alertas_producto.empty:
            top_producto = alertas_producto.index[0]
            recomendaciones.append(f"⚠️ El producto con más novedades activas es **{top_producto}** ({int(alertas_producto.iloc[0])} casos).")

    if recomendaciones:
        for rec in recomendaciones:
            st.markdown(f"- {rec}")
    else:
        st.caption("No hay suficientes datos en esta vista para generar recomendaciones (mínimo 3 pedidos por grupo).")

    st.markdown("---")

    # ============================================================
    # SEMÁFORO POR CIUDAD (o dimensión activa)
    # ============================================================
    st.subheader("🚦 Semáforo por Ciudad")
    if "CIUDAD_DESTINO" in vista.columns:
        resumen = vista.groupby("CIUDAD_DESTINO").agg(
            total=("ESTATUS_BASE", "count"),
            entregados=("ESTATUS_BASE", lambda s: (s == "ENTREGADO").sum()),
            devoluciones=("ESTATUS_BASE", lambda s: s.isin(["DEVOLUCION", "SOLICITUD_DEVOLUCION"]).sum()),
        ).reset_index()
        resumen["% Efectividad"] = (resumen["entregados"] / resumen["total"] * 100).round(1)
        resumen["% Devolución"] = (resumen["devoluciones"] / resumen["total"] * 100).round(1)
        resumen["Estado"] = resumen["% Efectividad"].apply(lambda p: _clasificar(p, umbrales))
        resumen_ordenado = resumen.sort_values("% Efectividad")
        st.dataframe(style_column_df(resumen_ordenado, "Estado", MAPA_COLOR_ESTADO), use_container_width=True)

        estado_filtro = st.radio("Filtrar por estado", ["Todos", "🔴 Crítico", "🟡 Riesgo", "🟢 Óptimo"], horizontal=True)
        if estado_filtro != "Todos":
            resumen_filtrado = resumen[resumen["Estado"] == estado_filtro]
            st.dataframe(style_column_df(resumen_filtrado, "Estado", MAPA_COLOR_ESTADO), use_container_width=True)

    st.markdown("---")

    # ============================================================
    # GRÁFICOS DE EFECTIVIDAD/DEVOLUCIÓN POR NIVEL
    # ============================================================
    st.subheader("📈 Efectividad por Nivel")
    nivel = st.selectbox("Agrupar por", [c for c in ["TRANSPORTADORA", "DEPARTAMENTO_DESTINO", "CIUDAD_DESTINO", "PRODUCTO"] if c in vista.columns])
    resumen_nivel = vista.groupby(nivel).agg(
        total=("ESTATUS_BASE", "count"),
        entregados=("ESTATUS_BASE", lambda s: (s == "ENTREGADO").sum()),
        devoluciones=("ESTATUS_BASE", lambda s: s.isin(["DEVOLUCION", "SOLICITUD_DEVOLUCION"]).sum()),
    ).reset_index()
    resumen_nivel["% Efectividad"] = (resumen_nivel["entregados"] / resumen_nivel["total"] * 100).round(1)
    resumen_nivel["% Devolución"] = (resumen_nivel["devoluciones"] / resumen_nivel["total"] * 100).round(1)
    fig = px.bar(resumen_nivel, x=nivel, y=["% Efectividad", "% Devolución"], barmode="group")
    st.plotly_chart(fig, use_container_width=True)
