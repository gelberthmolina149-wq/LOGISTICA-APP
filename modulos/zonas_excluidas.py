import streamlit as st

from config import RUTA_ZONAS_EXCLUIDAS
from utils.procesador import cargar_json, guardar_json


def render(df):
    st.title("🛑 Zonas Excluidas")
    st.caption("Municipios/ciudades a los que tu operación no envía.")

    zonas = cargar_json(RUTA_ZONAS_EXCLUIDAS, [])

    with st.form("agregar_zona", clear_on_submit=True):
        nueva = st.text_input("Agregar ciudad/municipio a excluir")
        if st.form_submit_button("Agregar") and nueva.strip():
            if nueva.strip().upper() not in [z.upper() for z in zonas]:
                zonas.append(nueva.strip().upper())
                guardar_json(RUTA_ZONAS_EXCLUIDAS, zonas)
                st.success(f"'{nueva}' agregada a zonas excluidas.")
                st.rerun()
            else:
                st.warning("Esa zona ya está en la lista.")

    st.subheader("Zonas excluidas actuales")
    if not zonas:
        st.info("No hay zonas excluidas registradas.")
    else:
        for i, zona in enumerate(zonas):
            c1, c2 = st.columns([4, 1])
            c1.write(zona)
            if c2.button("Eliminar", key=f"del_zona_excl_{i}"):
                zonas.pop(i)
                guardar_json(RUTA_ZONAS_EXCLUIDAS, zonas)
                st.rerun()

    if "CIUDAD_DESTINO" in df.columns and zonas:
        st.markdown("---")
        st.subheader("⚠️ Pedidos en zonas excluidas")
        afectados = df[df["CIUDAD_DESTINO"].astype(str).str.upper().isin(zonas)]
        if afectados.empty:
            st.success("No hay pedidos actuales en zonas excluidas.")
        else:
            st.warning(f"{len(afectados)} pedidos corresponden a zonas excluidas.")
            columnas = [c for c in ["ID", "PRODUCTO", "CIUDAD_DESTINO", "ESTATUS_BASE"] if c in afectados.columns]
            st.dataframe(afectados[columnas], use_container_width=True)
