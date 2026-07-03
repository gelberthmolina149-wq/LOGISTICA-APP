from datetime import datetime

import streamlit as st

from config import RUTA_PRODUCTOS_DB, RUTA_TAREAS
from utils.procesador import cargar_json, guardar_json

ESTADOS = ["📝 Por Hacer", "🧪 En Testeo", "🚀 Escalada", "📦 Sin Stock", "❌ Cancelado"]
LINKS_INVESTIGACION = [
    ("drive", "📁 Carpeta de Drive"),
    ("biblioteca_anuncios", "📚 Biblioteca de anuncios"),
    ("competencia", "🕵️ Tienda de la competencia"),
    ("alibaba", "🇨🇳 Alibaba"),
    ("aliexpress", "🇨🇳 AliExpress"),
    ("amazon", "📦 Amazon"),
]
CHECKLIST_DEFAULT = ["Landing creada", "Creativos para testeo", "Pixel configurado", "Copy aprobado"]


def _texto_item(item):
    return item if isinstance(item, str) else item.get("texto", "")


def _hecho_item(item):
    return False if isinstance(item, str) else bool(item.get("hecho", False))


def _nuevo_producto_id(productos):
    return max([p.get("id", 0) for p in productos], default=0) + 1


def _guardar(productos):
    guardar_json(RUTA_PRODUCTOS_DB, productos)


def _render_checklist(producto, productos):
    st.markdown("**✅ Checklist**")
    checklist = producto.get("checklist", CHECKLIST_DEFAULT)
    nuevos = []
    for i, item in enumerate(checklist):
        marcado = st.checkbox(_texto_item(item), value=_hecho_item(item), key=f"chk_{producto['id']}_{i}")
        nuevos.append({"texto": _texto_item(item), "hecho": marcado})
    producto["checklist"] = nuevos

    nuevo_item = st.text_input("Agregar ítem al checklist", key=f"nuevo_chk_{producto['id']}")
    if st.button("➕ Agregar ítem", key=f"btn_chk_{producto['id']}") and nuevo_item.strip():
        producto["checklist"].append({"texto": nuevo_item.strip(), "hecho": False})
        _guardar(productos)
        st.rerun()


def _render_angulos(producto, productos):
    st.markdown("**🎯 Ángulos de venta**")
    angulos = producto.get("angulos_venta", [])
    for i, angulo in enumerate(angulos):
        texto = angulo if isinstance(angulo, str) else angulo.get("texto", "")
        resultado = angulo.get("resultado", "Sin probar") if isinstance(angulo, dict) else "Sin probar"
        c1, c2 = st.columns([3, 2])
        c1.write(texto)
        nuevo_resultado = c2.selectbox("Resultado", ["Sin probar", "✅ Funciona", "❌ No funcionó"],
                                        index=["Sin probar", "✅ Funciona", "❌ No funcionó"].index(resultado) if resultado in ["Sin probar", "✅ Funciona", "❌ No funcionó"] else 0,
                                        key=f"ang_{producto['id']}_{i}", label_visibility="collapsed")
        angulos[i] = {"texto": texto, "resultado": nuevo_resultado}
    producto["angulos_venta"] = angulos

    nuevo_angulo = st.text_input("Agregar ángulo de venta", key=f"nuevo_ang_{producto['id']}")
    if st.button("➕ Agregar ángulo", key=f"btn_ang_{producto['id']}") and nuevo_angulo.strip():
        producto["angulos_venta"].append({"texto": nuevo_angulo.strip(), "resultado": "Sin probar"})
        _guardar(productos)
        st.rerun()


def _render_copys(producto, productos):
    st.markdown("**✍️ Copys**")
    copys = producto.get("copys", [])
    for i, copy in enumerate(copys):
        texto = copy if isinstance(copy, str) else copy.get("texto", "")
        canal = copy.get("canal", "Meta") if isinstance(copy, dict) else "Meta"
        usado = copy.get("usado", False) if isinstance(copy, dict) else False
        with st.expander(f"[{canal}] {texto[:50]}..." if len(texto) > 50 else f"[{canal}] {texto}"):
            st.write(texto)
            nuevo_usado = st.checkbox("Ya utilizado", value=usado, key=f"copy_usado_{producto['id']}_{i}")
            copys[i] = {"texto": texto, "canal": canal, "usado": nuevo_usado}
    producto["copys"] = copys

    with st.form(f"nuevo_copy_{producto['id']}", clear_on_submit=True):
        canal_nuevo = st.selectbox("Canal", ["Meta", "TikTok"])
        texto_nuevo = st.text_area("Texto del copy")
        if st.form_submit_button("➕ Agregar copy") and texto_nuevo.strip():
            producto["copys"].append({"texto": texto_nuevo.strip(), "canal": canal_nuevo, "usado": False})
            _guardar(productos)
            st.rerun()


def _render_links(producto):
    st.markdown("**🔗 Materiales de investigación**")
    links = producto.get("links_investigacion", {})
    for key, label in LINKS_INVESTIGACION:
        valor = st.text_input(label, value=links.get(key, ""), key=f"link_{producto['id']}_{key}")
        links[key] = valor
    producto["links_investigacion"] = links


def _render_calculadora(producto):
    st.markdown("**🧮 Costeo**")
    c1, c2, c3 = st.columns(3)
    costo = c1.number_input("Costo del producto", min_value=0.0, value=float(producto.get("costo", 0)), step=1000.0, key=f"costo_{producto['id']}")
    precio_venta = c2.number_input("Precio de venta (publicación)", min_value=0.0, value=float(producto.get("precio_venta", 0)), step=1000.0, key=f"precio_{producto['id']}")
    flete = c3.number_input("Flete promedio", min_value=0.0, value=float(producto.get("flete_plataforma", 0)), step=500.0, key=f"flete_{producto['id']}")

    inefectividad = st.slider("Inefectividad esperada (%)", 0, 100, int(producto.get("inefectividad", 20)), key=f"inef_{producto['id']}")
    margen = precio_venta - costo - flete
    st.caption(f"Margen bruto estimado por unidad entregada: ${margen:,.0f} · Con {inefectividad}% de inefectividad proyectada.")

    producto["costo"] = costo
    producto["precio_venta"] = precio_venta
    producto["flete_plataforma"] = flete
    producto["inefectividad"] = inefectividad


def render():
    st.title("🧪 Laboratorio de Productos")

    productos = cargar_json(RUTA_PRODUCTOS_DB, [])
    tareas = cargar_json(RUTA_TAREAS, [])

    with st.expander("➕ Agregar nuevo producto"):
        with st.form("nuevo_producto", clear_on_submit=True):
            nombre = st.text_input("Nombre del producto")
            id_dropy = st.text_input("ID Dropy")
            url_dropy = st.text_input("URL Dropy")
            url_imagen = st.text_input("URL Imagen de referencia")
            info_producto = st.text_area("Info del producto (pitch de venta)")
            if st.form_submit_button("Agregar") and nombre.strip():
                productos.append({
                    "id": _nuevo_producto_id(productos),
                    "nombre": nombre.strip(),
                    "id_dropy": id_dropy.strip(),
                    "url_dropy": url_dropy.strip(),
                    "url_imagen": url_imagen.strip(),
                    "info_producto": info_producto.strip(),
                    "estado": ESTADOS[0],
                    "costo": 0, "precio_venta": 0, "flete_plataforma": 0, "inefectividad": 20,
                    "checklist": [{"texto": t, "hecho": False} for t in CHECKLIST_DEFAULT],
                    "angulos_venta": [], "copys": [], "links_investigacion": {},
                    "fecha_actualizacion": datetime.now().strftime("%Y-%m-%d %H:%M"),
                })
                _guardar(productos)
                st.success(f"Producto '{nombre}' agregado.")
                st.rerun()

    if not productos:
        st.info("No hay productos registrados todavía.")
        return

    st.subheader("📌 Kanban de Productos")
    columnas_kanban = st.columns(len(ESTADOS))
    for col, estado in zip(columnas_kanban, ESTADOS):
        with col:
            st.markdown(f"**{estado}**")
            for producto in [p for p in productos if p.get("estado") == estado]:
                st.caption(producto["nombre"])

    st.markdown("---")

    nombres = [p["nombre"] for p in productos]
    seleccionado = st.selectbox("Ver detalle de producto", nombres)
    producto = next(p for p in productos if p["nombre"] == seleccionado)

    with st.container(border=True):
        col1, col2 = st.columns([3, 1])
        col1.markdown(f"### {producto['nombre']}")
        nuevo_estado = col2.selectbox("Estado", ESTADOS, index=ESTADOS.index(producto["estado"]) if producto.get("estado") in ESTADOS else 0, key=f"estado_{producto['id']}")
        if nuevo_estado != producto.get("estado"):
            producto["estado"] = nuevo_estado
            producto["fecha_actualizacion"] = datetime.now().strftime("%Y-%m-%d %H:%M")
            _guardar(productos)

        if producto.get("url_dropy"):
            st.write(f"🔗 [Ver en Dropy]({producto['url_dropy']})")

        tareas_vinculadas = [t for t in tareas if t.get("producto_id") == producto["id"]]
        if tareas_vinculadas:
            pendientes = sum(1 for t in tareas_vinculadas if not t.get("hecha"))
            st.info(f"📋 Este producto tiene {len(tareas_vinculadas)} tarea(s) de equipo vinculada(s) ({pendientes} pendiente(s)).")

        tabs = st.tabs(["🧮 Costeo", "ℹ️ Info", "✅ Checklist", "🎯 Ángulos", "✍️ Copys", "🔗 Investigación"])
        with tabs[0]:
            _render_calculadora(producto)
        with tabs[1]:
            producto["info_producto"] = st.text_area("Pitch de venta / info del producto", value=producto.get("info_producto", ""), key=f"info_{producto['id']}", height=200)
        with tabs[2]:
            _render_checklist(producto, productos)
        with tabs[3]:
            _render_angulos(producto, productos)
        with tabs[4]:
            _render_copys(producto, productos)
        with tabs[5]:
            _render_links(producto)

        if st.button("💾 Guardar cambios", key=f"guardar_{producto['id']}"):
            producto["fecha_actualizacion"] = datetime.now().strftime("%Y-%m-%d %H:%M")
            _guardar(productos)
            st.success("Producto actualizado.")

        if st.button("🗑️ Eliminar producto", key=f"eliminar_{producto['id']}"):
            productos.remove(producto)
            _guardar(productos)
            st.rerun()
