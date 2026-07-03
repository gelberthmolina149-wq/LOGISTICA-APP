from datetime import date, datetime, timedelta

import pandas as pd
import streamlit as st

from config import RUTA_DIARIO_PAUTA, RUTA_PRODUCTOS_DB
from utils.procesador import cargar_json, guardar_json

PLATAFORMAS = ["Meta Ads", "TikTok Ads", "Google Ads", "Otra"]


def _clave_cuentas(fecha, producto):
    return f"pauta_cuentas_{fecha}_{producto}"


def render():
    st.title("📢 Diario de Pauta")
    st.caption("Registro diario del gasto publicitario por producto para saber si tus campañas son rentables.")

    registros = cargar_json(RUTA_DIARIO_PAUTA, [])
    productos = cargar_json(RUTA_PRODUCTOS_DB, [])
    nombres_productos = [p["nombre"] for p in productos] if productos else []

    st.subheader("➕ Registrar día")
    c1, c2 = st.columns(2)
    fecha_sel = c1.date_input("Fecha", value=date.today() - timedelta(days=1))
    producto_sel = c2.selectbox("Producto", nombres_productos) if nombres_productos else c2.text_input("Producto")

    if not producto_sel:
        st.info("Agrega productos en el Laboratorio de Productos para poder registrar su pauta.")
        return

    clave = _clave_cuentas(fecha_sel, producto_sel)
    if clave not in st.session_state:
        st.session_state[clave] = [{"plataforma": "Meta Ads", "cuenta": "Principal", "gasto": 0.0}]

    st.markdown("**Cuentas publicitarias**")
    for i, cuenta in enumerate(st.session_state[clave]):
        cc1, cc2, cc3 = st.columns([2, 2, 2])
        cuenta["plataforma"] = cc1.selectbox("Plataforma", PLATAFORMAS, index=PLATAFORMAS.index(cuenta["plataforma"]) if cuenta["plataforma"] in PLATAFORMAS else 0, key=f"plat_{clave}_{i}")
        cuenta["cuenta"] = cc2.text_input("Nombre de la cuenta", value=cuenta["cuenta"], key=f"cuenta_{clave}_{i}")
        cuenta["gasto"] = cc3.number_input("Gasto", min_value=0.0, value=float(cuenta["gasto"]), step=5000.0, key=f"gasto_{clave}_{i}")

    if st.button("➕ Agregar otra cuenta"):
        st.session_state[clave].append({"plataforma": "Meta Ads", "cuenta": "", "gasto": 0.0})
        st.rerun()

    gasto_total = sum(c["gasto"] for c in st.session_state[clave])
    st.metric("Gasto total del día", f"${gasto_total:,.0f}")

    c1, c2 = st.columns(2)
    ventas = c1.number_input("Ventas del día", min_value=0, step=1)
    confirmadas = c2.number_input("Ventas confirmadas", min_value=0, step=1)

    cpa_bruto = gasto_total / ventas if ventas else 0
    cpa_confirmado = gasto_total / confirmadas if confirmadas else 0

    producto_data = next((p for p in productos if p["nombre"] == producto_sel), None)
    utilidad_proyectada = 0
    if producto_data and confirmadas:
        margen_unidad = producto_data.get("precio_venta", 0) - producto_data.get("costo", 0) - producto_data.get("flete_plataforma", 0)
        inefectividad = producto_data.get("inefectividad", 20) / 100
        utilidad_proyectada = margen_unidad * confirmadas * (1 - inefectividad) - gasto_total

    c1, c2, c3 = st.columns(3)
    c1.metric("CPA bruto", f"${cpa_bruto:,.0f}")
    c2.metric("CPA confirmado", f"${cpa_confirmado:,.0f}")
    c3.metric("Utilidad proyectada", f"${utilidad_proyectada:,.0f}")

    if st.button("💾 Guardar día"):
        registros = [r for r in registros if not (r["fecha"] == str(fecha_sel) and r["producto"] == producto_sel)]
        registros.append({
            "fecha": str(fecha_sel),
            "producto": producto_sel,
            "cuentas": list(st.session_state[clave]),
            "gasto_total": gasto_total,
            "ventas": ventas,
            "confirmadas": confirmadas,
            "cpa_bruto": cpa_bruto,
            "cpa_confirmado": cpa_confirmado,
            "utilidad_proyectada": utilidad_proyectada,
        })
        guardar_json(RUTA_DIARIO_PAUTA, registros)
        st.success("Día guardado.")

    if not registros:
        return

    st.markdown("---")
    st.subheader("📊 Reporte acumulado")
    tabla = pd.DataFrame(registros)

    rango = st.radio("Rango", ["Todo", "Últimos 7 días", "Este mes"], horizontal=True)
    tabla["fecha_dt"] = pd.to_datetime(tabla["fecha"])
    if rango == "Últimos 7 días":
        tabla = tabla[tabla["fecha_dt"] >= pd.Timestamp(date.today() - timedelta(days=7))]
    elif rango == "Este mes":
        tabla = tabla[tabla["fecha_dt"].dt.month == date.today().month]

    if tabla.empty:
        st.info("No hay registros en este rango.")
        return

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Gasto en Pauta", f"${tabla['gasto_total'].sum():,.0f}")
    c2.metric("Ventas Confirmadas", int(tabla["confirmadas"].sum()))
    c3.metric("CPA Global Confirmado", f"${(tabla['gasto_total'].sum() / tabla['confirmadas'].sum() if tabla['confirmadas'].sum() else 0):,.0f}")
    c4.metric("Utilidad Proyectada", f"${tabla['utilidad_proyectada'].sum():,.0f}")

    st.markdown("**Por producto**")
    por_producto = tabla.groupby("producto").agg(
        gasto_total=("gasto_total", "sum"), ventas=("ventas", "sum"),
        confirmadas=("confirmadas", "sum"), utilidad_proyectada=("utilidad_proyectada", "sum"),
    ).reset_index()
    st.dataframe(por_producto, use_container_width=True)

    st.markdown("**Detalle por día**")
    st.dataframe(tabla[["fecha", "producto", "gasto_total", "ventas", "confirmadas", "cpa_bruto", "cpa_confirmado", "utilidad_proyectada"]].sort_values("fecha", ascending=False), use_container_width=True)
