"""utils/ui.py — Sistema de diseño compartido de NeoLogis.

Un solo lugar para colores, CSS global y componentes visuales reutilizables
(tarjetas KPI, badges de estado) para que los 16 módulos se vean como un
solo producto y no como pantallas sueltas de Streamlit por defecto.
"""

import streamlit as st

COLOR_PRIMARIO = "#5B5FEF"
COLOR_EXITO = "#16A34A"
COLOR_ALERTA = "#D97706"
COLOR_PELIGRO = "#DC2626"
COLOR_INFO = "#2563EB"
COLOR_MUTED = "#6B7280"

# Color semántico por ESTATUS_BASE, reutilizado en badges y tablas
_COLOR_ESTATUS = {
    "ENTREGADO": COLOR_EXITO,
    "DEVOLUCION": COLOR_PELIGRO,
    "SOLICITUD_DEVOLUCION": COLOR_ALERTA,
    "CANCELADO": COLOR_PELIGRO,
    "RECHAZADO": COLOR_PELIGRO,
    "NOVEDAD": COLOR_ALERTA,
    "EN_REPARTO": COLOR_INFO,
    "EN_BODEGA_TRANSP": COLOR_INFO,
    "RECLAMAR_OFICINA": COLOR_ALERTA,
    "PENDIENTE_DESPACHO": COLOR_MUTED,
    "GUIA_GENERADA": COLOR_INFO,
    "PENDIENTE_CONFIRMACION": COLOR_MUTED,
    "OTROS_TRANSITO": COLOR_MUTED,
}


def color_estatus(estatus_base):
    return _COLOR_ESTATUS.get(str(estatus_base), COLOR_MUTED)


def inject_css():
    """Restyle global de los componentes nativos de Streamlit. Se llama una
    sola vez desde app.py; todos los módulos heredan el look automáticamente
    porque reutilizan st.metric, st.button, st.dataframe, st.tabs, etc."""
    st.markdown(
        f"""
        <style>
        html, body, [class*="css"] {{
            font-family: -apple-system, "Segoe UI", Roboto, Inter, sans-serif;
        }}

        /* ---------- Sidebar ---------- */
        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, #1C1F3B 0%, #2B2F5C 100%);
        }}
        [data-testid="stSidebar"] * {{
            color: #E6E7F5 !important;
        }}
        [data-testid="stSidebar"] [data-testid="stRadio"] label {{
            padding: 6px 10px;
            border-radius: 8px;
            margin-bottom: 2px;
            transition: background 0.15s ease;
        }}
        [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {{
            background: rgba(255,255,255,0.08);
        }}
        [data-testid="stSidebar"] hr {{
            border-color: rgba(255,255,255,0.15);
        }}
        [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {{
            background: rgba(255,255,255,0.06);
            border: 1px dashed rgba(255,255,255,0.3);
        }}

        /* ---------- Tarjetas KPI (st.metric) ---------- */
        [data-testid="stMetric"] {{
            background: #FFFFFF;
            border: 1px solid #E7E8F1;
            border-left: 4px solid {COLOR_PRIMARIO};
            border-radius: 12px;
            padding: 14px 16px 10px 16px;
            box-shadow: 0 1px 2px rgba(16, 24, 40, 0.04);
        }}
        [data-testid="stMetricLabel"] {{
            color: {COLOR_MUTED};
            font-weight: 600;
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.03em;
        }}
        [data-testid="stMetricValue"] {{
            color: #1C1F2E;
            font-weight: 700;
        }}

        /* ---------- Botones ---------- */
        .stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {{
            border-radius: 8px;
            font-weight: 600;
            border: 1px solid #E7E8F1;
            transition: transform 0.05s ease;
        }}
        .stButton > button:hover, .stDownloadButton > button:hover {{
            border-color: {COLOR_PRIMARIO};
            color: {COLOR_PRIMARIO};
        }}
        button[kind="primary"] {{
            background: {COLOR_PRIMARIO} !important;
            border-color: {COLOR_PRIMARIO} !important;
        }}

        /* ---------- Tablas ---------- */
        [data-testid="stDataFrame"] {{
            border-radius: 10px;
            overflow: hidden;
            border: 1px solid #E7E8F1;
        }}

        /* ---------- Expanders / Contenedores con borde ---------- */
        [data-testid="stExpander"] {{
            border-radius: 10px;
            border: 1px solid #E7E8F1 !important;
        }}
        [data-testid="stVerticalBlockBorderWrapper"] {{
            border-radius: 12px !important;
        }}

        /* ---------- Tabs tipo pill ---------- */
        [data-testid="stTabs"] button[role="tab"] {{
            border-radius: 999px;
            padding: 4px 16px;
            margin-right: 4px;
        }}
        [data-testid="stTabs"] button[aria-selected="true"] {{
            background: {COLOR_PRIMARIO};
            color: white !important;
        }}

        /* ---------- Títulos nativos (st.title / st.subheader) ---------- */
        [data-testid="stMainBlockContainer"] h1 {{
            font-weight: 800;
            padding-bottom: 10px;
            border-bottom: 3px solid {COLOR_PRIMARIO};
            margin-bottom: 20px;
        }}
        [data-testid="stMainBlockContainer"] h2 {{
            font-weight: 700;
            margin-top: 12px;
        }}
        [data-testid="stMainBlockContainer"] h3 {{
            font-weight: 700;
            color: {COLOR_MUTED};
        }}

        /* ---------- Encabezados de módulo ---------- */
        .nl-header {{
            display: flex;
            align-items: center;
            gap: 12px;
            padding-bottom: 6px;
            margin-bottom: 4px;
            border-bottom: 3px solid {COLOR_PRIMARIO};
        }}
        .nl-header-icon {{
            font-size: 1.8rem;
        }}
        .nl-header-title {{
            font-size: 1.5rem;
            font-weight: 800;
            color: #1C1F2E;
            margin: 0;
        }}
        .nl-header-subtitle {{
            color: {COLOR_MUTED};
            font-size: 0.9rem;
            margin: 0;
        }}

        /* ---------- Badges de estado ---------- */
        .nl-badge {{
            display: inline-block;
            padding: 2px 10px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
            color: white;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def header(titulo, subtitulo=None, icono="📦"):
    """Encabezado consistente de módulo. Reemplaza st.title suelto."""
    st.markdown(
        f"""
        <div class="nl-header">
            <div class="nl-header-icon">{icono}</div>
            <div>
                <p class="nl-header-title">{titulo}</p>
                {f'<p class="nl-header-subtitle">{subtitulo}</p>' if subtitulo else ''}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")


def badge(texto, color=COLOR_MUTED):
    return f'<span class="nl-badge" style="background:{color}">{texto}</span>'


def badge_estatus(estatus_base):
    return badge(str(estatus_base).replace("_", " "), color_estatus(estatus_base))


def style_estatus_df(df, columna="ESTATUS_BASE"):
    """Retorna un pandas Styler que colorea la columna de estatus, listo
    para pasarse directo a st.dataframe(...)."""
    if columna not in df.columns:
        return df

    def _fila(valor):
        return f"background-color: {color_estatus(valor)}22; font-weight: 600;"

    return df.style.map(_fila, subset=[columna])


def style_column_df(df, columna, mapa_colores, color_default=COLOR_MUTED):
    """Igual que style_estatus_df pero con un mapa de colores arbitrario
    (ej. niveles de semáforo Crítico/Riesgo/Óptimo)."""
    if columna not in df.columns:
        return df

    def _fila(valor):
        color = mapa_colores.get(valor, color_default)
        return f"background-color: {color}22; font-weight: 600;"

    return df.style.map(_fila, subset=[columna])
