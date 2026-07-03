import streamlit as st

from config import RUTA_SEMAFORO
from utils.procesador import cargar_json, guardar_json

DEFAULT_UMBRALES = {"verde": 70, "amarillo": 50}


def _mejor_transportadora(df, departamento, ciudad):
    """Sugerencia automática: transportadora con mayor % de entrega para esa zona."""
    if "TRANSPORTADORA" not in df.columns or "ESTATUS_BASE" not in df.columns:
        return None
    subset = df.copy()
    if departamento and "DEPARTAMENTO_DESTINO" in subset.columns:
        subset = subset[subset["DEPARTAMENTO_DESTINO"] == departamento]
    if ciudad and "CIUDAD_DESTINO" in subset.columns:
        subset = subset[subset["CIUDAD_DESTINO"] == ciudad]
    if subset.empty:
        return None
    resumen = subset.groupby("TRANSPORTADORA").agg(
        total=("ESTATUS_BASE", "count"),
        entregados=("ESTATUS_BASE", lambda s: (s == "ENTREGADO").sum()),
    )
    resumen = resumen[resumen["total"] >= 2]
    if resumen.empty:
        return None
    resumen["pct"] = resumen["entregados"] / resumen["total"]
    return resumen["pct"].idxmax()


def render(df):
    st.title("🚦 Mi Semáforo")
    st.caption("Registro manual de qué transportadora usar por departamento/ciudad. Es general para toda tu operación (no por producto).")

    semaforo = cargar_json(RUTA_SEMAFORO, {"verde": 70, "amarillo": 50, "zonas": []})
    zonas = semaforo.get("zonas", [])

    with st.form("nueva_zona_semaforo"):
        c1, c2, c3 = st.columns(3)
        departamento = c1.text_input("Departamento")
        ciudad = c2.text_input("Ciudad")
        transportadoras_disp = sorted(df["TRANSPORTADORA"].dropna().unique().tolist()) if "TRANSPORTADORA" in df.columns else []
        transportadora = c3.selectbox("Transportadora recomendada", transportadoras_disp) if transportadoras_disp else c3.text_input("Transportadora recomendada")

        if departamento and ciudad:
            sugerida = _mejor_transportadora(df, departamento, ciudad)
            if sugerida:
                st.caption(f"💡 Sugerencia según Salud Operativa: **{sugerida}** es la más efectiva en esa zona.")

        if st.form_submit_button("Guardar en semáforo") and departamento.strip() and ciudad.strip() and transportadora:
            zonas = [z for z in zonas if not (z["departamento"].upper() == departamento.upper() and z["ciudad"].upper() == ciudad.upper())]
            zonas.append({"departamento": departamento.strip().upper(), "ciudad": ciudad.strip().upper(), "transportadora": transportadora})
            semaforo["zonas"] = zonas
            guardar_json(RUTA_SEMAFORO, semaforo)
            st.success("Zona guardada.")
            st.rerun()

    st.subheader("Zonas registradas")
    if not zonas:
        st.info("Aún no has registrado zonas en tu semáforo.")
    else:
        for i, zona in enumerate(zonas):
            c1, c2 = st.columns([4, 1])
            c1.write(f"**{zona['ciudad']}** ({zona['departamento']}) → {zona['transportadora']}")
            if c2.button("🗑️", key=f"del_zona_{i}"):
                zonas.pop(i)
                semaforo["zonas"] = zonas
                guardar_json(RUTA_SEMAFORO, semaforo)
                st.rerun()
