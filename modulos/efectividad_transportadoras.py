import pandas as pd
import streamlit as st


def render(df):
    st.title("🔍 Efectividad de Transportadoras")
    st.caption("Busca rápido: ¿con qué transportadora me va mejor en esta ciudad o departamento?")

    if "TRANSPORTADORA" not in df.columns or "ESTATUS_BASE" not in df.columns:
        st.warning("Faltan columnas TRANSPORTADORA / ESTATUS_BASE.")
        return

    zona = st.text_input("Ciudad o Departamento")
    if not zona.strip():
        st.info("Escribe una ciudad o departamento para ver el comportamiento de tus transportadoras allí.")
        return

    zona_norm = zona.strip().upper()
    mascara = pd.Series(False, index=df.index)
    if "CIUDAD_DESTINO" in df.columns:
        mascara |= df["CIUDAD_DESTINO"].astype(str).str.upper().str.contains(zona_norm, na=False)
    if "DEPARTAMENTO_DESTINO" in df.columns:
        mascara |= df["DEPARTAMENTO_DESTINO"].astype(str).str.upper().str.contains(zona_norm, na=False)

    resultado = df[mascara]
    if resultado.empty:
        st.warning(f"No se encontraron pedidos para '{zona}'.")
        return

    resumen = resultado.groupby("TRANSPORTADORA").agg(
        total=("ESTATUS_BASE", "count"),
        entregados=("ESTATUS_BASE", lambda s: (s == "ENTREGADO").sum()),
        devoluciones=("ESTATUS_BASE", lambda s: s.isin(["DEVOLUCION", "SOLICITUD_DEVOLUCION"]).sum()),
    ).reset_index()
    resumen["% Efectividad"] = (resumen["entregados"] / resumen["total"] * 100).round(1)
    resumen["% Devolución"] = (resumen["devoluciones"] / resumen["total"] * 100).round(1)
    resumen = resumen.sort_values("% Efectividad", ascending=False)

    mejor = resumen.iloc[0]
    st.success(f"✅ Con **{mejor['TRANSPORTADORA']}** te va mejor en '{zona}': {mejor['% Efectividad']:.1f}% de efectividad.")

    st.dataframe(resumen, use_container_width=True)
