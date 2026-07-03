import pandas as pd
import streamlit as st

from config import RUTA_IDS_EXCLUIDOS
from utils.procesador import cargar_json, guardar_json


def render(df):
    st.title("🚫 IDs Excluidos")
    st.caption("Pedidos que canceló Dropy pero que en realidad se vendieron por fuera (o viceversa). Al excluir el ID, no se cuentan como cancelados en el Tablero.")

    excluidos = cargar_json(RUTA_IDS_EXCLUIDOS, [])

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Agregar individual")
        with st.form("agregar_id_excluido", clear_on_submit=True):
            nuevo_id = st.text_input("ID de pedido")
            motivo = st.text_input("Motivo (opcional)")
            if st.form_submit_button("Agregar") and nuevo_id.strip():
                if nuevo_id.strip() not in [e["id"] for e in excluidos]:
                    excluidos.append({"id": nuevo_id.strip(), "motivo": motivo.strip()})
                    guardar_json(RUTA_IDS_EXCLUIDOS, excluidos)
                    st.success(f"ID {nuevo_id} excluido.")
                    st.rerun()
                else:
                    st.warning("Ese ID ya está excluido.")

    with c2:
        st.subheader("Carga masiva")
        archivo = st.file_uploader("Excel/CSV con columna 'ID'", type=["xlsx", "csv"], key="carga_masiva_ids")
        if archivo is not None:
            masivo = pd.read_csv(archivo) if archivo.name.lower().endswith(".csv") else pd.read_excel(archivo)
            if "ID" in masivo.columns:
                nuevos_ids = masivo["ID"].astype(str).str.strip().unique().tolist()
                existentes = {e["id"] for e in excluidos}
                agregados = 0
                for id_nuevo in nuevos_ids:
                    if id_nuevo not in existentes:
                        excluidos.append({"id": id_nuevo, "motivo": "Carga masiva"})
                        existentes.add(id_nuevo)
                        agregados += 1
                guardar_json(RUTA_IDS_EXCLUIDOS, excluidos)
                st.success(f"{agregados} IDs nuevos agregados a la exclusión.")
                st.rerun()
            else:
                st.error("El archivo debe tener una columna 'ID'.")

    st.markdown("---")
    st.subheader(f"IDs excluidos actuales ({len(excluidos)})")
    if not excluidos:
        st.info("No hay IDs excluidos registrados.")
    else:
        for i, item in enumerate(excluidos):
            c1, c2, c3 = st.columns([2, 4, 1])
            c1.write(item["id"])
            c2.write(item.get("motivo", ""))
            if c3.button("🗑️", key=f"del_id_excl_{i}"):
                excluidos.pop(i)
                guardar_json(RUTA_IDS_EXCLUIDOS, excluidos)
                st.rerun()

    if "ID" in df.columns and excluidos:
        ids_set = {e["id"] for e in excluidos}
        afectados = df[df["ID"].astype(str).isin(ids_set)]
        if not afectados.empty:
            st.markdown("---")
            st.caption(f"{len(afectados)} pedidos del reporte actual están en la lista de exclusión.")
            columnas = [c for c in ["ID", "PRODUCTO", "ESTATUS_BASE"] if c in afectados.columns]
            st.dataframe(afectados[columnas], use_container_width=True)
