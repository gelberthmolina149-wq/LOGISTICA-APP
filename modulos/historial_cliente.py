from datetime import datetime

import streamlit as st

from config import RUTA_NOTAS_CLIENTES
from utils.procesador import cargar_json, guardar_json


def render(df):
    st.title("👥 Histórico por Cliente")

    if "TELEFONO" not in df.columns:
        st.warning("El archivo cargado no tiene columna de teléfono/celular, así que no se puede buscar por cliente.")
        return

    notas_clientes = cargar_json(RUTA_NOTAS_CLIENTES, {})

    telefono = st.text_input("📞 Número telefónico del cliente")
    if not telefono.strip():
        st.info("Escribe el teléfono del cliente para ver su historial de compras.")
        return

    telefono_norm = "".join(ch for ch in telefono if ch.isdigit())
    pedidos_cliente = df[df["TELEFONO"].astype(str).str.replace(r"\D", "", regex=True) == telefono_norm]

    if pedidos_cliente.empty:
        st.warning("No se encontraron pedidos con ese teléfono en el reporte cargado.")
        return

    total = len(pedidos_cliente)
    entregados = int((pedidos_cliente["ESTATUS_BASE"] == "ENTREGADO").sum()) if "ESTATUS_BASE" in pedidos_cliente.columns else 0
    devoluciones = int(pedidos_cliente["ESTATUS_BASE"].isin(["DEVOLUCION", "SOLICITUD_DEVOLUCION"]).sum()) if "ESTATUS_BASE" in pedidos_cliente.columns else 0
    cancelados = int((pedidos_cliente["ESTATUS_BASE"] == "CANCELADO").sum()) if "ESTATUS_BASE" in pedidos_cliente.columns else 0
    utilidad = 0
    if "TOTAL_ORDEN" in pedidos_cliente.columns and "COSTO_PROVEEDOR" in pedidos_cliente.columns:
        entregados_df = pedidos_cliente[pedidos_cliente["ESTATUS_BASE"] == "ENTREGADO"]
        utilidad = entregados_df["TOTAL_ORDEN"].sum() - entregados_df["COSTO_PROVEEDOR"].sum()

    nombre_cliente = pedidos_cliente["CLIENTE"].dropna().iloc[0] if "CLIENTE" in pedidos_cliente.columns and not pedidos_cliente["CLIENTE"].dropna().empty else "Cliente"
    st.subheader(f"📋 {nombre_cliente} — {telefono}")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Pedidos Totales", total)
    c2.metric("Entregados", entregados)
    c3.metric("Devoluciones", devoluciones)
    c4.metric("Cancelados", cancelados)
    st.metric("Utilidad Generada por este Cliente", f"${utilidad:,.0f}")

    if "DIRECCION" in pedidos_cliente.columns:
        direcciones = pedidos_cliente["DIRECCION"].dropna().unique().tolist()
        if len(direcciones) > 1:
            st.warning(f"⚠️ Este cliente ha usado {len(direcciones)} direcciones diferentes:")
        for d in direcciones:
            st.write(f"- {d}")

    columnas = [c for c in ["ID", "PRODUCTO", "ESTATUS_BASE", "TRANSPORTADORA", "CIUDAD_DESTINO", "TOTAL_ORDEN"] if c in pedidos_cliente.columns]
    st.dataframe(pedidos_cliente[columnas], use_container_width=True)

    st.markdown("---")
    st.subheader("📝 Bitácora del cliente")
    historial = notas_clientes.get(telefono_norm, [])
    for nota in historial:
        st.write(f"**{nota['fecha']}** — {nota['texto']}")
    if not historial:
        st.caption("Sin notas registradas para este cliente.")

    nueva_nota = st.text_area("Agregar nota (ej: 'suele recibir bien', 'confirmar antes de despachar')")
    if st.button("Guardar nota de cliente") and nueva_nota.strip():
        historial.append({"fecha": datetime.now().strftime("%d/%m %H:%M"), "texto": nueva_nota.strip()})
        notas_clientes[telefono_norm] = historial
        guardar_json(RUTA_NOTAS_CLIENTES, notas_clientes)
        st.success("Nota guardada.")
        st.rerun()
