import os

import pandas as pd
import plotly.express as px
import streamlit as st

from config import (
    RUTA_BASE_MAESTRA,
    RUTA_CANCELADOS_MANUAL,
    RUTA_GASTOS_ADICIONALES,
    RUTA_GASTO_PAUTA_PRODUCTO,
)
from utils.procesador import cargar_json, guardar_json
from utils.ui import style_estatus_df

ESCENARIOS_ENTREGA = [100, 90, 80, 70, 60, 50]
ESTADOS_DESCARGABLES = {
    "Pendiente de confirmación": ["PENDIENTE_CONFIRMACION"],
    "Guía generada": ["GUIA_GENERADA"],
    "Novedad": ["NOVEDAD"],
    "Reclamar en oficina": ["RECLAMAR_OFICINA"],
    "En tránsito (bodega + reparto)": ["EN_BODEGA_TRANSP", "EN_REPARTO", "OTROS_TRANSITO"],
}
ESTADOS_ACTIVOS = [
    "PENDIENTE_DESPACHO", "GUIA_GENERADA", "EN_BODEGA_TRANSP", "EN_REPARTO",
    "NOVEDAD", "RECLAMAR_OFICINA", "PENDIENTE_CONFIRMACION", "OTROS_TRANSITO",
]


def _money(valor):
    return f"${valor:,.0f}"


def _tabla_por_producto(df, mascara=None):
    if "PRODUCTO" not in df.columns:
        return None
    base = df[mascara] if mascara is not None else df
    if base.empty:
        return pd.DataFrame(columns=["PRODUCTO", "PEDIDOS", "% DEL TOTAL"])
    resumen = base.groupby("PRODUCTO").size().reset_index(name="PEDIDOS")
    resumen["% DEL TOTAL"] = (resumen["PEDIDOS"] / len(base) * 100).round(1)
    return resumen.sort_values("PEDIDOS", ascending=False)


def _aplicar_cancelados_manual(df, cancelados_manual):
    """Suma cancelados declarados manualmente (fuera de Dropy) al conteo global."""
    extra_global = cancelados_manual.get("global", 0)
    extra_por_producto = cancelados_manual.get("por_producto", {})
    return extra_global, extra_por_producto


def render(df):
    st.title("📊 Tablero Financiero")

    cancelados_manual = cargar_json(RUTA_CANCELADOS_MANUAL, {"global": 0, "por_producto": {}})
    gastos_adicionales = cargar_json(RUTA_GASTOS_ADICIONALES, [])
    gasto_pauta_producto = cargar_json(RUTA_GASTO_PAUTA_PRODUCTO, {})

    tiene_estatus = "ESTATUS_BASE" in df.columns
    total = len(df)

    # ============================================================
    # 1. TOTAL DE PEDIDOS / GUÍAS / UNIDADES POR PRODUCTO
    # ============================================================
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Total Pedidos", total)
        with st.expander("Ver por producto"):
            tabla = _tabla_por_producto(df)
            st.dataframe(tabla, use_container_width=True) if tabla is not None else st.caption("Sin columna PRODUCTO.")

    with c2:
        mascara_guia = df["NUMERO_GUIA"].notna() & (df["NUMERO_GUIA"].astype(str).str.strip() != "") if "NUMERO_GUIA" in df.columns else None
        total_guias = int(mascara_guia.sum()) if mascara_guia is not None else 0
        st.metric("Total Guías Generadas", total_guias)
        with st.expander("Ver por producto"):
            tabla = _tabla_por_producto(df, mascara_guia) if mascara_guia is not None else None
            st.dataframe(tabla, use_container_width=True) if tabla is not None else st.caption("Sin columna NUMERO_GUIA.")

    with c3:
        if "CANTIDAD" in df.columns:
            total_unidades = int(pd.to_numeric(df["CANTIDAD"], errors="coerce").fillna(0).sum())
        else:
            total_unidades = total
        st.metric("Unidades Vendidas", total_unidades)
        with st.expander("Ver por producto"):
            if "PRODUCTO" in df.columns and "CANTIDAD" in df.columns:
                unidades = df.groupby("PRODUCTO")["CANTIDAD"].apply(
                    lambda s: pd.to_numeric(s, errors="coerce").fillna(0).sum()
                ).reset_index(name="UNIDADES").sort_values("UNIDADES", ascending=False)
                st.dataframe(unidades, use_container_width=True)
            else:
                st.caption("Sin columnas PRODUCTO/CANTIDAD.")

    st.markdown("---")

    # ============================================================
    # 2. ESTADOS OPERATIVOS Y % DE CONFIRMACIÓN / RECHAZO / CANCELACIÓN
    # ============================================================
    entregados = int((df["ESTATUS_BASE"] == "ENTREGADO").sum()) if tiene_estatus else 0
    devoluciones = int(df["ESTATUS_BASE"].isin(["DEVOLUCION", "SOLICITUD_DEVOLUCION"]).sum()) if tiene_estatus else 0
    rechazados = int((df["ESTATUS_BASE"] == "RECHAZADO").sum()) if tiene_estatus else 0
    cancelados_archivo = int((df["ESTATUS_BASE"] == "CANCELADO").sum()) if tiene_estatus else 0

    extra_global, extra_por_producto = _aplicar_cancelados_manual(df, cancelados_manual)
    cancelados_total = cancelados_archivo + extra_global + sum(extra_por_producto.values())
    en_transito = max(total - entregados - devoluciones - cancelados_archivo - rechazados, 0)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Entregados", entregados)
    c2.metric("En Tránsito", en_transito)
    c3.metric("Devoluciones", devoluciones)
    pct_cancelacion = (cancelados_total / total * 100) if total else 0
    c4.metric("Cancelados", cancelados_total, f"{pct_cancelacion:.1f}%")

    with st.expander("⚙️ Ajustar cancelados manualmente (para operaciones que no suben cancelados a Dropy)"):
        st.caption("Si tu operación cancela pedidos por fuera de Dropy (Lucy, Pancake, WhatsApp), regístralos aquí para que la tasa de cancelación sea real.")
        nuevo_global = st.number_input("Cancelados manuales (global)", min_value=0, value=int(cancelados_manual.get("global", 0)), step=1)
        if st.button("Guardar cancelados globales"):
            cancelados_manual["global"] = nuevo_global
            guardar_json(RUTA_CANCELADOS_MANUAL, cancelados_manual)
            st.success("Actualizado.")
            st.rerun()

        if "PRODUCTO" in df.columns:
            productos = sorted(df["PRODUCTO"].dropna().unique().tolist())
            if productos:
                prod_sel = st.selectbox("Producto", productos, key="cancel_prod_sel")
                valor_actual = int(extra_por_producto.get(prod_sel, 0))
                nuevo_valor = st.number_input("Cancelados manuales de este producto", min_value=0, value=valor_actual, step=1, key="cancel_prod_val")
                if st.button("Guardar cancelados por producto"):
                    extra_por_producto[prod_sel] = nuevo_valor
                    cancelados_manual["por_producto"] = extra_por_producto
                    guardar_json(RUTA_CANCELADOS_MANUAL, cancelados_manual)
                    st.success("Actualizado.")
                    st.rerun()

    col1, col2, col3 = st.columns(3)
    pct_confirmacion = ((total - rechazados - cancelados_total) / total * 100) if total else 0
    pct_rechazo = (rechazados / total * 100) if total else 0
    pct_devolucion = (devoluciones / total * 100) if total else 0
    col1.metric("% Confirmación", f"{pct_confirmacion:.1f}%")
    col2.metric("% Rechazo", f"{pct_rechazo:.1f}%")
    col3.metric("% Devolución", f"{pct_devolucion:.1f}%")

    st.markdown("---")

    # ============================================================
    # 3. ESTADOS DESCARGABLES (para asignar a quien confirma / hace logística)
    # ============================================================
    st.subheader("📋 Estados de Pedidos")
    if tiene_estatus:
        cols = st.columns(len(ESTADOS_DESCARGABLES))
        for col, (nombre, estados) in zip(cols, ESTADOS_DESCARGABLES.items()):
            mascara = df["ESTATUS_BASE"].isin(estados)
            subset = df[mascara]
            with col:
                st.metric(nombre, len(subset))
                if not subset.empty:
                    csv = subset.to_csv(index=False).encode("utf-8-sig")
                    st.download_button("💾 Descargar", csv, f"{nombre.lower().replace(' ', '_')}.csv", "text/csv", key=f"dl_{nombre}")
    else:
        st.info("Sube un archivo con columna ESTATUS para ver el desglose por estado.")

    st.markdown("---")

    # ============================================================
    # 4. PEDIDOS ESTANCADOS
    # ============================================================
    if "DIAS_SIN_MOVIMIENTO" in df.columns:
        estancados = df[pd.to_numeric(df["DIAS_SIN_MOVIMIENTO"], errors="coerce").fillna(0) >= 3]
        st.subheader("🕵️ Pedidos Estancados (3+ días sin cambio de estado)")
        st.metric("Guías Estancadas", len(estancados))
        if not estancados.empty:
            columnas = [c for c in ["ID", "NUMERO_GUIA", "PRODUCTO", "ESTATUS_BASE", "TRANSPORTADORA", "CIUDAD_DESTINO", "DIAS_SIN_MOVIMIENTO"] if c in estancados.columns]
            tabla_estancados = estancados[columnas].sort_values("DIAS_SIN_MOVIMIENTO", ascending=False)
            st.dataframe(style_estatus_df(tabla_estancados), use_container_width=True)
        st.markdown("---")

    # ============================================================
    # 5. FINANZAS PROYECTADAS (escenarios de % de entrega sobre lo activo)
    # ============================================================
    st.subheader("💰 Finanzas Proyectadas")
    if tiene_estatus and "TOTAL_ORDEN" in df.columns:
        activos = df[df["ESTATUS_BASE"].isin(ESTADOS_ACTIVOS)]
        facturacion_total = df["TOTAL_ORDEN"].sum()
        anticipado = df.loc[df["ESTATUS_BASE"].isin(ESTADOS_ACTIVOS + ["ENTREGADO"]), "TOTAL_ORDEN"].sum() if "TOTAL_ORDEN" in df.columns else 0

        costo_proveedor_activos = activos["COSTO_PROVEEDOR"].sum() if "COSTO_PROVEEDOR" in activos.columns else 0
        flete_activos = activos["PRECIO_FLETE"].sum() if "PRECIO_FLETE" in activos.columns else 0
        recaudo_activos = activos["TOTAL_ORDEN"].sum()
        utilidad_100 = recaudo_activos - costo_proveedor_activos - flete_activos

        c1, c2 = st.columns(2)
        c1.metric("Facturación Total", _money(facturacion_total))
        c2.metric("Anticipado (con guía activa o entregado)", _money(anticipado))

        st.caption("Utilidad proyectada de lo que aún está en movimiento, según % de efectividad esperado:")
        cols = st.columns(len(ESCENARIOS_ENTREGA))
        for col, pct in zip(cols, ESCENARIOS_ENTREGA):
            col.metric(f"{pct}% entrega", _money(utilidad_100 * pct / 100))
    else:
        st.info("Faltan columnas ESTATUS_BASE / TOTAL_ORDEN para proyectar finanzas.")

    st.markdown("---")

    # ============================================================
    # 6. FINANZAS REALES (lo ya movido) + GASTOS ADICIONALES
    # ============================================================
    st.subheader("💵 Finanzas Reales")
    if tiene_estatus and "TOTAL_ORDEN" in df.columns:
        recaudo = df.loc[df["ESTATUS_BASE"] == "ENTREGADO", "TOTAL_ORDEN"].sum()
        costo_proveedor = df.loc[df["ESTATUS_BASE"] == "ENTREGADO", "COSTO_PROVEEDOR"].sum() if "COSTO_PROVEEDOR" in df.columns else 0
        fletes_entregas = df.loc[df["ESTATUS_BASE"] == "ENTREGADO", "PRECIO_FLETE"].sum() if "PRECIO_FLETE" in df.columns else 0
        fletes_transito = df.loc[df["ESTATUS_BASE"].isin(ESTADOS_ACTIVOS), "PRECIO_FLETE"].sum() if "PRECIO_FLETE" in df.columns else 0
        fletes_devolucion = df.loc[df["ESTATUS_BASE"].isin(["DEVOLUCION", "SOLICITUD_DEVOLUCION"]), "COSTO_DEVOLUCION_FLETE"].sum() if "COSTO_DEVOLUCION_FLETE" in df.columns else 0
        sin_recaudo = df.loc[(df["ESTATUS_BASE"].isin(ESTADOS_ACTIVOS)) & (df.get("TOTAL_ORDEN", 0) == 0)].shape[0]

        ganancia_neta_real = recaudo - costo_proveedor - fletes_entregas - fletes_transito - fletes_devolucion

        with st.expander("Ver desglose", expanded=True):
            st.write(f"Ventas totales (entregado): {_money(recaudo)}")
            st.write(f"Pagado a proveedor: {_money(costo_proveedor)}")
            st.write(f"Fletes de entregas: {_money(fletes_entregas)}")
            st.write(f"Fletes en tránsito: {_money(fletes_transito)}")
            st.write(f"Fletes en devolución: {_money(fletes_devolucion)}")
            st.write(f"Pedidos activos sin recaudo: {sin_recaudo}")

        gasto_publicitario = st.number_input("Gasto publicitario total (se descuenta de la utilidad)", min_value=0.0, value=0.0, step=10000.0)

        st.caption("Gastos adicionales (nómina, herramientas, apps, etc.)")
        with st.form("nuevo_gasto_adicional", clear_on_submit=True):
            gc1, gc2 = st.columns([3, 1])
            nombre_gasto = gc1.text_input("Concepto")
            valor_gasto = gc2.number_input("Valor", min_value=0.0, step=10000.0)
            if st.form_submit_button("➕ Agregar gasto") and nombre_gasto.strip():
                gastos_adicionales.append({"concepto": nombre_gasto.strip(), "valor": valor_gasto})
                guardar_json(RUTA_GASTOS_ADICIONALES, gastos_adicionales)
                st.rerun()

        total_gastos_adicionales = 0.0
        for i, gasto in enumerate(gastos_adicionales):
            gc1, gc2, gc3 = st.columns([3, 1, 1])
            gc1.write(gasto["concepto"])
            gc2.write(_money(gasto["valor"]))
            if gc3.button("🗑️", key=f"del_gasto_{i}"):
                gastos_adicionales.pop(i)
                guardar_json(RUTA_GASTOS_ADICIONALES, gastos_adicionales)
                st.rerun()
            total_gastos_adicionales += gasto["valor"]

        utilidad_final = ganancia_neta_real - gasto_publicitario - total_gastos_adicionales

        c1, c2, c3 = st.columns(3)
        c1.metric("Ganancia Neta Real", _money(ganancia_neta_real))
        c2.metric("Gastos (Pauta + Adicionales)", _money(gasto_publicitario + total_gastos_adicionales))
        c3.metric("Utilidad Final", _money(utilidad_final))
    else:
        st.info("Faltan columnas ESTATUS_BASE / TOTAL_ORDEN para calcular finanzas reales.")

    st.markdown("---")

    # ============================================================
    # 7. RENTABILIDAD POR PRODUCTO
    # ============================================================
    st.subheader("🏆 Rentabilidad por Producto")
    if "PRODUCTO" in df.columns and tiene_estatus:
        entregados_df = df[df["ESTATUS_BASE"] == "ENTREGADO"]
        if not entregados_df.empty:
            agg = {"ID": "count"}
            if "TOTAL_ORDEN" in df.columns:
                agg["TOTAL_ORDEN"] = "sum"
            if "COSTO_PROVEEDOR" in df.columns:
                agg["COSTO_PROVEEDOR"] = "sum"
            if "PRECIO_FLETE" in df.columns:
                agg["PRECIO_FLETE"] = "sum"

            rentabilidad = entregados_df.groupby("PRODUCTO").agg(agg).rename(columns={"ID": "ENTREGADOS"}).reset_index()
            rentabilidad["UTILIDAD"] = (
                rentabilidad.get("TOTAL_ORDEN", 0) - rentabilidad.get("COSTO_PROVEEDOR", 0) - rentabilidad.get("PRECIO_FLETE", 0)
            )
            rentabilidad["GASTO_PAUTA"] = rentabilidad["PRODUCTO"].map(lambda p: gasto_pauta_producto.get(p, 0))
            rentabilidad["UTILIDAD_NETA"] = rentabilidad["UTILIDAD"] - rentabilidad["GASTO_PAUTA"]

            st.dataframe(rentabilidad.sort_values("UTILIDAD_NETA", ascending=False), use_container_width=True)

            with st.expander("✏️ Registrar gasto de pauta por producto"):
                producto_sel = st.selectbox("Producto", rentabilidad["PRODUCTO"].tolist(), key="pauta_prod_sel")
                valor_actual = float(gasto_pauta_producto.get(producto_sel, 0))
                nuevo_valor = st.number_input("Gasto de pauta", min_value=0.0, value=valor_actual, step=10000.0, key="pauta_prod_val")
                if st.button("Guardar gasto de pauta"):
                    gasto_pauta_producto[producto_sel] = nuevo_valor
                    guardar_json(RUTA_GASTO_PAUTA_PRODUCTO, gasto_pauta_producto)
                    st.rerun()
        else:
            st.info("Aún no hay pedidos entregados para calcular rentabilidad.")
    else:
        st.info("Sube un archivo con columna PRODUCTO para ver rentabilidad por producto.")

    st.markdown("---")

    # ============================================================
    # 8. COMPARATIVO DE TRANSPORTADORAS
    # ============================================================
    if "TRANSPORTADORA" in df.columns and tiene_estatus:
        st.subheader("🚚 Comparativo de Transportadoras")
        resumen_transp = df.groupby("TRANSPORTADORA").agg(
            total=("ESTATUS_BASE", "count"),
            entregados=("ESTATUS_BASE", lambda s: (s == "ENTREGADO").sum()),
            devoluciones=("ESTATUS_BASE", lambda s: s.isin(["DEVOLUCION", "SOLICITUD_DEVOLUCION"]).sum()),
        ).reset_index()
        resumen_transp["% Efectividad"] = (resumen_transp["entregados"] / resumen_transp["total"] * 100).round(1)
        resumen_transp["% Devolución"] = (resumen_transp["devoluciones"] / resumen_transp["total"] * 100).round(1)
        fig = px.bar(resumen_transp, x="TRANSPORTADORA", y=["% Efectividad", "% Devolución"], barmode="group")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # ============================================================
    # 9. DESCARGA DE REPORTE RESUMEN + RESET
    # ============================================================
    csv_resumen = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button("💾 Descargar reporte completo", csv_resumen, "reporte_tablero.csv", "text/csv")

    with st.expander("⚙️ Configuración del Sistema"):
        st.warning("Esto borra la base maestra persistida en disco.")
        if st.button("🗑️ Reiniciar Base de Datos"):
            if os.path.exists(RUTA_BASE_MAESTRA):
                os.remove(RUTA_BASE_MAESTRA)
            st.success("Base de datos reiniciada. Vuelve a subir tus reportes.")
            st.rerun()

    st.subheader("Vista previa de datos")
    st.dataframe(style_estatus_df(df), use_container_width=True)
