from datetime import datetime

import pandas as pd
import streamlit as st

from config import RUTA_NOTAS_PEDIDOS, UMBRAL_ESTANCAMIENTO_DEFAULT
from utils.procesador import cargar_json, guardar_json
from utils.ui import style_estatus_df

COLUMNAS_TABLA = ["ID", "NUMERO_GUIA", "PRODUCTO", "ESTATUS_BASE", "TRANSPORTADORA", "CIUDAD_DESTINO", "DIAS_SIN_MOVIMIENTO"]


def _cols(df):
    return [c for c in COLUMNAS_TABLA if c in df.columns]


def _descargar(df, nombre, key):
    if df.empty:
        return
    csv = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(f"💾 Descargar backup ({len(df)})", csv, nombre, "text/csv", key=key)


def _bloque_notas(df, notas):
    st.markdown("##### 📝 Notas por pedido")
    if "ID" not in df.columns or df.empty:
        st.caption("No hay pedidos para anotar en esta pestaña.")
        return

    id_sel = st.selectbox("Selecciona un ID para ver/agregar notas", sorted(df["ID"].astype(str).unique()), key=f"notas_sel_{id(df)}")
    historial_id = notas.get(id_sel, [])

    if historial_id:
        for nota in historial_id:
            st.write(f"**{nota['fecha']}** — {nota['texto']}")
    else:
        st.caption("Sin notas para este pedido.")

    nueva_nota = st.text_area("Agregar nota", key=f"nota_txt_{id(df)}")
    if st.button("Guardar nota", key=f"nota_btn_{id(df)}") and nueva_nota.strip():
        historial_id.append({"fecha": datetime.now().strftime("%d/%m %H:%M"), "texto": nueva_nota.strip()})
        notas[id_sel] = historial_id
        guardar_json(RUTA_NOTAS_PEDIDOS, notas)
        st.success("Nota guardada.")
        st.rerun()


def render(df):
    st.title("🕵️ Trazabilidad — Sin Cambios")

    if "ESTATUS_BASE_ANTERIOR" not in df.columns:
        st.info("Sube el reporte de HOY y el de AYER (o deja que se compare contra el histórico persistido) para activar la trazabilidad detallada.")
        return

    notas = cargar_json(RUTA_NOTAS_PEDIDOS, {})

    cambiaron = df[df["ESTATUS_BASE_ANTERIOR"].notna() & (df["ESTATUS_BASE"] != df["ESTATUS_BASE_ANTERIOR"])]
    sin_cambios = df[df["ESTATUS_BASE_ANTERIOR"].notna() & (df["ESTATUS_BASE"] == df["ESTATUS_BASE_ANTERIOR"])]
    nuevos = df[df["ESTATUS_BASE_ANTERIOR"].isna()]
    entraron_novedad = cambiaron[cambiaron["ESTATUS_BASE"] == "NOVEDAD"]
    salieron_novedad = cambiaron[cambiaron["ESTATUS_BASE_ANTERIOR"] == "NOVEDAD"]
    entraron_oficina = cambiaron[cambiaron["ESTATUS_BASE"] == "RECLAMAR_OFICINA"]
    salieron_oficina = cambiaron[cambiaron["ESTATUS_BASE_ANTERIOR"] == "RECLAMAR_OFICINA"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Cambiaron de estado", len(cambiaron))
    c2.metric("Sin cambios", len(sin_cambios))
    c3.metric("Pedidos nuevos", len(nuevos))
    c4.metric("Estancados 3+ días", int((pd.to_numeric(sin_cambios.get("DIAS_SIN_MOVIMIENTO", 0), errors="coerce").fillna(0) >= UMBRAL_ESTANCAMIENTO_DEFAULT).sum()))

    tabs = st.tabs([
        "🔄 Cambiaron", "⏸️ Sin Cambios", "🆕 Nuevos",
        "⚠️ → Novedad", "✅ Novedad →", "🏢 → Oficina", "✅ Oficina →",
    ])

    with tabs[0]:
        st.dataframe(style_estatus_df(cambiaron[_cols(cambiaron)]), use_container_width=True)
        _descargar(cambiaron, "cambiaron_estado.csv", "dl_cambiaron")

    with tabs[1]:
        st.warning(f"⚠️ {len(sin_cambios)} guías no tuvieron movimiento respecto al reporte anterior.")

        fc1, fc2, fc3 = st.columns(3)
        with fc1:
            nivel = st.selectbox("Nivel de urgencia", ["Todos", "Crítico (3+ días)", "Reciente (1-2 días)"])
        with fc2:
            estado_filtro = st.selectbox("Filtrar por estado", ["Todos"] + sorted(sin_cambios["ESTATUS_BASE"].dropna().unique().tolist()))
        with fc3:
            recaudo_filtro = st.selectbox("Recaudo", ["Todos", "Con recaudo", "Sin recaudo"])

        vista = sin_cambios.copy()
        dias = pd.to_numeric(vista.get("DIAS_SIN_MOVIMIENTO", 0), errors="coerce").fillna(0)
        if nivel == "Crítico (3+ días)":
            vista = vista[dias >= UMBRAL_ESTANCAMIENTO_DEFAULT]
        elif nivel == "Reciente (1-2 días)":
            vista = vista[(dias >= 1) & (dias < UMBRAL_ESTANCAMIENTO_DEFAULT)]
        if estado_filtro != "Todos":
            vista = vista[vista["ESTATUS_BASE"] == estado_filtro]
        if recaudo_filtro != "Todos" and "TOTAL_ORDEN" in vista.columns:
            vista = vista[vista["TOTAL_ORDEN"] > 0] if recaudo_filtro == "Con recaudo" else vista[vista["TOTAL_ORDEN"] == 0]

        if "PRODUCTO" in vista.columns and not vista.empty:
            with st.expander("Ver conteo por producto"):
                st.dataframe(vista.groupby("PRODUCTO").size().reset_index(name="ESTANCADOS").sort_values("ESTANCADOS", ascending=False), use_container_width=True)

        tabla_vista = vista[_cols(vista)].sort_values("DIAS_SIN_MOVIMIENTO", ascending=False)
        st.dataframe(style_estatus_df(tabla_vista), use_container_width=True)
        _descargar(vista, "guias_estancadas.csv", "dl_sin_cambios")
        _bloque_notas(vista, notas)

    with tabs[2]:
        st.dataframe(style_estatus_df(nuevos[_cols(nuevos)]), use_container_width=True)
        _descargar(nuevos, "pedidos_nuevos.csv", "dl_nuevos")

    with tabs[3]:
        st.dataframe(entraron_novedad[_cols(entraron_novedad)], use_container_width=True)
    with tabs[4]:
        st.dataframe(salieron_novedad[_cols(salieron_novedad)], use_container_width=True)
    with tabs[5]:
        st.dataframe(entraron_oficina[_cols(entraron_oficina)], use_container_width=True)
    with tabs[6]:
        st.dataframe(salieron_oficina[_cols(salieron_oficina)], use_container_width=True)
