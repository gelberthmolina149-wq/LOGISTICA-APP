import os

import pandas as pd
import streamlit as st

from config import RUTA_COBERTURA


def render(df):
    st.title("🌍 Cobertura de Transportadoras")

    archivo = st.file_uploader("Cargar archivo de cobertura (CSV: MUNICIPIO, TRANSPORTADORA)", type=["csv"])
    if archivo is not None:
        os.makedirs(os.path.dirname(RUTA_COBERTURA), exist_ok=True)
        pd.read_csv(archivo).to_csv(RUTA_COBERTURA, index=False)
        st.success("Archivo de cobertura guardado.")

    if not os.path.exists(RUTA_COBERTURA):
        st.info("Sube el archivo de cobertura maestra para habilitar el validador.")
        return

    cobertura_df = pd.read_csv(RUTA_COBERTURA)

    st.subheader("🔍 Validar cobertura")
    municipio = st.text_input("Municipio")
    transportadora = st.text_input("Transportadora")

    if municipio and transportadora:
        match = cobertura_df[cobertura_df["MUNICIPIO"].astype(str).str.upper().str.strip() == municipio.upper().strip()]
        cubre = transportadora.upper().strip() in match["TRANSPORTADORA"].astype(str).str.upper().str.strip().values
        if cubre:
            st.success(f"✅ COBERTURA: {transportadora} cubre {municipio}.")
        else:
            st.error(f"❌ SIN COBERTURA: {transportadora} no cubre {municipio}.")

    with st.expander("Ver tabla de cobertura completa"):
        st.dataframe(cobertura_df, use_container_width=True)
