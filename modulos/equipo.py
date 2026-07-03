import streamlit as st

from config import RUTA_EQUIPO
from utils.procesador import cargar_json, guardar_json

MODULOS_RESTRINGIBLES = [
    "Tablero (Utilidad y Finanzas)",
    "Calculadora",
    "Diario de Pauta",
    "Crecimiento",
]


def render():
    st.title("💼 Mi Equipo")
    st.caption(
        "Registra a las personas de tu equipo y qué módulos sensibles pueden ver. "
        "Nota: esta app aún no tiene login por usuario, así que estos permisos son una "
        "referencia para cuando se active la autenticación multiusuario."
    )

    equipo = cargar_json(RUTA_EQUIPO, [])

    with st.form("nuevo_miembro", clear_on_submit=True):
        c1, c2 = st.columns(2)
        nombre = c1.text_input("Nombre")
        email = c2.text_input("Correo electrónico")
        rol = st.text_input("Rol (ej. Confirmación, Novedades, Creativos)")
        permisos = st.multiselect("Módulos visibles para esta persona", MODULOS_RESTRINGIBLES, default=[])
        if st.form_submit_button("Agregar al equipo") and nombre.strip() and email.strip():
            equipo.append({"nombre": nombre.strip(), "email": email.strip(), "rol": rol.strip(), "permisos": permisos})
            guardar_json(RUTA_EQUIPO, equipo)
            st.rerun()

    if not equipo:
        st.info("No hay miembros registrados.")
        return

    for i, miembro in enumerate(equipo):
        with st.container(border=True):
            c1, c2 = st.columns([5, 1])
            c1.markdown(f"**{miembro['nombre']}** — {miembro.get('rol', 'Sin rol')}")
            c1.caption(miembro.get("email", ""))
            if miembro.get("permisos"):
                c1.caption("Ve: " + ", ".join(miembro["permisos"]))
            else:
                c1.caption("Sin acceso a módulos sensibles.")
            if c2.button("🗑️", key=f"del_miembro_{i}"):
                equipo.pop(i)
                guardar_json(RUTA_EQUIPO, equipo)
                st.rerun()
