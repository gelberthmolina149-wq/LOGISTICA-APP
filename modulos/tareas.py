from datetime import date, datetime

import streamlit as st

from config import RUTA_PRODUCTOS_DB, RUTA_TAREAS
from utils.procesador import cargar_json, guardar_json


def render():
    st.title("✅ Tareas del Equipo")

    tareas = cargar_json(RUTA_TAREAS, [])
    productos = cargar_json(RUTA_PRODUCTOS_DB, [])
    nombres_productos = {p["id"]: p["nombre"] for p in productos}

    with st.form("nueva_tarea", clear_on_submit=True):
        descripcion = st.text_input("Nueva tarea")
        c1, c2 = st.columns(2)
        responsable = c1.text_input("Responsable")
        fecha_entrega = c2.date_input("Fecha de entrega", value=date.today())
        producto_id = None
        if productos:
            opciones = ["(ninguno)"] + [p["nombre"] for p in productos]
            seleccion = st.selectbox("Vincular a producto del Laboratorio (opcional)", opciones)
            if seleccion != "(ninguno)":
                producto_id = next(p["id"] for p in productos if p["nombre"] == seleccion)

        if st.form_submit_button("Agregar tarea") and descripcion.strip():
            tareas.append({
                "descripcion": descripcion.strip(),
                "responsable": responsable.strip(),
                "fecha_entrega": str(fecha_entrega),
                "producto_id": producto_id,
                "hecha": False,
                "fecha_creacion": datetime.now().strftime("%Y-%m-%d %H:%M"),
            })
            guardar_json(RUTA_TAREAS, tareas)
            st.rerun()

    if not tareas:
        st.info("No hay tareas registradas.")
        return

    filtro = st.radio("Mostrar", ["Pendientes", "Completadas", "Todas"], horizontal=True)
    if filtro == "Pendientes":
        vista = [t for t in tareas if not t.get("hecha")]
    elif filtro == "Completadas":
        vista = [t for t in tareas if t.get("hecha")]
    else:
        vista = tareas

    for tarea in vista:
        i = tareas.index(tarea)
        producto_nombre = nombres_productos.get(tarea.get("producto_id"))
        etiqueta = tarea["descripcion"]
        if tarea.get("responsable"):
            etiqueta += f" — {tarea['responsable']}"
        if tarea.get("fecha_entrega"):
            etiqueta += f" (entrega: {tarea['fecha_entrega']})"
        if producto_nombre:
            etiqueta += f" 🔗 {producto_nombre}"

        col1, col2 = st.columns([5, 1])
        hecha = col1.checkbox(etiqueta, value=tarea.get("hecha", False), key=f"tarea_{i}")
        if hecha != tarea.get("hecha", False):
            tareas[i]["hecha"] = hecha
            guardar_json(RUTA_TAREAS, tareas)
            st.rerun()
        if col2.button("🗑️", key=f"del_tarea_{i}"):
            tareas.pop(i)
            guardar_json(RUTA_TAREAS, tareas)
            st.rerun()
