from datetime import datetime

import streamlit as st

from config import RUTA_PRODUCTOS_DB
from utils.procesador import cargar_json, guardar_json


def render():
    st.title("🧮 Calculadora de Costeo")
    st.caption("Costeo rápido de un producto nuevo. Si decides venderlo, puedes crearlo directamente en el Laboratorio de Productos.")

    c1, c2, c3 = st.columns(3)
    costo = c1.number_input("Costo del producto", min_value=0.0, step=1000.0)
    margen_deseado = c2.number_input("Utilidad deseada (%)", min_value=0.0, max_value=95.0, value=20.0, step=1.0)
    flete = c3.number_input("Flete promedio", min_value=0.0, step=500.0)

    if costo > 0:
        precio_sugerido = (costo + flete) / (1 - margen_deseado / 100)
        st.metric("Precio de venta sugerido", f"${precio_sugerido:,.0f}")
        st.caption("Recuerda redondear el precio final (ej. a 65.900 o 69.900) en vez de vender con decimales exactos.")

        with st.expander("➕ Crear este producto en el Laboratorio"):
            nombre = st.text_input("Nombre del producto")
            if st.button("Crear producto") and nombre.strip():
                productos = cargar_json(RUTA_PRODUCTOS_DB, [])
                nuevo_id = max([p.get("id", 0) for p in productos], default=0) + 1
                productos.append({
                    "id": nuevo_id,
                    "nombre": nombre.strip(),
                    "estado": "📝 Por Hacer",
                    "costo": costo,
                    "precio_venta": round(precio_sugerido),
                    "flete_plataforma": flete,
                    "inefectividad": 20,
                    "checklist": [], "angulos_venta": [], "copys": [], "links_investigacion": {},
                    "fecha_actualizacion": datetime.now().strftime("%Y-%m-%d %H:%M"),
                })
                guardar_json(RUTA_PRODUCTOS_DB, productos)
                st.success(f"'{nombre}' creado en el Laboratorio de Productos con precio sugerido ${precio_sugerido:,.0f}.")
