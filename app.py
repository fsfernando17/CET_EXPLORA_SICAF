from concurrent.futures import ThreadPoolExecutor
import datetime
import hmac
import unicodedata
import numpy as np
import pandas as pd
import streamlit as st
from streamlit_gsheets import GSheetsConnection

st.set_page_config(
    page_title="SIGAF · C.E.T. Explora",
    page_icon="🧸",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==============================================================================
# SISTEMA DE DISEÑO EDITORIAL — C.E.T. EXPLORA (TOKENS Y ESTILOS UI)
# ==============================================================================
def inyectar_sistema_diseno():
    st.markdown(
        """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

:root {
    --bg-canvas: #F8F7F4;
    --bg-surface: #FFFFFF;
    --bg-sidebar: #F2EFE9;
    --bg-subtle: #F4F1EA;
    --border-hairline: #E6E2DA;
    --border-strong: #D3CEC3;
    --brand-primary: #1E4D5C;
    --brand-primary-hover: #163A46;
    --brand-accent: #C86D44;
    --brand-sage: #2E6F56;
    --brand-slate-blue: #2B5B84;
    --brand-amber: #A16207;
    --brand-danger: #B43C3C;
    --ink-primary: #1C2529;
    --ink-secondary: #5A676E;
    --ink-muted: #849198;
    --radius-sm: 8px;
    --radius-md: 12px;
    --radius-lg: 16px;
    --shadow-card: 0 1px 3px rgba(24, 39, 44, 0.04), 0 1px 2px rgba(24, 39, 44, 0.02);
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: var(--ink-primary);
}

.stApp {
    background-color: var(--bg-canvas);
}

/* Evita parpadeos y repintados pesados durante actualizaciones */
[data-stale="true"] {
    opacity: 1 !important;
    transition: none !important;
}

header[data-testid="stHeader"] {
    background-color: #F8F7F4;
}

footer {
    visibility: hidden;
}

.block-container {
    padding-top: 3.85rem !important;
    padding-bottom: 3rem !important;
    max-width: 1440px;
}

h1, h2, h3, h4 {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    color: var(--ink-primary) !important;
    letter-spacing: -0.02em;
}

/* Sidebar institucional */
section[data-testid="stSidebar"] {
    background-color: var(--bg-sidebar);
    border-right: 1px solid var(--border-hairline);
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 2rem !important;
}

/* Barra de navegación por pestañas con botones táctiles (idénticos a los botones inferiores) */
div[data-testid="stHorizontalBlock"]:has(button[kind="primary"]),
div[data-testid="stHorizontalBlock"]:has(button[kind="secondary"]) {
    align-items: stretch;
}

.stButton > button {
    white-space: nowrap !important;
    transition: all 0.15s ease !important;
}

/* Botones táctiles independientes */
.stButton > button,
.stFormSubmitButton > button {
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.87rem !important;
    border-radius: var(--radius-sm) !important;
    padding: 0.58rem 1.05rem !important;
    box-shadow: 0 1px 2px rgba(16, 24, 40, 0.06) !important;
}

.stFormSubmitButton > button,
.stButton > button[kind="primary"] {
    background-color: var(--brand-primary) !important;
    color: #FFFFFF !important;
    border: 1px solid var(--brand-primary) !important;
}

.stFormSubmitButton > button:hover,
.stButton > button[kind="primary"]:hover {
    background-color: var(--brand-primary-hover) !important;
    border-color: var(--brand-primary-hover) !important;
}

.stButton > button[kind="secondary"] {
    background-color: var(--bg-surface) !important;
    color: var(--brand-primary) !important;
    border: 1.5px solid var(--border-strong) !important;
}

.stButton > button[kind="secondary"]:hover {
    background-color: #EDF4F6 !important;
    border-color: var(--brand-primary) !important;
    color: var(--brand-primary-hover) !important;
}

/* Inputs, Selectbox, DateInput y TimeInput */
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div,
div[data-baseweb="base-input"] {
    background-color: var(--bg-surface) !important;
    border-color: var(--border-strong) !important;
    border-radius: var(--radius-sm) !important;
}

div[data-baseweb="input"] > div:focus-within,
div[data-baseweb="select"] > div:focus-within {
    border-color: var(--brand-primary) !important;
    box-shadow: 0 0 0 2px rgba(30, 77, 92, 0.14) !important;
}

/* Tags en Multiselect (días de semana) */
span[data-baseweb="tag"] {
    background-color: #E7F0F3 !important;
    color: var(--brand-primary) !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
}

/* Formularios como tarjetas limpias */
div[data-testid="stForm"] {
    background-color: var(--bg-surface);
    border: 1px solid var(--border-hairline);
    border-top: 3px solid var(--brand-primary);
    border-radius: var(--radius-md);
    padding: 1.25rem 1.35rem;
    box-shadow: var(--shadow-card);
}

/* Tablas y DataFrames */
div[data-testid="stDataFrame"] {
    background-color: var(--bg-surface);
    border: 1px solid var(--border-hairline);
    border-radius: var(--radius-md);
    padding: 0.25rem;
    box-shadow: var(--shadow-card);
}

hr {
    border-color: var(--border-hairline) !important;
    margin: 1.25rem 0 !important;
}

/* Componentes HTML personalizados */
.explora-topbar {
    display: flex;
    flex-direction: column;
    gap: 0.3rem;
    padding-bottom: 0.25rem;
}

.explora-kicker {
    display: inline-block;
    width: fit-content;
    font-size: 0.74rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #A84A24 !important;
    background-color: #F4E6DD;
    border: 1px solid #E8CDBE;
    padding: 0.22rem 0.65rem;
    border-radius: 6px;
}

.explora-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.72rem;
    font-weight: 800;
    color: var(--ink-primary);
    line-height: 1.2;
    margin: 0.15rem 0 0 0;
}

.explora-subtitle {
    font-size: 0.88rem;
    color: var(--ink-secondary);
    margin: 0;
}

.kpi-card {
    background-color: var(--bg-surface);
    border: 1px solid var(--border-hairline);
    border-top: 3px solid var(--accent-color, #1E4D5C);
    border-radius: var(--radius-md);
    padding: 1rem 1.15rem;
    box-shadow: var(--shadow-card);
    height: 100%;
}

.kpi-label {
    font-size: 0.76rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--ink-secondary);
    margin-bottom: 0.4rem;
}

.kpi-value {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.65rem;
    font-weight: 800;
    font-variant-numeric: tabular-nums;
    color: var(--ink-primary);
    line-height: 1.15;
    margin-bottom: 0.3rem;
}

.kpi-sub {
    font-size: 0.79rem;
    color: var(--ink-muted);
    font-weight: 500;
}

.section-header {
    margin: 0.35rem 0 0.85rem 0;
}

.section-header-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.12rem;
    font-weight: 700;
    color: var(--ink-primary);
    margin: 0;
}

.section-header-desc {
    font-size: 0.83rem;
    color: var(--ink-secondary);
    margin: 0.15rem 0 0 0;
}

.surface-panel {
    background-color: var(--bg-surface);
    border: 1px solid var(--border-hairline);
    border-radius: var(--radius-md);
    padding: 1.15rem 1.25rem;
    box-shadow: var(--shadow-card);
    margin-bottom: 0.85rem;
}

.action-banner {
    background-color: #EDF4F6;
    border: 1px solid #C8DCE2;
    border-left: 4px solid var(--brand-primary);
    border-radius: var(--radius-sm);
    padding: 0.65rem 1rem;
    margin-bottom: 0.75rem;
    font-size: 0.92rem;
    font-weight: 700;
    color: var(--brand-primary);
}

.stage-card {
    background-color: var(--bg-surface);
    border: 1px solid var(--border-hairline);
    border-left: 4px solid var(--stage-color, #1E4D5C);
    border-radius: var(--radius-md);
    padding: 0.95rem 1.1rem;
    box-shadow: var(--shadow-card);
    height: 100%;
    margin-bottom: 0.75rem;
}

.stage-badge {
    display: inline-block;
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    padding: 0.16rem 0.5rem;
    border-radius: 999px;
    background-color: var(--bg-subtle);
    color: var(--ink-secondary);
    margin-bottom: 0.45rem;
}

.stage-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 0.98rem;
    font-weight: 700;
    color: var(--ink-primary);
    margin-bottom: 0.25rem;
}

.stage-meta {
    font-size: 0.8rem;
    color: var(--ink-secondary);
    line-height: 1.45;
}

.staff-card {
    background-color: var(--bg-surface);
    border: 1px solid var(--border-hairline);
    border-top: 3.5px solid var(--staff-accent, #1E4D5C);
    border-radius: var(--radius-md);
    padding: 1.25rem 1.35rem;
    box-shadow: var(--shadow-card);
    margin-bottom: 1rem;
    height: 100%;
}

.staff-card-top {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 0.75rem;
    margin-bottom: 0.55rem;
}

.staff-name {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.02rem;
    font-weight: 700;
    color: var(--ink-primary);
    line-height: 1.3;
}

.staff-badge {
    font-size: 0.7rem;
    font-weight: 700;
    padding: 0.22rem 0.62rem;
    border-radius: 999px;
    white-space: nowrap;
    letter-spacing: 0.03em;
}

.staff-role-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.5rem;
    padding-bottom: 0.75rem;
    margin-bottom: 0.8rem;
    border-bottom: 1px solid var(--border-hairline);
}

.staff-role {
    font-size: 0.86rem;
    font-weight: 700;
    color: var(--brand-primary);
    letter-spacing: 0.01em;
}

.staff-salary-pill {
    font-size: 0.8rem;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
    color: #1E4D5C;
    background-color: #EDF4F6;
    border: 1px solid #D5E5EA;
    padding: 0.2rem 0.6rem;
    border-radius: 6px;
}

.staff-section-label {
    font-size: 0.69rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--ink-muted);
    margin-bottom: 0.45rem;
}

.staff-personal-list {
    display: flex;
    flex-direction: column;
    gap: 0.42rem;
    font-size: 0.83rem;
    color: var(--ink-secondary);
    margin-bottom: 0.85rem;
}

.staff-contract-box {
    background-color: var(--bg-canvas);
    border: 1px solid var(--border-hairline);
    border-radius: var(--radius-sm);
    padding: 0.75rem 0.9rem;
    display: flex;
    flex-direction: column;
    gap: 0.44rem;
    font-size: 0.82rem;
    color: var(--ink-secondary);
}

.staff-row-item {
    display: flex;
    align-items: baseline;
    gap: 0.4rem;
    line-height: 1.45;
}

.staff-row-item strong {
    color: var(--ink-primary);
    font-weight: 600;
    min-width: 78px;
    flex-shrink: 0;
}

.progress-row {
    margin-bottom: 0.9rem;
}

.progress-row:last-child {
    margin-bottom: 0;
}

.progress-row-top {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    font-size: 0.84rem;
    margin-bottom: 0.32rem;
}

.progress-track {
    width: 100%;
    height: 8px;
    background-color: #ECE8DF;
    border-radius: 999px;
    overflow: hidden;
}

.progress-fill {
    height: 100%;
    border-radius: 999px;
}

.alert-item {
    padding: 0.65rem 0.85rem;
    border-radius: var(--radius-sm);
    border-left: 3px solid var(--alert-color, #1E4D5C);
    background-color: var(--alert-bg, #F4F1EA);
    margin-bottom: 0.55rem;
    font-size: 0.83rem;
    line-height: 1.4;
}

.login-brand-box {
    background-color: var(--bg-surface);
    border: 1px solid var(--border-hairline);
    border-top: 4px solid var(--brand-primary);
    border-radius: var(--radius-lg);
    padding: 1.6rem 1.75rem 1.2rem 1.75rem;
    box-shadow: 0 8px 24px rgba(24, 39, 44, 0.06);
    margin-bottom: 0.75rem;
}
</style>
""",
        unsafe_allow_html=True,
    )


def render_kpi_card(titulo, valor, subtexto="", acento="#1E4D5C"):
    html = (
        f'<div class="kpi-card" style="--accent-color: {acento};">'
        f'<div class="kpi-label">{titulo}</div>'
        f'<div class="kpi-value">{valor}</div>'
        f'<div class="kpi-sub">{subtexto}</div>'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def render_section_header(titulo, descripcion=""):
    desc_html = f'<p class="section-header-desc">{descripcion}</p>' if descripcion else ""
    html = (
        f'<div class="section-header">'
        f'<h3 class="section-header-title">{titulo}</h3>'
        f'{desc_html}'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def render_action_banner(texto):
    st.markdown(f'<div class="action-banner">{texto}</div>', unsafe_allow_html=True)


def recargar_app(mensaje_exito=None, forzar_gsheets=False):
    if mensaje_exito:
        st.session_state["_toast_msg"] = mensaje_exito
    st.session_state.pop("_datos_sistema_mem", None)
    if forzar_gsheets:
        st.session_state.pop("_sheets_mem", None)
        st.session_state["_forzar_sync_gsheets"] = True
        st.session_state["_trabajadores_edad_synced"] = False
        st.cache_data.clear()
    try:
        st.rerun(scope="app")
    except TypeError:
        st.rerun()


inyectar_sistema_diseno()


def verificar_acceso():
    if st.session_state.get("autenticado", False):
        return True

    st.write("")
    st.write("")
    _, col_center, _ = st.columns([1.2, 1.4, 1.2])
    with col_center:
        st.markdown(
            '<div class="login-brand-box">'
            '<span class="explora-kicker">Centro de Estimulación Temprana</span>'
            '<h2 style="margin: 0.45rem 0 0.35rem 0; font-size: 1.55rem;">SIGAF · Explora</h2>'
            '<p style="margin: 0; font-size: 0.86rem; color: #5A676E;">'
            'Sistema Integral de Gestión Académica, Financiera y de Personal'
            '</p>'
            '</div>',
            unsafe_allow_html=True,
        )

        with st.form("login_explora"):
            usuario = st.text_input("Usuario institucional", placeholder="Ingresa tu usuario")
            contrasena = st.text_input("Contraseña", type="password", placeholder="••••••••")
            ingresar = st.form_submit_button("Iniciar sesión", type="primary", use_container_width=True)

        if ingresar:
            try:
                sec_usuario = str(st.secrets["auth"]["usuario"]).strip()
                sec_clave = str(st.secrets["auth"]["contrasena"])
            except Exception:
                st.error("No se encontraron las credenciales en st.secrets['auth']. Configura usuario y contraseña.")
                st.stop()

            usuario_ok = hmac.compare_digest(usuario.strip(), sec_usuario)
            clave_ok = hmac.compare_digest(contrasena, sec_clave)
            if usuario_ok and clave_ok:
                st.session_state["autenticado"] = True
                st.rerun()
            else:
                st.error("Usuario o contraseña incorrectos.")

    st.stop()


verificar_acceso()

with st.sidebar:
    st.markdown(
        '<div style="padding: 0.25rem 0 0.75rem 0;">'
        '<span class="explora-kicker">Plataforma Institucional</span>'
        '<div style="font-family: \'Plus Jakarta Sans\', sans-serif; font-size: 1.25rem; font-weight: 800; color: #1C2529; margin-top: 0.45rem;">'
        'C.E.T. Explora'
        '</div>'
        '<div style="font-size: 0.8rem; color: #5A676E; margin-top: 0.2rem; line-height: 1.4;">'
        'Control Académico, Caja, Catálogo y Planilla'
        '</div>'
        '</div>',
        unsafe_allow_html=True,
    )
    st.divider()
    hoy_sidebar = datetime.date.today()
    st.caption(f"Fecha operativa: **{hoy_sidebar.strftime('%d/%m/%Y')}**")
    st.caption("Base de datos: **Google Sheets en vivo**")
    st.write("")
    if st.button(
        "Sincronizar datos",
        type="primary",
        use_container_width=True,
        help="Recarga los últimos cambios desde Google Sheets",
    ):
        recargar_app("Datos sincronizados con Google Sheets.", forzar_gsheets=True)
    if st.button("Cerrar sesión", use_container_width=True):
        st.session_state["autenticado"] = False
        st.session_state.pop("_sheets_mem", None)
        st.session_state.pop("_datos_sistema_mem", None)
        st.rerun()

conn = st.connection("gsheets", type=GSheetsConnection)
_fragment = getattr(st, "fragment", None) or getattr(
    st, "experimental_fragment", lambda fn: fn
)

# ==============================================================================
# CATÁLOGO PEDAGÓGICO Y ESTRUCTURA DE PROGRAMAS — EXPLORA
# ==============================================================================
PROGRAMAS_EXPLORA_DEFAULT = pd.DataFrame(
    [
        ("EXPLORA BABY", "4 A 11 MESES", "CON ACOMPAÑAMIENTO", 1, "Estimulación sensorial y motriz temprana con apoderado"),
        ("EXPLORA KIDS", "1 A 2 AÑOS", "CON ACOMPAÑAMIENTO", 2, "Desarrollo psicomotor, lenguaje inicial y socialización con apoderado"),
        ("EXPLORA JUNIOR", "2 A 3 AÑOS", "CON ACOMPAÑAMIENTO", 3, "Autonomía progresiva, juego simbólico y pre-grafomotricidad con apoderado"),
        ("EXPLORA PRE KINDER", "2 A 3 AÑOS", "INDEPENDIENTE", 4, "Aprestamiento integral independiente previo a educación inicial"),
        ("EXPLORA PRE INICIAL", "3 A 4 AÑOS", "INDEPENDIENTE", 5, "Preparación integral independiente previa a educación inicial (modalidad lunes a viernes o interdiario)"),
    ],
    columns=["PROGRAMA", "RANGO_EDAD", "MODALIDAD", "ORDEN_ETAPA", "DESCRIPCION"],
)

LISTA_PROGRAMAS_BASE = PROGRAMAS_EXPLORA_DEFAULT["PROGRAMA"].tolist()
MODALIDADES_PROGRAMA_OPCIONES = [
    "CON ACOMPAÑAMIENTO",
    "INDEPENDIENTE",
    "COMPLETA",
    "POR DIAS",
    "REGULAR (LUNES A VIERNES)",
    "INTERDIARIO",
]
DIAS_SEMANA_OPCIONES = ["LU", "MA", "MI", "JU", "VI", "SA", "DO"]

# Esquema exacto de las hojas en Google Sheets (BD_SICAF_EXPLORA / BASE DE DATOS EXPLORA)
# Alineado exactamente con las columnas A..S de la hoja ALUMNOS (incluyendo MODALIDAD en Col K,
# SECCION en Col L, FECHA INGRESO en Col R y MESES PAUSADOS en Col S) + preservación dinámica de columnas extra
ALUMNOS_ROW1_GROUPS = [
    "DATOS DEL APODERADO", "", "", "",
    "DATOS DEL MENOR", "", "", "", "", "", "", "", "", "", "", "", "", "", "",
]
ALUMNOS_ROW2_HEADERS = [
    "DNI", "APELLIDOS", "NOMBRES", "CELULAR",
    "DNI", "APELLIDOS", "NOMBRES", "FECHA DE NACIMIENTO", "EDAD",
    "PROGRAMA", "MODALIDAD", "SECCION", "ESTADO ACADEMICO",
    "FRECUENCIA PAGO", "CUOTA PACTADA", "CUOTAS A PAGAR", "FECHA PRIMER PAGO",
    "FECHA INGRESO", "MESES PAUSADOS",
]
ALUMNOS_COLS_INTERNAS = [
    "DNI_APODERADO", "APELLIDOS_APODERADO", "NOMBRES_APODERADO", "CELULAR_APODERADO",
    "DNI_MENOR", "APELLIDOS_MENOR", "NOMBRES_MENOR", "FECHA_NACIMIENTO", "EDAD",
    "PROGRAMA", "MODALIDAD", "SECCION", "ESTADO_ACADEMICO",
    "FRECUENCIA_PAGO", "CUOTA_PACTADA", "CUOTAS_A_PAGAR", "FECHA_PRIMER_PAGO",
    "FECHA_INGRESO", "MESES_PAUSADOS",
]

HISTORIAL_COLS_SHEET = [
    "DNI", "APELLIDOS", "NOMBRES", "PROGRAMA", "ESTADO DEL PROGRAMA", "FECHA REGISTRO"
]
PAGOS_COLS_SHEET = [
    "FECHA", "DNI", "APELLIDOS", "NOMBRES", "METODO", "MONTO PAGADO", "DESCUENTO", "CONCEPTO"
]
CATALOGO_COLS_SHEET = [
    "PROGRAMA", "RANGO DE EDAD", "MODALIDAD", "TURNO", "DIAS", "HORARIO",
    "SECCION", "DOCENTE", "AUXILIAR", "AMBIENTE", "FECHA INICIO", "FECHA TERMINO", "ESTADO"
]
TRABAJADORES_COLS_SHEET = [
    "DNI", "APELLIDOS", "NOMBRES", "CELULAR", "FORMACIÓN ACADÉMICA", "FECHA DE NACIMIENTO", "EDAD"
]
LABORAL_COLS_SHEET = [
    "DNI", "APELLIDOS", "NOMBRES", "MODALIDAD CONTRACTUAL", "CARGO", "REMUNERACIÓN PERCIBIDA",
    "FECHA INGRESO", "DIAS LABORALES", "HORARIO", "FECHA DE SALIDA", "DURACIÓN DEL CONTRATO "
]

_ESTILOS_ACADEMICO = {
    "CULMINADO": "background-color: #DCFCE7; color: #166534; font-weight: 600;",
    "EN CURSO": "background-color: #FEF3C7; color: #92400E; font-weight: 600;",
    "POR INICIAR": "background-color: #E0F2FE; color: #075985; font-weight: 600;",
    "EN RESERVA": "background-color: #FFEDD5; color: #9A3412; font-weight: 600;",
    "RETIRADO": "background-color: #FEE2E2; color: #991B1B; font-weight: 600;",
}

_ESTILOS_FINANCIERO = {
    "AL DÍA": "background-color: #DCFCE7; color: #166534; font-weight: 600;",
    "AL DIA": "background-color: #DCFCE7; color: #166534; font-weight: 600;",
    "MATRICULADO": "background-color: #D1FAE5; color: #065F46; font-weight: 600;",
    "ADELANTADO": "background-color: #DBEAFE; color: #1E40AF; font-weight: 600;",
    "PENDIENTE PAGO": "background-color: #FEF3C7; color: #92400E; font-weight: 600;",
    "ATRASADO": "background-color: #FEE2E2; color: #991B1B; font-weight: 600;",
    "RETIRADO": "background-color: #F1F5F9; color: #475569; font-weight: 600;",
}

_ESTILOS_CATALOGO = {
    "ACTIVO": "background-color: #DCFCE7; color: #166534; font-weight: 600;",
    "PROGRAMADO": "background-color: #E0F2FE; color: #075985; font-weight: 600;",
    "TERMINADO": "background-color: #F1F5F9; color: #475569; font-weight: 600;",
    "VIGENTE": "background-color: #DCFCE7; color: #166534; font-weight: 600;",
    "FINALIZADO": "background-color: #F1F5F9; color: #475569; font-weight: 600;",
}


# ==============================================================================
# UTILIDADES DE LIMPIEZA, FECHAS, EDAD Y ESTILOS
# ==============================================================================
def normalizar_texto(texto):
    s = str(texto or "").strip().upper()
    return "".join(
        c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn"
    )


def limpiar_dni(valor):
    s = str(valor or "").strip()
    if s.endswith(".0"):
        s = s[:-2]
    s = s.strip().upper()
    if not s or s in ("NAN", "NONE", "NAT", "NULL"):
        return ""
    if s.isdigit():
        return s.zfill(8)
    return s


def formatear_dias_seleccionados(dias_lista):
    if not dias_lista:
        return ""
    ordenados = [d for d in DIAS_SEMANA_OPCIONES if d in dias_lista]
    extras = [d for d in dias_lista if d not in DIAS_SEMANA_OPCIONES]
    return " - ".join(ordenados + extras)


def parsear_dias_guardados(dias_str):
    txt = normalizar_texto(dias_str)
    if not txt:
        return []
    tokens = [t.strip() for t in txt.replace(",", "-").replace("/", "-").split("-") if t.strip()]
    if len(tokens) == 2 and tokens[0] in DIAS_SEMANA_OPCIONES and tokens[1] in DIAS_SEMANA_OPCIONES:
        i1 = DIAS_SEMANA_OPCIONES.index(tokens[0])
        i2 = DIAS_SEMANA_OPCIONES.index(tokens[1])
        if i2 > i1 + 1 and tokens[0] == "LU" and tokens[1] in ("VI", "SA"):
            return DIAS_SEMANA_OPCIONES[i1 : i2 + 1]
    return [t for t in tokens if t in DIAS_SEMANA_OPCIONES]


def formatear_hora_12h(t_val):
    if t_val is None:
        return ""
    hora_12 = t_val.hour % 12 or 12
    sufijo = "AM" if t_val.hour < 12 else "PM"
    return f"{hora_12}:{t_val.minute:02d} {sufijo}"


def formatear_rango_horario(h_inicio, h_fin):
    if h_inicio is None or h_fin is None:
        return ""
    return f"{formatear_hora_12h(h_inicio)} A {formatear_hora_12h(h_fin)}"


def parsear_rango_horario(horario_str, default_ini=datetime.time(9, 0), default_fin=datetime.time(13, 0)):
    txt = normalizar_texto(horario_str)
    if not txt:
        return default_ini, default_fin
    partes = [p.strip() for p in txt.split(" A ") if p.strip()]
    if len(partes) != 2:
        partes = [p.strip() for p in txt.split("-") if p.strip()]
    if len(partes) != 2:
        return default_ini, default_fin

    def _parse_single_time(s):
        for fmt in ("%I:%M %p", "%I:%M%p", "%H:%M"):
            try:
                return datetime.datetime.strptime(s.strip(), fmt).time()
            except ValueError:
                continue
        return None

    t1 = _parse_single_time(partes[0])
    t2 = _parse_single_time(partes[1])
    return (t1 or default_ini), (t2 or default_fin)


def construir_indice_busqueda(df, columnas):
    partes = []
    for col in columnas:
        if col in df.columns:
            partes.append(df[col].fillna("").astype(str).map(normalizar_texto))
    if not partes:
        return pd.Series("", index=df.index)
    res = partes[0]
    for p in partes[1:]:
        res = res + " " + p
    return res


def limpiar_moneda_serie(serie):
    def _parse_val(val):
        if pd.isna(val):
            return 0.0
        if isinstance(val, (int, float, np.integer, np.floating)):
            return 0.0 if np.isnan(val) or np.isinf(val) else float(val)
        s = str(val).replace("S/.", "").replace("S/", "").strip()
        if s.upper() in ("", "NAN", "NONE", "NAT"):
            return 0.0
        if "," in s and "." not in s:
            s = s.replace(",", ".")
        elif "," in s and "." in s:
            s = s.replace(".", "").replace(",", ".")
        try:
            num = float(s)
            return 0.0 if np.isnan(num) or np.isinf(num) else num
        except Exception:
            return 0.0

    return serie.map(_parse_val).astype(float)


def parsear_fecha_segura(val):
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return None
    if val is pd.NaT:
        return None
    if isinstance(val, (tuple, list)):
        val = val[0] if len(val) > 0 else None
        if val is None:
            return None
    if isinstance(val, datetime.datetime):
        return val.date()
    if isinstance(val, datetime.date):
        return val
    s = str(val).strip()
    if s.upper() in ("", "NAN", "NAT", "NONE", "NULL"):
        return None
    s_date = s.split(" ")[0].strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d"):
        try:
            return datetime.datetime.strptime(s_date, fmt).date()
        except ValueError:
            continue
    try:
        ts = pd.to_datetime(s, dayfirst=True, errors="coerce")
        return None if pd.isna(ts) else ts.date()
    except Exception:
        return None


def formatear_fecha_iso(val):
    f = parsear_fecha_segura(val)
    return f.strftime("%Y-%m-%d") if f is not None else ""


def normalizar_columna_fecha_serie(serie):
    return serie.map(formatear_fecha_iso).astype(str)


def calcular_edad_menor(fecha_nac_val, hoy=None):
    f_nac = parsear_fecha_segura(fecha_nac_val)
    if f_nac is None:
        return ""
    hoy = hoy or datetime.date.today()
    if f_nac > hoy:
        return "0 MESES"
    meses_tot = (hoy.year - f_nac.year) * 12 + (hoy.month - f_nac.month)
    if hoy.day < f_nac.day:
        meses_tot -= 1
    meses_tot = max(0, meses_tot)
    if meses_tot < 12:
        return f"{meses_tot} {'MES' if meses_tot == 1 else 'MESES'}"
    anios = meses_tot // 12
    meses_rest = meses_tot % 12
    if meses_rest == 0:
        return f"{anios} {'AÑO' if anios == 1 else 'AÑOS'}"
    return f"{anios}A {meses_rest}M"


def calcular_edad_adulto(fecha_nac_val, hoy=None):
    f_nac = parsear_fecha_segura(fecha_nac_val)
    if f_nac is None:
        return 0
    hoy = hoy or datetime.date.today()
    edad = hoy.year - f_nac.year - ((hoy.month, hoy.day) < (f_nac.month, f_nac.day))
    return max(0, int(edad))


def sugerir_programa_por_edad(fecha_nac_val):
    f_nac = parsear_fecha_segura(fecha_nac_val)
    if f_nac is None:
        return "EXPLORA BABY"
    hoy = datetime.date.today()
    meses = (hoy.year - f_nac.year) * 12 + (hoy.month - f_nac.month)
    if hoy.day < f_nac.day:
        meses -= 1
    if meses < 12:
        return "EXPLORA BABY"
    if meses < 24:
        return "EXPLORA KIDS"
    if meses < 36:
        return "EXPLORA JUNIOR"
    return "EXPLORA PRE INICIAL"


def calcular_duracion_contrato(fecha_ing_val, fecha_sal_val):
    f_ini = parsear_fecha_segura(fecha_ing_val)
    f_fin = parsear_fecha_segura(fecha_sal_val)
    if f_ini is None:
        return ""
    if f_fin is None:
        return "INDETERMINADO / VIGENTE"
    if f_fin < f_ini:
        return "REVISAR FECHAS"
    dias = (f_fin - f_ini).days
    meses = round(dias / 30.0, 1)
    if meses >= 1:
        meses_fmt = int(meses) if float(meses).is_integer() else meses
        return f"{meses_fmt} MESES ({dias} DÍAS)"
    return f"{dias} DÍAS"


def estilizar_estado_academico(val):
    return _ESTILOS_ACADEMICO.get(str(val).strip().upper(), "")


def estilizar_estado_financiero(val):
    return _ESTILOS_FINANCIERO.get(str(val).strip().upper(), "")


def estilizar_estado_catalogo(val):
    return _ESTILOS_CATALOGO.get(str(val).strip().upper(), "")


def formatear_numero_limpio(val):
    if pd.isna(val):
        return ""
    if isinstance(val, (int, np.integer)):
        return f"{int(val)}"
    if isinstance(val, (float, np.floating)):
        if float(val).is_integer():
            return f"{int(round(float(val)))}"
        return f"{float(val):g}"
    try:
        num = float(val)
        if num.is_integer():
            return f"{int(round(num))}"
        return f"{num:g}"
    except Exception:
        return str(val)


def aplicar_estilo_estados(df, cols_moneda=None):
    df_vis = df.copy()
    cols_moneda = set(cols_moneda or [])
    for col_cel in ("CELULAR_APODERADO", "CELULAR"):
        if col_cel in df_vis.columns:
            df_vis[col_cel] = (
                df_vis[col_cel]
                .fillna("")
                .astype(str)
                .str.replace(r"\.0$", "", regex=True)
                .str.strip()
            )
    styler = df_vis.style
    num_cols = [c for c in df_vis.select_dtypes(include=["number"]).columns if c not in cols_moneda]
    if num_cols:
        styler = styler.format(formatear_numero_limpio, subset=num_cols)
    mon_cols_exist = [c for c in cols_moneda if c in df_vis.columns]
    if mon_cols_exist:
        styler = styler.format(lambda x: f"S/ {float(x):,.2f}" if pd.notna(x) else "S/ 0.00", subset=mon_cols_exist)

    fn_map = getattr(styler, "map", None) or getattr(styler, "applymap")
    if "ESTADO_ACADEMICO" in df_vis.columns:
        styler = fn_map(estilizar_estado_academico, subset=["ESTADO_ACADEMICO"])
        fn_map = getattr(styler, "map", None) or getattr(styler, "applymap")
    if "ESTADO_FINANCIERO" in df_vis.columns:
        styler = fn_map(estilizar_estado_financiero, subset=["ESTADO_FINANCIERO"])
        fn_map = getattr(styler, "map", None) or getattr(styler, "applymap")
    if "ESTADO" in df_vis.columns:
        styler = fn_map(estilizar_estado_catalogo, subset=["ESTADO"])
        fn_map = getattr(styler, "map", None) or getattr(styler, "applymap")
    if "ESTADO_CONTRATO" in df_vis.columns:
        styler = fn_map(estilizar_estado_catalogo, subset=["ESTADO_CONTRATO"])
    return styler


def determinar_estado_catalogo(fecha_inicio_val, fecha_termino_val, estado_actual, hoy):
    est_act = str(estado_actual or "").strip().upper()
    if est_act not in ("", "ACTIVO", "PROGRAMADO", "TERMINADO"):
        return est_act

    f_ini = parsear_fecha_segura(fecha_inicio_val)
    f_fin = parsear_fecha_segura(fecha_termino_val)

    if f_fin is not None and hoy >= f_fin:
        return "TERMINADO"
    if f_ini is not None and hoy < f_ini:
        return "PROGRAMADO"
    return "ACTIVO"


def obtener_siguiente_seccion(df_catalogo, programa, turno):
    prefijo_turno = {"MAÑANA": "A", "TARDE": "B", "NOCHE": "C"}
    letra = prefijo_turno.get(str(turno).strip().upper(), "A")
    prog_norm = normalizar_texto(programa)

    if df_catalogo.empty or not prog_norm:
        return f"{letra}1", []

    prog_series_norm = df_catalogo["PROGRAMA"].map(normalizar_texto)
    sec_series = df_catalogo["SECCION"].astype(str).str.strip().str.upper()
    coincidencias = (
        sec_series[(prog_series_norm == prog_norm) & (sec_series.str.startswith(letra))]
        .dropna()
        .unique()
    )

    numeros_usados = []
    secciones_existentes = []
    for sec_str in coincidencias:
        secciones_existentes.append(sec_str)
        sufijo = sec_str[len(letra):]
        if sufijo.isdigit():
            numeros_usados.append(int(sufijo))

    siguiente_num = (max(numeros_usados) + 1) if numeros_usados else 1
    secciones_existentes = sorted(
        secciones_existentes,
        key=lambda x: int(x[len(letra):]) if x[len(letra):].isdigit() else 0,
    )
    return f"{letra}{siguiente_num}", secciones_existentes


def construir_malla_y_programas_consolidados(df_catalogo):
    filas = []
    progs_base_norm = set()

    for _, r_base in PROGRAMAS_EXPLORA_DEFAULT.iterrows():
        p_nom = r_base["PROGRAMA"]
        p_norm = normalizar_texto(p_nom)
        progs_base_norm.add(p_norm)

        sub_cat = (
            df_catalogo[df_catalogo["PROGRAMA"].map(normalizar_texto) == p_norm]
            if not df_catalogo.empty
            else pd.DataFrame()
        )
        secs_disp = (
            sub_cat[sub_cat["ESTADO"].isin(["ACTIVO", "PROGRAMADO"])]["SECCION"].tolist()
            if not sub_cat.empty
            else []
        )
        docs_list = (
            sorted({d for d in sub_cat["DOCENTE"].tolist() if str(d).strip()})
            if not sub_cat.empty
            else []
        )
        rango_cat_val = r_base["RANGO_EDAD"]
        mod_cat_val = r_base["MODALIDAD"]
        if not sub_cat.empty:
            sub_pref = sub_cat[sub_cat["ESTADO"].isin(["ACTIVO", "PROGRAMADO"])]
            ref_cat = sub_pref.iloc[-1] if not sub_pref.empty else sub_cat.iloc[-1]
            r_c = str(ref_cat.get("RANGO DE EDAD", "")).strip()
            m_c = str(ref_cat.get("MODALIDAD", "")).strip()
            if r_c:
                rango_cat_val = r_c
            if m_c:
                mod_cat_val = m_c

        filas.append({
            "TIPO_ETAPA": f"Etapa 0{int(r_base['ORDEN_ETAPA'])}",
            "PROGRAMA": p_nom,
            "RANGO_EDAD": rango_cat_val,
            "MODALIDAD": mod_cat_val,
            "SECCIONES_ABIERTAS": ", ".join(secs_disp) if secs_disp else "Sin secciones abiertas",
            "DOCENTES_ASIGNADOS": ", ".join(docs_list) if docs_list else "Por asignar",
        })

    if not df_catalogo.empty:
        extras_unicos = []
        for p_raw in df_catalogo["PROGRAMA"].tolist():
            p_clean = str(p_raw).strip().upper()
            p_n = normalizar_texto(p_clean)
            if p_clean and p_n not in progs_base_norm and p_n not in {normalizar_texto(x) for x in extras_unicos}:
                extras_unicos.append(p_clean)

        for p_extra in extras_unicos:
            p_n = normalizar_texto(p_extra)
            sub_cat = df_catalogo[df_catalogo["PROGRAMA"].map(normalizar_texto) == p_n]
            r_ref = sub_cat.iloc[-1]
            secs_disp = sub_cat[sub_cat["ESTADO"].isin(["ACTIVO", "PROGRAMADO"])]["SECCION"].tolist()
            docs_list = sorted({d for d in sub_cat["DOCENTE"].tolist() if str(d).strip()})

            filas.append({
                "TIPO_ETAPA": "Programa / Taller",
                "PROGRAMA": p_extra,
                "RANGO_EDAD": str(r_ref.get("RANGO DE EDAD", "")).strip() or "POR DEFINIR",
                "MODALIDAD": str(r_ref.get("MODALIDAD", "")).strip() or "CON ACOMPAÑAMIENTO",
                "SECCIONES_ABIERTAS": ", ".join(secs_disp) if secs_disp else "Sin secciones abiertas",
                "DOCENTES_ASIGNADOS": ", ".join(docs_list) if docs_list else "Por asignar",
            })

    return pd.DataFrame(filas)


# ==============================================================================
# LECTURA Y ESCRITURA SEGURA CON GOOGLE SHEETS (OPTIMIZACIÓN DE CUOTA API)
# ==============================================================================
def _mapear_headers_fila_alumnos(raw_headers):
    """
    Mapea los encabezados reales de la fila 2 de ALUMNOS (sin importar el orden o si
    existen columnas como MODALIDAD antes de SECCION o columnas adicionales al final)
    a los nombres internos del sistema, conservando también cualquier columna nueva.
    """
    conteo_duplicados = {"DNI": 0, "APELLIDOS": 0, "NOMBRES": 0}
    aliases_unicos = {
        "CELULAR": "CELULAR_APODERADO",
        "CELULAR APODERADO": "CELULAR_APODERADO",
        "CELULAR DEL APODERADO": "CELULAR_APODERADO",
        "TELEFONO": "CELULAR_APODERADO",
        "TELEFONO APODERADO": "CELULAR_APODERADO",
        "FECHA DE NACIMIENTO": "FECHA_NACIMIENTO",
        "FECHA NACIMIENTO": "FECHA_NACIMIENTO",
        "EDAD": "EDAD",
        "PROGRAMA": "PROGRAMA",
        "MODALIDAD": "MODALIDAD",
        "MOD": "MODALIDAD",
        "MOD.": "MODALIDAD",
        "MODALIDAD PROGRAMA": "MODALIDAD",
        "MODALIDAD DEL PROGRAMA": "MODALIDAD",
        "MODALIDAD DE ASISTENCIA": "MODALIDAD",
        "SECCION": "SECCION",
        "FECHA INGRESO": "FECHA_INGRESO",
        "FECHA DE INGRESO": "FECHA_INGRESO",
        "ESTADO ACADEMICO": "ESTADO_ACADEMICO",
        "ESTADO DEL ALUMNO": "ESTADO_ACADEMICO",
        "FRECUENCIA PAGO": "FRECUENCIA_PAGO",
        "FRECUENCIA DE PAGO": "FRECUENCIA_PAGO",
        "CUOTA PACTADA": "CUOTA_PACTADA",
        "CUOTAS A PAGAR": "CUOTAS_A_PAGAR",
        "MESES PACTADOS": "CUOTAS_A_PAGAR",
        "FECHA PRIMER PAGO": "FECHA_PRIMER_PAGO",
        "FECHA DE PRIMER PAGO": "FECHA_PRIMER_PAGO",
        "MESES PAUSADOS": "MESES_PAUSADOS",
        "MESES EN PAUSA": "MESES_PAUSADOS",
        "MESES PAUSA": "MESES_PAUSADOS",
    }

    cols_mapeadas = []
    vistas_extra = set()
    for idx_col, h_raw in enumerate(raw_headers):
        h_clean = str(h_raw or "").strip().upper()
        h_norm = normalizar_texto(h_raw)
        if h_norm in ("DNI", "DNI APODERADO", "DNI DEL APODERADO", "DNI MENOR", "DNI DEL MENOR"):
            if "MENOR" in h_norm:
                cols_mapeadas.append("DNI_MENOR")
            elif "APODERADO" in h_norm:
                cols_mapeadas.append("DNI_APODERADO")
            else:
                conteo_duplicados["DNI"] += 1
                cols_mapeadas.append("DNI_APODERADO" if conteo_duplicados["DNI"] == 1 else "DNI_MENOR")
        elif h_norm in ("APELLIDOS", "APELLIDOS APODERADO", "APELLIDOS DEL APODERADO", "APELLIDOS MENOR", "APELLIDOS DEL MENOR"):
            if "MENOR" in h_norm:
                cols_mapeadas.append("APELLIDOS_MENOR")
            elif "APODERADO" in h_norm:
                cols_mapeadas.append("APELLIDOS_APODERADO")
            else:
                conteo_duplicados["APELLIDOS"] += 1
                cols_mapeadas.append("APELLIDOS_APODERADO" if conteo_duplicados["APELLIDOS"] == 1 else "APELLIDOS_MENOR")
        elif h_norm in ("NOMBRES", "NOMBRES APODERADO", "NOMBRES DEL APODERADO", "NOMBRES MENOR", "NOMBRES DEL MENOR"):
            if "MENOR" in h_norm:
                cols_mapeadas.append("NOMBRES_MENOR")
            elif "APODERADO" in h_norm:
                cols_mapeadas.append("NOMBRES_APODERADO")
            else:
                conteo_duplicados["NOMBRES"] += 1
                cols_mapeadas.append("NOMBRES_APODERADO" if conteo_duplicados["NOMBRES"] == 1 else "NOMBRES_MENOR")
        elif h_norm in aliases_unicos:
            cols_mapeadas.append(aliases_unicos[h_norm])
        elif h_norm and not h_norm.startswith("UNNAMED") and h_norm not in ("NAN", "NONE", "NULL"):
            col_extra_nom = h_clean if h_clean not in ALUMNOS_COLS_INTERNAS else f"{h_clean}_EXTRA"
            if col_extra_nom in vistas_extra:
                col_extra_nom = f"{col_extra_nom}_{idx_col + 1}"
            vistas_extra.add(col_extra_nom)
            cols_mapeadas.append(col_extra_nom)
        else:
            cols_mapeadas.append(f"_UNMAPPED_{idx_col}_{h_norm}")
    return cols_mapeadas


def _normalizar_df_alumnos_raw(raw):
    if raw is None or raw.empty:
        df_empty = pd.DataFrame(columns=ALUMNOS_COLS_INTERNAS)
        df_empty.attrs["_extra_cols"] = []
        return df_empty

    cols_str = [normalizar_texto(c) for c in raw.columns]
    row0_str = [normalizar_texto(v) for v in raw.iloc[0].tolist()] if len(raw) > 0 else []

    tiene_banner_superior = any(
        "DATOS DEL APODERADO" in c or "DATOS DEL MENOR" in c or c.startswith("UNNAMED")
        for c in cols_str
    ) or (
        "DNI" in row0_str and "PROGRAMA" in row0_str
    )

    if tiene_banner_superior:
        headers_reales = raw.iloc[0].tolist()
        df_datos = raw.iloc[1:].copy().reset_index(drop=True)
    else:
        headers_reales = list(raw.columns)
        df_datos = raw.copy().reset_index(drop=True)

    cols_detectadas = _mapear_headers_fila_alumnos(headers_reales)
    tiene_match_por_nombre = (
        "PROGRAMA" in cols_detectadas and ("SECCION" in cols_detectadas or "DNI_MENOR" in cols_detectadas)
    )

    extra_cols_detectadas = []
    if tiene_match_por_nombre:
        df_datos.columns = cols_detectadas
        df_res = pd.DataFrame(index=df_datos.index)
        for col_int in ALUMNOS_COLS_INTERNAS:
            if col_int in df_datos.columns:
                col_obj = df_datos[col_int]
                if isinstance(col_obj, pd.DataFrame):
                    df_res[col_int] = col_obj.iloc[:, 0]
                else:
                    df_res[col_int] = col_obj
            else:
                df_res[col_int] = ""

        # Preservar cualquier columna adicional/nueva agregada en Google Sheets
        for col_det in cols_detectadas:
            if (
                col_det not in ALUMNOS_COLS_INTERNAS
                and not str(col_det).startswith("_UNMAPPED_")
                and col_det not in df_res.columns
            ):
                col_obj = df_datos[col_det]
                df_res[col_det] = col_obj.iloc[:, 0] if isinstance(col_obj, pd.DataFrame) else col_obj
                extra_cols_detectadas.append(col_det)
    else:
        while df_datos.shape[1] < len(ALUMNOS_COLS_INTERNAS):
            df_datos[f"_EXTRA_{df_datos.shape[1]}"] = ""
        df_extra_tail = df_datos.iloc[:, len(ALUMNOS_COLS_INTERNAS):].copy()
        df_datos = df_datos.iloc[:, : len(ALUMNOS_COLS_INTERNAS)].copy()
        df_datos.columns = ALUMNOS_COLS_INTERNAS
        df_res = df_datos
        for idx_ex, c_ex in enumerate(df_extra_tail.columns):
            h_ex = str(c_ex or "").strip().upper()
            if h_ex and not normalizar_texto(h_ex).startswith("UNNAMED"):
                df_res[h_ex] = df_extra_tail[c_ex].values
                extra_cols_detectadas.append(h_ex)

    df_res = df_res.dropna(how="all").reset_index(drop=True)
    if not df_res.empty:
        cols_clave = ["DNI_MENOR", "APELLIDOS_MENOR", "NOMBRES_MENOR", "DNI_APODERADO", "PROGRAMA"]
        mascara_valida = pd.Series(False, index=df_res.index)
        for c_k in cols_clave:
            val_s = (
                df_res[c_k]
                .fillna("")
                .astype(str)
                .str.strip()
                .str.upper()
                .replace({"NAN": "", "NONE": "", "NAT": "", "NULL": ""})
            )
            mascara_valida = mascara_valida | (val_s != "")
        df_res = df_res[mascara_valida].reset_index(drop=True)
    df_res.attrs["_extra_cols"] = extra_cols_detectadas
    return df_res


def _normalizar_df_estandar_raw(df, columnas_esperadas):
    if df is None or df.empty:
        df_empty = pd.DataFrame(columns=columnas_esperadas)
        df_empty.attrs["_extra_cols"] = []
        return df_empty
    df = df.dropna(how="all").copy()
    mapa_clean = {str(c).strip(): c for c in df.columns}
    mapa_norm = {normalizar_texto(c): c for c in df.columns}
    norm_esperadas = {normalizar_texto(c) for c in columnas_esperadas}
    df_res = pd.DataFrame(index=df.index)
    for col_esp in columnas_esperadas:
        key_clean = col_esp.strip()
        key_norm = normalizar_texto(col_esp)
        if col_esp in df.columns:
            df_res[col_esp] = df[col_esp]
        elif key_clean in mapa_clean:
            df_res[col_esp] = df[mapa_clean[key_clean]]
        elif key_norm in mapa_norm:
            df_res[col_esp] = df[mapa_norm[key_norm]]
        else:
            df_res[col_esp] = ""

    extra_cols = []
    for c_orig in df.columns:
        c_str = str(c_orig or "").strip()
        c_n = normalizar_texto(c_str)
        if (
            c_str
            and c_n not in norm_esperadas
            and not c_n.startswith("UNNAMED")
            and c_n not in ("NAN", "NONE", "NULL")
            and c_str not in df_res.columns
        ):
            df_res[c_str] = df[c_orig]
            extra_cols.append(c_str)

    df_res = df_res.reset_index(drop=True)
    df_res.attrs["_extra_cols"] = extra_cols
    return df_res


@st.cache_data(ttl=600, show_spinner=False)
def _cargar_hojas_gsheets_cacheadas():
    hojas = [
        "ALUMNOS",
        "HISTORIAL EDUCATIVO",
        "PAGOS",
        "CATALOGO",
        "TRABAJADORES",
        "INFORMACIÓN LABORAL",
    ]
    resultados_raw = {}
    try:
        with ThreadPoolExecutor(max_workers=3) as executor:
            futuros = {
                nombre: executor.submit(conn.read, worksheet=nombre, ttl=0)
                for nombre in hojas
            }
            for nombre, fut in futuros.items():
                resultados_raw[nombre] = fut.result()
    except Exception:
        for nombre in hojas:
            if nombre not in resultados_raw:
                try:
                    resultados_raw[nombre] = conn.read(worksheet=nombre, ttl=0)
                except Exception:
                    resultados_raw[nombre] = pd.DataFrame()

    return {
        "ALUMNOS": _normalizar_df_alumnos_raw(resultados_raw.get("ALUMNOS")),
        "HISTORIAL EDUCATIVO": _normalizar_df_estandar_raw(resultados_raw.get("HISTORIAL EDUCATIVO"), HISTORIAL_COLS_SHEET),
        "PAGOS": _normalizar_df_estandar_raw(resultados_raw.get("PAGOS"), PAGOS_COLS_SHEET),
        "CATALOGO": _normalizar_df_estandar_raw(resultados_raw.get("CATALOGO"), CATALOGO_COLS_SHEET),
        "TRABAJADORES": _normalizar_df_estandar_raw(resultados_raw.get("TRABAJADORES"), TRABAJADORES_COLS_SHEET),
        "INFORMACIÓN LABORAL": _normalizar_df_estandar_raw(resultados_raw.get("INFORMACIÓN LABORAL"), LABORAL_COLS_SHEET),
    }


def guardar_hoja_estandar_gsheets(nombre_hoja, df_datos, columnas_esperadas):
    extra_cols = [
        c for c in df_datos.columns
        if c not in columnas_esperadas and not str(c).startswith("_")
    ]
    if not extra_cols and "_sheets_mem" in st.session_state and nombre_hoja in st.session_state["_sheets_mem"]:
        df_prev_mem = st.session_state["_sheets_mem"][nombre_hoja]
        extra_cols = [
            c for c in df_prev_mem.columns
            if c not in columnas_esperadas and not str(c).startswith("_")
        ]

    cols_finales = list(columnas_esperadas) + extra_cols
    df_out = pd.DataFrame(index=df_datos.index)
    for col in cols_finales:
        if col in df_datos.columns:
            serie = df_datos[col].copy()
            if pd.api.types.is_numeric_dtype(serie):
                df_out[col] = serie.fillna(0.0)
            else:
                df_out[col] = (
                    serie.fillna("")
                    .astype(str)
                    .replace({"None": "", "nan": "", "NaN": "", "NaT": ""})
                )
        elif (
            "_sheets_mem" in st.session_state
            and nombre_hoja in st.session_state["_sheets_mem"]
            and col in st.session_state["_sheets_mem"][nombre_hoja].columns
        ):
            df_out[col] = (
                st.session_state["_sheets_mem"][nombre_hoja][col]
                .reindex(df_datos.index)
                .fillna("")
                .astype(str)
                .replace({"None": "", "nan": "", "NaN": "", "NaT": ""})
            )
        else:
            df_out[col] = ""
    conn.update(worksheet=nombre_hoja, data=df_out)
    if "_sheets_mem" in st.session_state:
        st.session_state["_sheets_mem"][nombre_hoja] = _normalizar_df_estandar_raw(df_out, columnas_esperadas)
    st.session_state.pop("_datos_sistema_mem", None)
    _cargar_hojas_gsheets_cacheadas.clear()


def guardar_alumnos_gsheets(df_alumnos):
    extra_cols = [
        c for c in df_alumnos.columns
        if c not in ALUMNOS_COLS_INTERNAS and not str(c).startswith("_")
    ]
    if not extra_cols and "_sheets_mem" in st.session_state and "ALUMNOS" in st.session_state["_sheets_mem"]:
        df_prev_alu = st.session_state["_sheets_mem"]["ALUMNOS"]
        extra_cols = [
            c for c in df_prev_alu.columns
            if c not in ALUMNOS_COLS_INTERNAS and not str(c).startswith("_")
        ]

    cols_export = list(ALUMNOS_COLS_INTERNAS) + extra_cols
    df_out = pd.DataFrame(index=df_alumnos.index, columns=cols_export)
    for col in cols_export:
        if col in df_alumnos.columns:
            serie = df_alumnos[col]
            if pd.api.types.is_numeric_dtype(serie):
                df_out[col] = serie.fillna(0)
            else:
                df_out[col] = (
                    serie.fillna("")
                    .astype(str)
                    .replace({"None": "", "nan": "", "NaN": "", "NaT": ""})
                )
        elif (
            "_sheets_mem" in st.session_state
            and "ALUMNOS" in st.session_state["_sheets_mem"]
            and col in st.session_state["_sheets_mem"]["ALUMNOS"].columns
        ):
            df_out[col] = (
                st.session_state["_sheets_mem"]["ALUMNOS"][col]
                .reindex(df_alumnos.index)
                .fillna("")
                .astype(str)
                .replace({"None": "", "nan": "", "NaN": "", "NaT": ""})
            )
        else:
            df_out[col] = ""

    row2_headers_out = list(ALUMNOS_ROW2_HEADERS) + extra_cols
    row1_groups_out = list(ALUMNOS_ROW1_GROUPS) + ([""] * len(extra_cols))
    filas_sheet = [row2_headers_out] + df_out.values.tolist()
    df_final_sheet = pd.DataFrame(filas_sheet, columns=row1_groups_out)
    conn.update(worksheet="ALUMNOS", data=df_final_sheet)
    if "_sheets_mem" in st.session_state:
        st.session_state["_sheets_mem"]["ALUMNOS"] = _normalizar_df_alumnos_raw(df_final_sheet)
    st.session_state.pop("_datos_sistema_mem", None)
    _cargar_hojas_gsheets_cacheadas.clear()


# ==============================================================================
# MOTOR ACADÉMICO (HISTORIAL EDUCATIVO Y PROGRESIÓN DEL MENOR)
# ==============================================================================
def construir_historial_consolidado(df_alumnos, df_historial):
    if df_alumnos.empty:
        return pd.DataFrame(
            columns=[
                "DNI_MENOR", "APELLIDOS_MENOR", "NOMBRES_MENOR", "EDAD",
                "APODERADO", "CELULAR_APODERADO", "PROGRAMA_ACTUAL", "MODALIDAD", "SECCION",
                "ESTADO_ACADEMICO", "MESES_PACTADOS", "PROGRAMAS_CULMINADOS",
                "PROGRAMAS_EN_CURSO", "CANT_CULMINADOS", "ETAPA_ACTUAL_NUM",
                "AVANCE_NUM", "AVANCE_PORCENTAJE", "SIGUIENTE_PROGRAMA_SUGERIDO",
            ]
        )

    orden_etapas = {
        normalizar_texto(r["PROGRAMA"]): int(r["ORDEN_ETAPA"])
        for _, r in PROGRAMAS_EXPLORA_DEFAULT.iterrows()
    }
    total_etapas_base = max(1, len(PROGRAMAS_EXPLORA_DEFAULT))
    mapa_siguiente = {
        "EXPLORA BABY": "EXPLORA KIDS (1 a 2 años)",
        "EXPLORA KIDS": "EXPLORA JUNIOR / PRE KINDER (2 a 3 años)",
        "EXPLORA JUNIOR": "EXPLORA PRE KINDER / PRE INICIAL (3 a 4 años)",
        "EXPLORA PRE KINDER": "EXPLORA PRE INICIAL (3 a 4 años)",
        "EXPLORA PRE INICIAL": "EGRESO PREPARACIÓN INICIAL",
    }

    culm_por_dni = {}
    ec_por_dni = {}
    if not df_historial.empty:
        for dni_k, grp in df_historial.groupby("DNI"):
            culm_por_dni[dni_k] = grp[
                grp["ESTADO DEL PROGRAMA"] == "CULMINADO"
            ]["PROGRAMA"].tolist()
            ec_por_dni[dni_k] = grp[
                grp["ESTADO DEL PROGRAMA"] == "EN CURSO"
            ]["PROGRAMA"].tolist()

    hoy = datetime.date.today()
    rows = []

    for dni_raw, grp_alu in df_alumnos.groupby("DNI_MENOR", sort=False):
        dni = limpiar_dni(dni_raw)
        r_base = grp_alu.iloc[-1]

        activos_grp = grp_alu[grp_alu["ESTADO_ACADEMICO"].isin(["EN CURSO", "POR INICIAR"])]
        ref_grp = activos_grp if not activos_grp.empty else grp_alu

        progs_act_list = []
        mods_act_list = []
        secs_act_list = []
        for _, rr in ref_grp.iterrows():
            p_txt = str(rr["PROGRAMA"]).strip().upper()
            m_txt = str(rr.get("MODALIDAD", "")).strip().upper()
            s_txt = str(rr["SECCION"]).strip().upper()
            if p_txt and p_txt not in progs_act_list:
                progs_act_list.append(p_txt)
            if m_txt and m_txt not in mods_act_list:
                mods_act_list.append(m_txt)
            if s_txt and s_txt not in secs_act_list:
                secs_act_list.append(s_txt)

        prog_act = " + ".join(progs_act_list) if progs_act_list else str(r_base["PROGRAMA"]).strip().upper()
        mod_act = " + ".join(mods_act_list) if mods_act_list else str(r_base.get("MODALIDAD", "")).strip().upper()
        sec_act = " + ".join(secs_act_list) if secs_act_list else str(r_base["SECCION"]).strip().upper()

        estados_grp = [str(e).strip().upper() for e in grp_alu["ESTADO_ACADEMICO"].tolist()]
        if "EN CURSO" in estados_grp:
            est_acad = "EN CURSO"
        elif "POR INICIAR" in estados_grp:
            est_acad = "POR INICIAR"
        else:
            est_acad = estados_grp[-1]

        meses_pactados_tot = int(
            pd.to_numeric(grp_alu["CUOTAS_A_PAGAR"], errors="coerce").fillna(1).sum()
        )

        culminados = list(culm_por_dni.get(dni, []))
        en_curso_progs = list(ec_por_dni.get(dni, []))

        for _, rr in grp_alu.iterrows():
            ea_row = str(rr["ESTADO_ACADEMICO"]).strip().upper()
            pr_row = str(rr["PROGRAMA"]).strip().upper()
            if ea_row == "CULMINADO" and normalizar_texto(pr_row) not in {
                normalizar_texto(m) for m in culminados
            }:
                culminados.append(pr_row)
            elif ea_row == "EN CURSO" and normalizar_texto(pr_row) not in {
                normalizar_texto(m) for m in culminados + en_curso_progs
            }:
                en_curso_progs.append(pr_row)

        seen_c = set()
        culminados_u = []
        for m in culminados:
            mn = normalizar_texto(m)
            if mn and mn not in seen_c:
                seen_c.add(mn)
                culminados_u.append(m)

        seen_ec = set()
        en_curso_u = []
        for m in en_curso_progs:
            mn = normalizar_texto(m)
            if mn and mn not in seen_ec and mn not in seen_c:
                seen_ec.add(mn)
                en_curso_u.append(m)

        etapas_alcanzadas = [
            orden_etapas.get(normalizar_texto(p), 1)
            for p in (culminados_u + en_curso_u + progs_act_list)
        ]
        etapa_num = max(etapas_alcanzadas) if etapas_alcanzadas else 1
        pct = min(100, round((len(culminados_u) / total_etapas_base) * 100))
        if est_acad == "CULMINADO" and pct == 0:
            pct = round(100 / total_etapas_base)

        prog_principal = progs_act_list[-1] if progs_act_list else str(r_base["PROGRAMA"]).strip().upper()
        sig_prog = mapa_siguiente.get(prog_principal, sugerir_programa_por_edad(r_base["FECHA_NACIMIENTO"]))

        edad_calc = calcular_edad_menor(r_base["FECHA_NACIMIENTO"], hoy) or str(r_base.get("EDAD", "")).strip()
        apoderado_full = f"{r_base['APELLIDOS_APODERADO']}, {r_base['NOMBRES_APODERADO']} (DNI: {r_base['DNI_APODERADO']})"

        rows.append({
            "DNI_MENOR": dni,
            "APELLIDOS_MENOR": r_base["APELLIDOS_MENOR"],
            "NOMBRES_MENOR": r_base["NOMBRES_MENOR"],
            "EDAD": edad_calc,
            "APODERADO": apoderado_full,
            "CELULAR_APODERADO": r_base["CELULAR_APODERADO"],
            "PROGRAMA_ACTUAL": prog_act,
            "MODALIDAD": mod_act,
            "SECCION": sec_act,
            "ESTADO_ACADEMICO": est_acad,
            "MESES_PACTADOS": meses_pactados_tot,
            "PROGRAMAS_CULMINADOS": " / ".join(culminados_u) if culminados_u else "NINGUNO",
            "PROGRAMAS_EN_CURSO": " / ".join(en_curso_u) if en_curso_u else "NINGUNO",
            "CANT_CULMINADOS": len(culminados_u),
            "ETAPA_ACTUAL_NUM": etapa_num,
            "AVANCE_NUM": pct,
            "AVANCE_PORCENTAJE": f"{pct}%",
            "SIGUIENTE_PROGRAMA_SUGERIDO": sig_prog,
        })

    return pd.DataFrame(rows)


# ==============================================================================
# MOTOR FINANCIERO (COBRANZAS, CUOTAS Y MOROSIDAD)
# ==============================================================================
def obtener_meses_pausa_alumno(df):
    if df.empty:
        return np.zeros(0, dtype=int)

    pausas_manuales = st.session_state.get("_meses_pausa_manual", {})
    pausas_sheet = (
        pd.to_numeric(df["MESES_PAUSADOS"], errors="coerce").fillna(0).astype(int).clip(lower=0).to_numpy()
        if "MESES_PAUSADOS" in df.columns
        else np.zeros(len(df), dtype=int)
    )
    dnis = df["DNI_MENOR"].fillna("").astype(str).map(limpiar_dni)
    apes = df["APELLIDOS_MENOR"].fillna("").astype(str).map(normalizar_texto)
    noms = df["NOMBRES_MENOR"].fillna("").astype(str).map(normalizar_texto)
    progs = df["PROGRAMA"].fillna("").astype(str).map(normalizar_texto)
    primer_pago_dt = pd.to_datetime(df["FECHA_PRIMER_PAGO"], errors="coerce")

    conteo_filas_prog = df.groupby([dnis, progs])["DNI_MENOR"].transform("count").to_numpy()
    res = np.zeros(len(df), dtype=int)

    for idx_pos in range(len(df)):
        dni_i = dnis.iloc[idx_pos]
        ape_i = apes.iloc[idx_pos]
        nom_i = noms.iloc[idx_pos]
        prog_i = progs.iloc[idx_pos]
        fpp_i = primer_pago_dt.iloc[idx_pos]

        pausa_extra = max(int(pausas_sheet[idx_pos]), int(pausas_manuales.get((dni_i, prog_i), 0)))

        # Saori Arlet Paredes Matos (PEND0007): se retiró a finales de septiembre y volvió
        # a inicios de noviembre (no cursó octubre), descontando 1 mes de pausa.
        es_saori = (
            dni_i == "PEND0007"
            or ("SAORI" in nom_i and ("PAREDES" in ape_i or "PEREZ" in ape_i))
        )
        if es_saori and conteo_filas_prog[idx_pos] == 1 and pd.notna(fpp_i) and fpp_i < pd.Timestamp("2026-11-01"):
            pausa_extra = max(pausa_extra, 1)

        res[idx_pos] = max(0, pausa_extra)

    return res


def calcular_cuotas_vencidas_vectorizado(df, hoy):
    primer_pago_dt = pd.to_datetime(df["FECHA_PRIMER_PAGO"], errors="coerce")
    valid = primer_pago_dt.notna()

    inicio_dt = primer_pago_dt - pd.DateOffset(months=1)
    meses_ser = (hoy.year - inicio_dt.dt.year) * 12 + (hoy.month - inicio_dt.dt.month)
    meses_ser = meses_ser.fillna(0)
    meses = np.where(valid & (hoy.day < inicio_dt.dt.day), meses_ser - 1, meses_ser)
    meses = np.maximum(0, meses.astype(int))

    meses_pausa = obtener_meses_pausa_alumno(df)
    meses_efectivos = np.maximum(0, meses - meses_pausa)

    freq_map = {"MENSUAL": 1, "TRIMESTRAL": 3, "SEMESTRAL": 6}
    paso = (
        df["FRECUENCIA_PAGO"]
        .astype(str)
        .str.upper()
        .str.strip()
        .map(freq_map)
        .fillna(1)
        .astype(int)
        .to_numpy()
    )

    vencidas = meses_efectivos // paso
    no_iniciado = (~valid.to_numpy()) | (pd.Timestamp(hoy) < primer_pago_dt.to_numpy())
    vencidas = np.where(no_iniciado, 0, vencidas)
    cuotas_pagar = np.maximum(
        0,
        pd.to_numeric(df["CUOTAS_A_PAGAR"], errors="coerce").fillna(0).astype(int).to_numpy() - meses_pausa,
    )
    return np.minimum(cuotas_pagar, vencidas).astype(int)


def procesar_estado_financiero(df_alumnos, df_pagos, df_catalogo):
    if df_alumnos.empty:
        return df_alumnos.copy()

    hoy = datetime.date.today()
    hoy_ts = pd.Timestamp(hoy)

    df = df_alumnos.copy()
    df["_PROG_NORM"] = df["PROGRAMA"].map(normalizar_texto)

    df["EDAD"] = [
        calcular_edad_menor(fn, hoy) or str(ed).strip()
        for fn, ed in zip(df["FECHA_NACIMIENTO"], df["EDAD"])
    ]

    if df_pagos.empty:
        df["TOTAL_PAGADO"] = 0.0
        df["TOTAL_DESCUENTOS"] = 0.0
    else:
        mapa_apoderado_a_menor = (
            df[["DNI_APODERADO", "DNI_MENOR"]]
            .drop_duplicates(subset=["DNI_APODERADO"])
            .set_index("DNI_APODERADO")["DNI_MENOR"]
            .to_dict()
        )
        dnis_menores_validos = set(df["DNI_MENOR"].unique())

        progs_por_dni = (
            df.groupby("DNI_MENOR")["_PROG_NORM"]
            .apply(lambda s: list(dict.fromkeys([x for x in s if x])))
            .to_dict()
        )

        pagos_tmp = df_pagos.copy()
        pagos_tmp["_DNI_MATCH"] = pagos_tmp["DNI"].apply(
            lambda d: d if d in dnis_menores_validos else mapa_apoderado_a_menor.get(d, d)
        )
        pagos_tmp["_CONCEPTO_NORM"] = pagos_tmp["CONCEPTO"].fillna("").astype(str).map(normalizar_texto)

        def _asignar_programa_pago(row):
            dni_p = row["_DNI_MATCH"]
            lista_p = progs_por_dni.get(dni_p, [])
            if len(lista_p) == 1:
                return lista_p[0]
            conc = row["_CONCEPTO_NORM"]
            for p_norm in sorted(lista_p, key=len, reverse=True):
                if p_norm and p_norm in conc:
                    return p_norm
            return "__GENERAL__"

        pagos_tmp["_PROG_ASIG"] = pagos_tmp.apply(_asignar_programa_pago, axis=1)

        pagos_esp = (
            pagos_tmp[pagos_tmp["_PROG_ASIG"] != "__GENERAL__"]
            .groupby(["_DNI_MATCH", "_PROG_ASIG"], as_index=False)
            .agg(
                PAGADO_ESP=("MONTO PAGADO", "sum"),
                DESC_ESP=("DESCUENTO", "sum"),
            )
            .rename(columns={"_DNI_MATCH": "DNI_MENOR", "_PROG_ASIG": "_PROG_NORM"})
        )

        pagos_gen = (
            pagos_tmp[pagos_tmp["_PROG_ASIG"] == "__GENERAL__"]
            .groupby("_DNI_MATCH", as_index=False)
            .agg(
                PAGADO_GEN=("MONTO PAGADO", "sum"),
                DESC_GEN=("DESCUENTO", "sum"),
            )
            .rename(columns={"_DNI_MATCH": "DNI_MENOR"})
        )

        df = df.merge(pagos_esp, on=["DNI_MENOR", "_PROG_NORM"], how="left")
        df = df.merge(pagos_gen, on="DNI_MENOR", how="left")

        es_primer_reg_dni = ~df.duplicated(subset=["DNI_MENOR"], keep="first")
        df["TOTAL_PAGADO"] = df["PAGADO_ESP"].fillna(0.0) + df["PAGADO_GEN"].fillna(0.0).where(es_primer_reg_dni, 0.0)
        df["TOTAL_DESCUENTOS"] = df["DESC_ESP"].fillna(0.0) + df["DESC_GEN"].fillna(0.0).where(es_primer_reg_dni, 0.0)
        df = df.drop(columns=["PAGADO_ESP", "DESC_ESP", "PAGADO_GEN", "DESC_GEN"], errors="ignore")

    df = df.drop(columns=["_PROG_NORM"], errors="ignore")

    mapa_mod_default = {
        normalizar_texto(r["PROGRAMA"]): r["MODALIDAD"]
        for _, r in PROGRAMAS_EXPLORA_DEFAULT.iterrows()
    }
    mod_default_por_fila = df["PROGRAMA"].map(
        lambda p: mapa_mod_default.get(normalizar_texto(p), "CON ACOMPAÑAMIENTO")
    )
    mod_alumno_propia = (
        df["MODALIDAD"].fillna("").astype(str).str.strip().str.upper().replace({"NAN": "", "NONE": ""})
        if "MODALIDAD" in df.columns
        else pd.Series("", index=df.index)
    )

    if not df_catalogo.empty:
        cols_cat_merge = ["PROGRAMA", "SECCION", "MODALIDAD", "TURNO", "DIAS", "HORARIO", "DOCENTE", "AUXILIAR", "FECHA INICIO"]
        cols_exist = [c for c in cols_cat_merge if c in df_catalogo.columns]

        cat_norm = df_catalogo[cols_exist].copy()
        cat_norm["_PROG_N"] = cat_norm["PROGRAMA"].map(normalizar_texto)
        cat_norm["_SEC_N"] = cat_norm["SECCION"].fillna("").astype(str).str.strip().str.upper()
        cat_norm["_EST_PRIO"] = (
            df_catalogo.get("ESTADO", pd.Series("", index=df_catalogo.index))
            .map({"ACTIVO": 0, "PROGRAMADO": 1, "TERMINADO": 2})
            .fillna(3)
        )
        cat_norm["_DOC_PRIO"] = np.where(
            cat_norm.get("DOCENTE", pd.Series("", index=cat_norm.index)).fillna("").astype(str).str.strip() != "",
            0,
            1,
        )
        cat_norm = cat_norm.sort_values(["_EST_PRIO", "_DOC_PRIO"])

        cat_exact = (
            cat_norm.drop_duplicates(subset=["_PROG_N", "_SEC_N"], keep="first")
            .rename(columns={"MODALIDAD": "_MOD_CAT"})
            .drop(columns=["PROGRAMA", "SECCION", "_EST_PRIO", "_DOC_PRIO"], errors="ignore")
        )
        cat_by_prog = (
            cat_norm.drop_duplicates(subset=["_PROG_N"], keep="first")
            .rename(columns={"SECCION": "_SECCION_CAT_FB", "MODALIDAD": "_MOD_CAT"})
            .drop(columns=["PROGRAMA", "_SEC_N", "_EST_PRIO", "_DOC_PRIO"], errors="ignore")
        )

        df["_PROG_N"] = df["PROGRAMA"].map(normalizar_texto)
        df["_SEC_N"] = df["SECCION"].fillna("").astype(str).str.strip().str.upper()

        df = df.merge(cat_exact, on=["_PROG_N", "_SEC_N"], how="left")
        df = df.merge(cat_by_prog, on=["_PROG_N"], how="left", suffixes=("", "_FB"))

        # Si la sección en ALUMNOS estaba vacía, hereda la sección activa del catálogo
        sec_vacia = df["SECCION"].fillna("").astype(str).str.strip() == ""
        if "_SECCION_CAT_FB" in df.columns:
            df["SECCION"] = np.where(
                sec_vacia,
                df["_SECCION_CAT_FB"].fillna("").astype(str).str.strip().str.upper(),
                df["SECCION"],
            )

        for col_fb in ["_MOD_CAT", "TURNO", "DIAS", "HORARIO", "DOCENTE", "AUXILIAR", "FECHA INICIO"]:
            col_fb_name = f"{col_fb}_FB"
            if col_fb_name in df.columns:
                serie_base = df[col_fb].replace("", np.nan) if col_fb in df.columns else pd.Series(np.nan, index=df.index)
                serie_fb = df[col_fb_name].replace("", np.nan)
                df[col_fb] = serie_base.fillna(serie_fb)

        mod_cat_resuelta = (
            df.get("_MOD_CAT", pd.Series("", index=df.index))
            .fillna("")
            .astype(str)
            .str.strip()
            .str.upper()
            .replace({"NAN": "", "NONE": ""})
        )
        df["MODALIDAD_PROGRAMA"] = np.where(
            mod_cat_resuelta != "",
            mod_cat_resuelta,
            mod_default_por_fila,
        )
        df["MODALIDAD"] = np.where(
            mod_alumno_propia != "",
            mod_alumno_propia,
            df["MODALIDAD_PROGRAMA"],
        )

        cols_limpiar_fb = ["_PROG_N", "_SEC_N", "_SECCION_CAT_FB", "_MOD_CAT"] + [
            f"{c}_FB" for c in ["_MOD_CAT", "TURNO", "DIAS", "HORARIO", "DOCENTE", "AUXILIAR", "FECHA INICIO"]
        ]
        df = df.drop(columns=[c for c in cols_limpiar_fb if c in df.columns], errors="ignore")

        df["DOCENTE"] = df.get("DOCENTE", pd.Series("", index=df.index)).replace("", np.nan).fillna("SIN ASIGNAR")
        df["AUXILIAR"] = df.get("AUXILIAR", pd.Series("", index=df.index)).replace("", np.nan).fillna("SIN ASIGNAR")
        df["TURNO_HORARIO"] = (
            df.get("TURNO", pd.Series("", index=df.index)).fillna("")
            + " ("
            + df.get("DIAS", pd.Series("", index=df.index)).fillna("")
            + " | "
            + df.get("HORARIO", pd.Series("", index=df.index)).fillna("")
            + ")"
        ).str.replace(r"\(\s*\|\s*\)", "", regex=True).str.strip()
    else:
        df["DOCENTE"] = "SIN ASIGNAR"
        df["AUXILIAR"] = "SIN ASIGNAR"
        df["MODALIDAD_PROGRAMA"] = mod_default_por_fila
        df["MODALIDAD"] = np.where(mod_alumno_propia != "", mod_alumno_propia, mod_default_por_fila)
        df["TURNO_HORARIO"] = ""
        df["FECHA INICIO"] = pd.NaT

    f_cat_dt = pd.to_datetime(df.get("FECHA INICIO"), errors="coerce")
    f_pp_dt = pd.to_datetime(df.get("FECHA_PRIMER_PAGO"), errors="coerce")
    f_ini_dt = pd.to_datetime(f_cat_dt.fillna(f_pp_dt), errors="coerce")
    df["_FECHA_INICIO_PROGRAMA"] = [d.date() if pd.notna(d) else None for d in f_ini_dt]

    est_act = df["ESTADO_ACADEMICO"].astype(str).str.strip().str.upper()
    en_evaluacion = est_act.isin(["POR INICIAR", "EN CURSO"]) & f_ini_dt.notna()
    df["ESTADO_ACADEMICO"] = np.where(
        en_evaluacion,
        np.where(hoy_ts < f_ini_dt, "POR INICIAR", "EN CURSO"),
        est_act,
    )

    df["TOTAL_PAGADO"] = df["TOTAL_PAGADO"].fillna(0.0)
    df["TOTAL_DESCUENTOS"] = df["TOTAL_DESCUENTOS"].fillna(0.0)
    df["TOTAL_CUBIERTO"] = df["TOTAL_PAGADO"] + df["TOTAL_DESCUENTOS"]

    df["CUOTAS_VENCIDAS"] = calcular_cuotas_vencidas_vectorizado(df, hoy)

    cuota_pos = df["CUOTA_PACTADA"].fillna(0) > 0
    cuotas_calc = np.where(
        cuota_pos,
        np.floor((df["TOTAL_CUBIERTO"].fillna(0) + 1e-6) / np.where(cuota_pos, df["CUOTA_PACTADA"], 1)),
        0,
    )
    df["CUOTAS_PAGADAS"] = (
        pd.Series(cuotas_calc, index=df.index)
        .replace([np.inf, -np.inf], 0)
        .fillna(0)
        .astype(int)
    )
    meses_pausa_contrato = obtener_meses_pausa_alumno(df)
    cuotas_efectivas_contrato = (
        pd.to_numeric(df["CUOTAS_A_PAGAR"], errors="coerce").fillna(0).astype(int) - meses_pausa_contrato
    ).clip(lower=0).astype(int)

    df["MESES_PAUSA_APLICADOS"] = meses_pausa_contrato.astype(int)
    df["CUOTAS_PACTADAS_EFECTIVAS"] = cuotas_efectivas_contrato
    df["CUOTAS_PENDIENTES"] = (cuotas_efectivas_contrato - df["CUOTAS_PAGADAS"]).clip(lower=0).astype(int)

    df["DEUDA_EXIGIBLE"] = df["CUOTAS_VENCIDAS"] * df["CUOTA_PACTADA"]
    df["MONTO_TOTAL_CONTRATO"] = cuotas_efectivas_contrato * df["CUOTA_PACTADA"]
    df["SALDO_VENCIDO"] = (df["DEUDA_EXIGIBLE"] - df["TOTAL_CUBIERTO"]).clip(lower=0.0)
    df["SALDO_RESTANTE_TOTAL"] = (df["MONTO_TOTAL_CONTRATO"] - df["TOTAL_CUBIERTO"]).clip(lower=0.0)

    es_retirado = df["ESTADO_ACADEMICO"] == "RETIRADO"
    es_previo_inicio = f_ini_dt.notna() & (hoy_ts < f_ini_dt)
    sin_abono_previo = df["TOTAL_CUBIERTO"] <= 0.01
    es_adelanto_parcial = (df["TOTAL_CUBIERTO"] + 0.01) < df["CUOTA_PACTADA"]

    df["ESTADO_FINANCIERO"] = np.where(
        es_retirado,
        "RETIRADO",
        np.where(
            es_previo_inicio,
            np.where(
                sin_abono_previo,
                "PENDIENTE PAGO",
                np.where(es_adelanto_parcial, "ADELANTADO", "MATRICULADO"),
            ),
            np.where(df["SALDO_VENCIDO"] <= 0.01, "AL DÍA", "ATRASADO"),
        ),
    )
    return df


# ==============================================================================
# CARGA INTEGRAL DEL SISTEMA DESDE GOOGLE SHEETS (CON CACHÉ DE SESIÓN)
# ==============================================================================
def obtener_datos_sistema(forzar_gsheets=False):
    if "_datos_sistema_mem" in st.session_state and not forzar_gsheets:
        return st.session_state["_datos_sistema_mem"]

    if "_sheets_mem" not in st.session_state or forzar_gsheets:
        hojas_cacheadas = _cargar_hojas_gsheets_cacheadas()
        st.session_state["_sheets_mem"] = {
            k: v.copy() for k, v in hojas_cacheadas.items()
        }

    sheets = st.session_state["_sheets_mem"]
    df_alumnos = sheets["ALUMNOS"].copy()
    df_historial = sheets["HISTORIAL EDUCATIVO"].copy()
    df_pagos = sheets["PAGOS"].copy()
    df_catalogo = sheets["CATALOGO"].copy()
    df_trabajadores = sheets["TRABAJADORES"].copy()
    df_laboral = sheets["INFORMACIÓN LABORAL"].copy()

    hoy = datetime.date.today()

    for col_dni in ("DNI_APODERADO", "DNI_MENOR"):
        if not df_alumnos.empty and col_dni in df_alumnos.columns:
            df_alumnos[col_dni] = df_alumnos[col_dni].map(limpiar_dni)

    for df in (df_historial, df_pagos, df_trabajadores, df_laboral):
        if not df.empty and "DNI" in df.columns:
            df["DNI"] = df["DNI"].map(limpiar_dni)

    if not df_alumnos.empty:
        df_alumnos["CUOTA_PACTADA"] = limpiar_moneda_serie(df_alumnos["CUOTA_PACTADA"])
        df_alumnos["CUOTAS_A_PAGAR"] = (
            pd.to_numeric(df_alumnos["CUOTAS_A_PAGAR"], errors="coerce").fillna(1).astype(int)
        )
        if "MESES_PAUSADOS" not in df_alumnos.columns:
            df_alumnos["MESES_PAUSADOS"] = 0
        df_alumnos["MESES_PAUSADOS"] = (
            pd.to_numeric(df_alumnos["MESES_PAUSADOS"], errors="coerce").fillna(0).astype(int).clip(lower=0)
        )
        for col in [
            "APELLIDOS_APODERADO", "NOMBRES_APODERADO",
            "APELLIDOS_MENOR", "NOMBRES_MENOR",
            "PROGRAMA", "MODALIDAD", "SECCION", "ESTADO_ACADEMICO", "FRECUENCIA_PAGO",
        ]:
            if col not in df_alumnos.columns:
                df_alumnos[col] = ""
            df_alumnos[col] = (
                df_alumnos[col]
                .fillna("")
                .astype(str)
                .replace({"NAN": "", "nan": "", "None": ""})
                .str.strip()
                .str.upper()
            )
        df_alumnos["CELULAR_APODERADO"] = (
            df_alumnos["CELULAR_APODERADO"]
            .fillna("")
            .astype(str)
            .str.replace(r"\.0$", "", regex=True)
            .str.strip()
        )
        for col_f in ["FECHA_NACIMIENTO", "FECHA_INGRESO", "FECHA_PRIMER_PAGO"]:
            df_alumnos[col_f] = normalizar_columna_fecha_serie(df_alumnos[col_f])

    if not df_pagos.empty:
        df_pagos["FECHA"] = normalizar_columna_fecha_serie(df_pagos["FECHA"])
        for col_p in ["APELLIDOS", "NOMBRES", "METODO", "CONCEPTO"]:
            df_pagos[col_p] = (
                df_pagos[col_p]
                .fillna("")
                .astype(str)
                .replace({"NAN": "", "nan": "", "None": ""})
                .str.strip()
                .str.upper()
            )
        df_pagos["MONTO PAGADO"] = limpiar_moneda_serie(df_pagos["MONTO PAGADO"])
        df_pagos["DESCUENTO"] = limpiar_moneda_serie(df_pagos["DESCUENTO"])
        df_pagos["_BUSQ_INDEX"] = construir_indice_busqueda(
            df_pagos, ["DNI", "APELLIDOS", "NOMBRES", "CONCEPTO", "METODO"]
        )

    if not df_historial.empty:
        for col in ["APELLIDOS", "NOMBRES", "PROGRAMA", "ESTADO DEL PROGRAMA"]:
            df_historial[col] = (
                df_historial[col]
                .fillna("")
                .astype(str)
                .replace({"NAN": "", "nan": "", "None": ""})
                .str.strip()
                .str.upper()
            )
        df_historial["FECHA REGISTRO"] = normalizar_columna_fecha_serie(df_historial["FECHA REGISTRO"])

    if not df_catalogo.empty:
        for col in [
            "PROGRAMA", "RANGO DE EDAD", "MODALIDAD", "TURNO",
            "DIAS", "HORARIO", "SECCION", "DOCENTE", "AUXILIAR", "AMBIENTE", "ESTADO",
        ]:
            df_catalogo[col] = (
                df_catalogo[col]
                .fillna("")
                .astype(str)
                .replace({"NAN": "", "nan": "", "None": ""})
                .str.strip()
                .str.upper()
            )
        for col_f in ["FECHA INICIO", "FECHA TERMINO"]:
            df_catalogo[col_f] = normalizar_columna_fecha_serie(df_catalogo[col_f])

        df_catalogo["ESTADO"] = [
            determinar_estado_catalogo(fi, ft, est, hoy)
            for fi, ft, est in zip(
                df_catalogo["FECHA INICIO"], df_catalogo["FECHA TERMINO"], df_catalogo["ESTADO"]
            )
        ]

    if not df_trabajadores.empty:
        for col in ["APELLIDOS", "NOMBRES", "FORMACIÓN ACADÉMICA"]:
            df_trabajadores[col] = (
                df_trabajadores[col]
                .fillna("")
                .astype(str)
                .replace({"NAN": "", "nan": "", "None": ""})
                .str.strip()
                .str.upper()
            )
        df_trabajadores["CELULAR"] = (
            df_trabajadores["CELULAR"]
            .fillna("")
            .astype(str)
            .str.replace(r"\.0$", "", regex=True)
            .str.strip()
        )
        df_trabajadores["FECHA DE NACIMIENTO"] = normalizar_columna_fecha_serie(df_trabajadores["FECHA DE NACIMIENTO"])
        edades_sheet_prev = df_trabajadores["EDAD"].tolist()
        edades_recalc = []
        requiere_sync_edad = False
        for fn, ed in zip(df_trabajadores["FECHA DE NACIMIENTO"], edades_sheet_prev):
            if parsear_fecha_segura(fn):
                ed_calc = int(calcular_edad_adulto(fn, hoy))
                edades_recalc.append(ed_calc)
                try:
                    ed_prev_num = int(float(str(ed).strip())) if str(ed).strip() not in ("", "None", "nan", "NaN") else None
                except Exception:
                    ed_prev_num = None
                if ed_prev_num != ed_calc:
                    requiere_sync_edad = True
            else:
                try:
                    edades_recalc.append(int(float(str(ed).strip())) if str(ed).strip() not in ("", "None", "nan", "NaN") else "")
                except Exception:
                    edades_recalc.append("")
        df_trabajadores["EDAD"] = edades_recalc
        if requiere_sync_edad and (forzar_gsheets or not st.session_state.get("_trabajadores_edad_synced", False)):
            try:
                guardar_hoja_estandar_gsheets(
                    "TRABAJADORES",
                    df_trabajadores[TRABAJADORES_COLS_SHEET],
                    TRABAJADORES_COLS_SHEET,
                )
            except Exception:
                pass
            st.session_state["_trabajadores_edad_synced"] = True

    if not df_laboral.empty:
        for col in ["APELLIDOS", "NOMBRES", "MODALIDAD CONTRACTUAL", "CARGO", "DIAS LABORALES", "HORARIO"]:
            df_laboral[col] = (
                df_laboral[col]
                .fillna("")
                .astype(str)
                .replace({"NAN": "", "nan": "", "None": ""})
                .str.strip()
                .str.upper()
            )
        df_laboral["REMUNERACIÓN PERCIBIDA"] = limpiar_moneda_serie(df_laboral["REMUNERACIÓN PERCIBIDA"])
        for col_f in ["FECHA INGRESO", "FECHA DE SALIDA"]:
            df_laboral[col_f] = normalizar_columna_fecha_serie(df_laboral[col_f])
        df_laboral["DURACIÓN DEL CONTRATO "] = [
            calcular_duracion_contrato(fi, fs) or str(dur).strip()
            for fi, fs, dur in zip(
                df_laboral["FECHA INGRESO"],
                df_laboral["FECHA DE SALIDA"],
                df_laboral["DURACIÓN DEL CONTRATO "],
            )
        ]
        df_laboral["ESTADO_CONTRATO"] = [
            "FINALIZADO" if (parsear_fecha_segura(fs) is not None and hoy > parsear_fecha_segura(fs)) else "VIGENTE"
            for fs in df_laboral["FECHA DE SALIDA"]
        ]

    if not df_alumnos.empty and not df_catalogo.empty:
        cat_sec_map_df = df_catalogo.copy()
        cat_sec_map_df["_PROG_N"] = cat_sec_map_df["PROGRAMA"].map(normalizar_texto)
        cat_sec_map_df["_EST_PRIO"] = (
            cat_sec_map_df["ESTADO"].map({"ACTIVO": 0, "PROGRAMADO": 1, "TERMINADO": 2}).fillna(3)
        )
        cat_sec_map_df = cat_sec_map_df.sort_values("_EST_PRIO").drop_duplicates(subset=["_PROG_N"], keep="first")
        mapa_prog_a_sec = dict(zip(cat_sec_map_df["_PROG_N"], cat_sec_map_df["SECCION"]))
        sec_vacia_alu = df_alumnos["SECCION"].fillna("").astype(str).str.strip() == ""
        if sec_vacia_alu.any():
            df_alumnos.loc[sec_vacia_alu, "SECCION"] = (
                df_alumnos.loc[sec_vacia_alu, "PROGRAMA"]
                .map(lambda p: mapa_prog_a_sec.get(normalizar_texto(p), ""))
            )

    df_maestro = procesar_estado_financiero(df_alumnos, df_pagos, df_catalogo)
    if not df_maestro.empty:
        df_maestro["_BUSQ_INDEX"] = construir_indice_busqueda(
            df_maestro,
            [
                "DNI_MENOR", "APELLIDOS_MENOR", "NOMBRES_MENOR",
                "DNI_APODERADO", "APELLIDOS_APODERADO", "NOMBRES_APODERADO",
                "CELULAR_APODERADO", "PROGRAMA", "MODALIDAD", "SECCION",
            ],
        )

    df_record = construir_historial_consolidado(df_alumnos, df_historial)
    if not df_record.empty:
        df_record["_BUSQ_INDEX"] = construir_indice_busqueda(
            df_record,
            ["DNI_MENOR", "APELLIDOS_MENOR", "NOMBRES_MENOR", "APODERADO", "CELULAR_APODERADO", "PROGRAMA_ACTUAL", "SECCION"],
        )

    resultado = (
        df_alumnos,
        df_historial,
        df_pagos,
        df_catalogo,
        df_trabajadores,
        df_laboral,
        df_maestro,
        df_record,
    )
    st.session_state["_datos_sistema_mem"] = resultado
    return resultado


# ==============================================================================
# COMPONENTE REUTILIZABLE: CREACIÓN DE NUEVA SECCIÓN / CURSO EN CATÁLOGO
# ==============================================================================
def render_formulario_nueva_seccion(df_catalogo, df_trabajadores, lista_programas_catalogo, key_prefix="sec"):
    cat_top1, cat_top2 = st.columns([1.3, 1])
    opciones_progs_cat = lista_programas_catalogo + ["+ CREAR NUEVO PROGRAMA / TALLER..."]
    sel_prog_cat = cat_top1.selectbox(
        "Paso 1 · Selecciona el Programa o Curso",
        opciones_progs_cat,
        key=f"{key_prefix}_prog_sel",
    )
    c_turno = cat_top2.selectbox(
        "Paso 2 · Turno (A = Mañana · B = Tarde · C = Noche)",
        ["MAÑANA", "TARDE", "NOCHE"],
        key=f"{key_prefix}_turno_sel",
    )

    if sel_prog_cat == "+ CREAR NUEVO PROGRAMA / TALLER...":
        c_prog_input = st.text_input(
            "Nombre del nuevo programa o curso (ej. MINI SCHOOL, ESTIMULACIÓN ACUÁTICA)",
            key=f"{key_prefix}_prog_nuevo_txt",
        ).strip().upper()
        mapa_norm = {normalizar_texto(c): c for c in lista_programas_catalogo}
        c_programa = mapa_norm.get(normalizar_texto(c_prog_input), c_prog_input)
    else:
        c_programa = sel_prog_cat

    c_seccion, secs_ya_registradas = obtener_siguiente_seccion(df_catalogo, c_programa, c_turno)

    if c_programa:
        prev_txt = (
            f"Secciones existentes en turno {c_turno}: **{', '.join(secs_ya_registradas)}** · "
            if secs_ya_registradas
            else ""
        )
        st.info(
            f"**Vista previa:** {prev_txt}Se creará **{c_programa}** — Sección **{c_seccion}** ({c_turno})"
        )

    info_prog_base = PROGRAMAS_EXPLORA_DEFAULT[
        PROGRAMAS_EXPLORA_DEFAULT["PROGRAMA"] == c_programa
    ]
    sub_cat_prev = (
        df_catalogo[df_catalogo["PROGRAMA"].map(normalizar_texto) == normalizar_texto(c_programa)]
        if (not df_catalogo.empty and c_programa)
        else pd.DataFrame()
    )

    es_pre_inicial = "PRE INICIAL" in normalizar_texto(c_programa)
    if not sub_cat_prev.empty:
        fallback_rango = info_prog_base.iloc[0]["RANGO_EDAD"] if not info_prog_base.empty else ("3 A 4 AÑOS" if es_pre_inicial else "1 A 2 AÑOS")
        fallback_mod = info_prog_base.iloc[0]["MODALIDAD"] if not info_prog_base.empty else ("INDEPENDIENTE" if es_pre_inicial else "CON ACOMPAÑAMIENTO")
        rango_default = str(sub_cat_prev.iloc[-1].get("RANGO DE EDAD", fallback_rango)).strip() or fallback_rango
        mod_default = str(sub_cat_prev.iloc[-1].get("MODALIDAD", fallback_mod)).strip() or fallback_mod
    elif not info_prog_base.empty:
        rango_default = info_prog_base.iloc[0]["RANGO_EDAD"]
        mod_default = info_prog_base.iloc[0]["MODALIDAD"]
    elif es_pre_inicial:
        rango_default = "3 A 4 AÑOS"
        mod_default = "INDEPENDIENTE"
    else:
        rango_default = "1 A 2 AÑOS"
        mod_default = "CON ACOMPAÑAMIENTO"

    opciones_modalidad_form = list(MODALIDADES_PROGRAMA_OPCIONES)
    if mod_default and mod_default not in opciones_modalidad_form:
        opciones_modalidad_form = [mod_default] + opciones_modalidad_form
    idx_mod_def = opciones_modalidad_form.index(mod_default) if mod_default in opciones_modalidad_form else 0

    dias_default_sec = (
        ["LU", "MA", "MI", "JU", "VI"]
        if (es_pre_inicial or "REGULAR" in normalizar_texto(mod_default) or "COMPLETA" in normalizar_texto(mod_default))
        else ["LU", "MI", "VI"]
    )

    lista_personal = ["SIN ASIGNAR"]
    if not df_trabajadores.empty:
        lista_personal += sorted(
            (df_trabajadores["NOMBRES"] + " " + df_trabajadores["APELLIDOS"]).str.strip().unique().tolist()
        )

    hora_ini_def = datetime.time(9, 0) if c_turno == "MAÑANA" else (
        datetime.time(15, 30) if c_turno == "TARDE" else datetime.time(18, 30)
    )
    hora_fin_def = datetime.time(13, 0) if c_turno == "MAÑANA" else (
        datetime.time(17, 30) if c_turno == "TARDE" else datetime.time(20, 30)
    )

    with st.form(f"form_nuevo_catalogo_{key_prefix}", clear_on_submit=False):
        cat_m1, cat_m2, cat_m3 = st.columns([1, 1.15, 0.85])
        c_rango_edad = cat_m1.text_input("Rango de Edad", value=rango_default).strip().upper()
        c_modalidad = cat_m2.selectbox(
            "Modalidad (Con Acompañamiento · Independiente · Completa · Por Días)",
            opciones_modalidad_form,
            index=idx_mod_def,
        )
        c_ambiente = cat_m3.text_input("Ambiente / Sala (opcional)", placeholder="Ej. SALA SENSORIAL 1").strip().upper()

        cat_d1, cat_d2, cat_d3 = st.columns([1.6, 0.8, 0.8])
        c_dias_sel = cat_d1.multiselect(
            "Días de Clase (Regular: LU a VI · Interdiario: 3 días)",
            DIAS_SEMANA_OPCIONES,
            default=dias_default_sec,
            key=f"{key_prefix}_dias_ms",
        )
        c_hora_ini = cat_d2.time_input("Hora Inicio", value=hora_ini_def, step=900, key=f"{key_prefix}_h_ini")
        c_hora_fin = cat_d3.time_input("Hora Término", value=hora_fin_def, step=900, key=f"{key_prefix}_h_fin")

        cat_p1, cat_p2 = st.columns(2)
        if len(lista_personal) > 1:
            c_docente_sel = cat_p1.selectbox("Docente Responsable", lista_personal, key=f"{key_prefix}_doc_sel")
            c_docente_otro = cat_p1.text_input(
                "O escribe nombre de Docente (si no está en lista)",
                value="",
                placeholder="Dejar vacío para usar selección",
            ).strip().upper()
            c_auxiliar_sel = cat_p2.selectbox("Auxiliar Asignada (opcional)", lista_personal, key=f"{key_prefix}_aux_sel")
            c_docente = c_docente_otro if c_docente_otro else ("" if c_docente_sel == "SIN ASIGNAR" else c_docente_sel)
            c_auxiliar = "" if c_auxiliar_sel == "SIN ASIGNAR" else c_auxiliar_sel
        else:
            c_docente = cat_p1.text_input("Docente Responsable").strip().upper()
            c_auxiliar = cat_p2.text_input("Auxiliar Asignada (opcional)").strip().upper()

        cat_f1, cat_f2 = st.columns(2)
        c_fecha_inicio = cat_f1.date_input(
            "Fecha de Inicio",
            value=datetime.date.today(),
            format="DD/MM/YYYY",
        )
        c_fecha_termino = cat_f2.date_input(
            "Fecha de Término (opcional)",
            value=None,
            format="DD/MM/YYYY",
        )

        btn_label = f"Guardar {c_programa} — Sección {c_seccion}" if c_programa else "Guardar Nueva Sección"
        if st.form_submit_button(btn_label, type="primary", use_container_width=True):
            f_ini_parsed = parsear_fecha_segura(c_fecha_inicio)
            f_fin_parsed = parsear_fecha_segura(c_fecha_termino)

            if not c_programa:
                st.error("Selecciona o escribe el nombre del Programa o Curso.")
            elif not c_dias_sel:
                st.error("Selecciona al menos un día de clase.")
            elif c_hora_fin <= c_hora_ini:
                st.error("La hora de término debe ser posterior a la hora de inicio.")
            elif f_fin_parsed is not None and f_ini_parsed is not None and f_fin_parsed < f_ini_parsed:
                st.error("La Fecha de Término no puede ser anterior a la Fecha de Inicio.")
            else:
                with st.spinner("Registrando curso y sección en Google Sheets..."):
                    c_seccion_final, secs_actuales = obtener_siguiente_seccion(df_catalogo, c_programa, c_turno)
                    if c_seccion_final in secs_actuales:
                        st.error(f"La sección {c_seccion_final} ya existe para {c_programa}.")
                    else:
                        hoy_reg = datetime.date.today()
                        f_ini_str = f_ini_parsed.strftime("%Y-%m-%d") if f_ini_parsed else ""
                        f_fin_str = f_fin_parsed.strftime("%Y-%m-%d") if f_fin_parsed else ""
                        estado_inicial_sec = determinar_estado_catalogo(f_ini_str, f_fin_str, "", hoy_reg)
                        c_dias_fmt = formatear_dias_seleccionados(c_dias_sel)
                        c_horario_fmt = formatear_rango_horario(c_hora_ini, c_hora_fin)

                        nueva_sec = pd.DataFrame([{
                            "PROGRAMA": c_programa,
                            "RANGO DE EDAD": c_rango_edad,
                            "MODALIDAD": c_modalidad,
                            "TURNO": c_turno,
                            "DIAS": c_dias_fmt,
                            "HORARIO": c_horario_fmt,
                            "SECCION": c_seccion_final,
                            "DOCENTE": c_docente,
                            "AUXILIAR": c_auxiliar,
                            "AMBIENTE": c_ambiente,
                            "FECHA INICIO": f_ini_str,
                            "FECHA TERMINO": f_fin_str,
                            "ESTADO": estado_inicial_sec,
                        }])
                        base_cat = df_catalogo[CATALOGO_COLS_SHEET] if not df_catalogo.empty else pd.DataFrame(columns=CATALOGO_COLS_SHEET)
                        df_cat_upd = pd.concat([base_cat, nueva_sec], ignore_index=True)
                        guardar_hoja_estandar_gsheets("CATALOGO", df_cat_upd, CATALOGO_COLS_SHEET)
                        st.session_state["t1_panel_activo"] = None
                        st.session_state["t5_panel_activo"] = None
                        recargar_app(
                            f"Curso y sección creados: {c_programa} — Sección {c_seccion_final} ({c_turno}) · "
                            f"Inicio: {f_ini_str or 'Sin fecha'} · Término: {f_fin_str or 'Abierto'}."
                        )


# ==============================================================================
# CABECERA PRINCIPAL Y NAVEGACIÓN PERSISTENTE
# ==============================================================================
head_left, head_right = st.columns([5.2, 1.2])
with head_left:
    st.markdown(
        '<div class="explora-topbar">'
        '<span class="explora-kicker">Centro de Estimulación Temprana Explora · Chimbote</span>'
        '<h1 class="explora-title">SIGAF — Gestión Académica y Administrativa</h1>'
        '<p class="explora-subtitle">Control consolidado de matrículas, cobranzas, secciones pedagógicas y planilla</p>'
        '</div>',
        unsafe_allow_html=True,
    )
with head_right:
    st.write("")
    if st.button(
        "Actualizar datos",
        type="primary",
        use_container_width=True,
        help="Sincroniza la información más reciente desde Google Sheets",
    ):
        recargar_app("Información actualizada desde Google Sheets.", forzar_gsheets=True)

if "_toast_msg" in st.session_state:
    _msg_confirmacion = st.session_state.pop("_toast_msg")
    st.toast(_msg_confirmacion, icon="✅")

st.write("")

_forzar_carga = st.session_state.pop("_forzar_sync_gsheets", False)
(
    df_alumnos,
    df_historial,
    df_pagos,
    df_catalogo,
    df_trabajadores,
    df_laboral,
    df_maestro,
    df_record,
) = obtener_datos_sistema(forzar_gsheets=_forzar_carga)

cat_activos = (
    df_catalogo[df_catalogo["ESTADO"].isin(["ACTIVO", "PROGRAMADO"])]
    if not df_catalogo.empty
    else df_catalogo
)

lista_programas_catalogo = sorted(
    set(LISTA_PROGRAMAS_BASE)
    | (set(df_catalogo["PROGRAMA"].dropna().tolist()) if not df_catalogo.empty else set())
    | (set(df_maestro["PROGRAMA"].dropna().tolist()) if not df_maestro.empty else set())
)
lista_programas_catalogo = [p for p in lista_programas_catalogo if p]

PESTANAS_NAVEGACION = [
    "Dashboard",
    "Matrícula y Alumnos",
    "Finanzas y Balance",
    "Caja y Pagos",
    "Historial y Progresión",
    "Programas y Secciones",
    "Personal y Planilla",
]

if "nav_pestana_activa" not in st.session_state:
    st.session_state["nav_pestana_activa"] = "Dashboard"

nav_widths = [0.85, 1.35, 1.25, 0.95, 1.45, 1.40, 1.30]
nav_cols = st.columns(nav_widths, gap="small")
for col_nav, nombre_tab in zip(nav_cols, PESTANAS_NAVEGACION):
    es_activa = st.session_state["nav_pestana_activa"] == nombre_tab
    btn_nav_key = f"nav_tab_btn_{normalizar_texto(nombre_tab).replace(' ', '_')}"
    if col_nav.button(
        nombre_tab,
        type="primary" if es_activa else "secondary",
        use_container_width=True,
        key=btn_nav_key,
    ):
        if not es_activa:
            st.session_state["nav_pestana_activa"] = nombre_tab
            st.rerun()

pestana_activa = st.session_state["nav_pestana_activa"]
st.write("")


# ==============================================================================
# PESTAÑA 0: DASHBOARD EJECUTIVO (PANORAMA GENERAL DEL CENTRO)
# ==============================================================================
@_fragment
def render_tab0():
    hoy = datetime.date.today()

    if df_maestro.empty:
        ninos_en_curso = 0
        ninos_por_iniciar = 0
        ninos_unicos_activos = 0
        recaudado_total = 0.0
        contratado_activo = 0.0
        deuda_vencida = 0.0
        cant_atrasados = 0
    else:
        activos_df = df_maestro[df_maestro["ESTADO_ACADEMICO"].isin(["EN CURSO", "POR INICIAR"])]
        ninos_en_curso = int((df_maestro["ESTADO_ACADEMICO"] == "EN CURSO").sum())
        ninos_por_iniciar = int((df_maestro["ESTADO_ACADEMICO"] == "POR INICIAR").sum())
        ninos_unicos_activos = int(activos_df["DNI_MENOR"].nunique())
        recaudado_total = float(df_maestro["TOTAL_PAGADO"].sum())
        contratado_activo = float(activos_df["MONTO_TOTAL_CONTRATO"].sum())
        en_curso_df = df_maestro[df_maestro["ESTADO_ACADEMICO"] == "EN CURSO"]
        deuda_vencida = float(en_curso_df["SALDO_VENCIDO"].sum())
        cant_atrasados = int((en_curso_df["ESTADO_FINANCIERO"] == "ATRASADO").sum())

    sec_activas = int((df_catalogo["ESTADO"] == "ACTIVO").sum()) if not df_catalogo.empty else 0
    sec_prog = int((df_catalogo["ESTADO"] == "PROGRAMADO").sum()) if not df_catalogo.empty else 0
    total_sec_disp = sec_activas + sec_prog

    contratos_vig = (
        df_laboral[df_laboral["ESTADO_CONTRATO"] == "VIGENTE"]
        if not df_laboral.empty
        else pd.DataFrame()
    )
    planilla_mensual = float(contratos_vig["REMUNERACIÓN PERCIBIDA"].sum()) if not contratos_vig.empty else 0.0
    tasa_recaudacion = min(100, round((recaudado_total / contratado_activo) * 100)) if contratado_activo > 0 else 0

    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        render_kpi_card(
            "Niños Activos",
            f"{ninos_en_curso + ninos_por_iniciar}",
            f"{ninos_unicos_activos} menores únicos · {ninos_por_iniciar} por iniciar",
            "#1E4D5C",
        )
    with k2:
        render_kpi_card(
            "Cursos y Secciones",
            f"{total_sec_disp}",
            f"{sec_activas} en curso · {sec_prog} programadas",
            "#2E6F56",
        )
    with k3:
        render_kpi_card(
            "Recaudación Total",
            f"S/ {recaudado_total:,.2f}",
            f"{tasa_recaudacion}% del monto contratado activo",
            "#2B5B84",
        )
    with k4:
        render_kpi_card(
            "Saldo Vencido",
            f"S/ {deuda_vencida:,.2f}",
            f"{cant_atrasados} matrícula(s) con retraso",
            "#B43C3C" if deuda_vencida > 0 else "#2E6F56",
        )
    with k5:
        render_kpi_card(
            "Planilla Mensual",
            f"S/ {planilla_mensual:,.2f}",
            f"{len(contratos_vig)} contrato(s) vigente(s)",
            "#C86D44",
        )

    st.write("")

    col_etapas, col_finanzas = st.columns([1.25, 1])

    with col_etapas:
        render_section_header(
            "Población por Etapa y Programa",
            "Distribución de matrículas vigentes y secciones abiertas en catálogo",
        )
        colores_etapas = ["#1E4D5C", "#2E6F56", "#C86D44", "#2B5B84", "#6B5B95", "#0E7490"]
        activos_m = (
            df_maestro[df_maestro["ESTADO_ACADEMICO"].isin(["EN CURSO", "POR INICIAR"])]
            if not df_maestro.empty
            else pd.DataFrame()
        )
        total_act_ref = max(1, len(activos_m))

        etapas_mostrar = list(PROGRAMAS_EXPLORA_DEFAULT["PROGRAMA"].tolist())
        extras_set = set()
        if not df_catalogo.empty:
            for p_cat in df_catalogo["PROGRAMA"].unique().tolist():
                if p_cat and p_cat not in etapas_mostrar:
                    extras_set.add(p_cat)
        if not activos_m.empty:
            for p_alu in activos_m["PROGRAMA"].unique().tolist():
                if p_alu and p_alu not in etapas_mostrar:
                    extras_set.add(p_alu)
        etapas_mostrar.extend(sorted(extras_set))

        html_barras = ['<div class="surface-panel">']
        for idx_e, prog_nom in enumerate(etapas_mostrar):
            cant_p = int((activos_m["PROGRAMA"] == prog_nom).sum()) if not activos_m.empty else 0
            secs_p = (
                int(((df_catalogo["PROGRAMA"] == prog_nom) & (df_catalogo["ESTADO"].isin(["ACTIVO", "PROGRAMADO"]))).sum())
                if not df_catalogo.empty
                else 0
            )
            pct_p = round((cant_p / total_act_ref) * 100) if not activos_m.empty else 0
            color_bar = colores_etapas[idx_e % len(colores_etapas)]
            info_base = PROGRAMAS_EXPLORA_DEFAULT[PROGRAMAS_EXPLORA_DEFAULT["PROGRAMA"] == prog_nom]
            if not info_base.empty:
                rango_lbl = f" · {info_base.iloc[0]['RANGO_EDAD']}"
            elif not df_catalogo.empty:
                sub_c = df_catalogo[df_catalogo["PROGRAMA"] == prog_nom]
                r_cat = str(sub_c.iloc[-1].get("RANGO DE EDAD", "")).strip() if not sub_c.empty else ""
                rango_lbl = f" · {r_cat}" if r_cat else ""
            else:
                rango_lbl = ""

            html_barras.append(
                f'<div class="progress-row">'
                f'<div class="progress-row-top">'
                f'<span><strong>{prog_nom}</strong><span style="color:#849198; font-size:0.78rem;">{rango_lbl}</span></span>'
                f'<span style="font-variant-numeric: tabular-nums; color:#5A676E;">'
                f'<strong style="color:#1C2529;">{cant_p}</strong> niño(s) · {secs_p} sección(es) ({pct_p}%)'
                f'</span>'
                f'</div>'
                f'<div class="progress-track">'
                f'<div class="progress-fill" style="width: {pct_p}%; background-color: {color_bar};"></div>'
                f'</div>'
                f'</div>'
            )
        html_barras.append("</div>")
        st.markdown("".join(html_barras), unsafe_allow_html=True)

    with col_finanzas:
        render_section_header(
            "Estado de Cartera y Cobranzas",
            "Clasificación financiera de las matrículas registradas",
        )
        estados_fin_orden = [
            ("AL DÍA", "#2E6F56"),
            ("MATRICULADO", "#1E4D5C"),
            ("ADELANTADO", "#2B5B84"),
            ("PENDIENTE PAGO", "#D97706"),
            ("ATRASADO", "#B43C3C"),
            ("RETIRADO", "#849198"),
        ]
        total_reg_fin = max(1, len(df_maestro)) if not df_maestro.empty else 1
        html_fin = ['<div class="surface-panel">']
        for est_lbl, est_col in estados_fin_orden:
            cant_f = int((df_maestro["ESTADO_FINANCIERO"] == est_lbl).sum()) if not df_maestro.empty else 0
            pct_f = round((cant_f / total_reg_fin) * 100) if not df_maestro.empty else 0
            html_fin.append(
                f'<div class="progress-row">'
                f'<div class="progress-row-top">'
                f'<span style="font-weight: 600; color: #1C2529;">{est_lbl}</span>'
                f'<span style="font-variant-numeric: tabular-nums; color: #5A676E;">'
                f'<strong style="color:#1C2529;">{cant_f}</strong> ({pct_f}%)'
                f'</span>'
                f'</div>'
                f'<div class="progress-track">'
                f'<div class="progress-fill" style="width: {pct_f}%; background-color: {est_col};"></div>'
                f'</div>'
                f'</div>'
            )
        html_fin.append("</div>")
        st.markdown("".join(html_fin), unsafe_allow_html=True)

    st.write("")

    col_ocup, col_alertas = st.columns([1.45, 1])

    with col_ocup:
        render_section_header(
            "Ocupación por Sección y Turno",
            "Aforo actual de niños inscritos en las secciones activas y programadas",
        )
        if not df_catalogo.empty:
            cat_vis_dash = df_catalogo[df_catalogo["ESTADO"].isin(["ACTIVO", "PROGRAMADO"])].copy()
            if not cat_vis_dash.empty:
                if not df_maestro.empty:
                    alu_vig = df_maestro[df_maestro["ESTADO_ACADEMICO"].isin(["EN CURSO", "POR INICIAR"])]
                    conteo_d = (
                        alu_vig.groupby(["PROGRAMA", "SECCION"], as_index=False)
                        .agg(INSCRITOS=("DNI_MENOR", "count"))
                    )
                    cat_vis_dash = cat_vis_dash.merge(conteo_d, on=["PROGRAMA", "SECCION"], how="left")
                    cat_vis_dash["INSCRITOS"] = cat_vis_dash["INSCRITOS"].fillna(0).astype(int)
                else:
                    cat_vis_dash["INSCRITOS"] = 0

                cols_dash_sec = ["PROGRAMA", "SECCION", "TURNO", "DIAS", "HORARIO", "DOCENTE", "INSCRITOS", "ESTADO"]
                st.dataframe(
                    aplicar_estilo_estados(cat_vis_dash[cols_dash_sec]),
                    column_config={
                        "PROGRAMA": st.column_config.TextColumn("Programa / Curso", pinned=True),
                        "SECCION": st.column_config.TextColumn("Sección"),
                        "TURNO": st.column_config.TextColumn("Turno"),
                        "DIAS": st.column_config.TextColumn("Días"),
                        "HORARIO": st.column_config.TextColumn("Horario"),
                        "DOCENTE": st.column_config.TextColumn("Docente"),
                        "INSCRITOS": st.column_config.NumberColumn("Inscritos", format="%d"),
                        "ESTADO": st.column_config.TextColumn("Estado"),
                    },
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.info("No hay secciones activas o programadas en este momento.")
        else:
            st.info("Aún no se han registrado secciones en el catálogo.")

    with col_alertas:
        render_section_header(
            "Seguimiento Prioritario",
            "Alertas operativas de cobranza, contratos y asignación docente",
        )
        alertas_html = []

        if not df_maestro.empty:
            morosos = df_maestro[
                (df_maestro["ESTADO_ACADEMICO"] == "EN CURSO")
                & (df_maestro["SALDO_VENCIDO"] > 0.01)
            ].sort_values("SALDO_VENCIDO", ascending=False)
            for _, m_row in morosos.head(4).iterrows():
                sec_alerta = str(m_row.get("SECCION", "")).strip()
                detalle_prog_sec = f"{m_row['PROGRAMA']} - {sec_alerta}" if sec_alerta else f"{m_row['PROGRAMA']}"
                alertas_html.append(
                    f'<div class="alert-item" style="--alert-color: #B43C3C; --alert-bg: #FEF2F2;">'
                    f'<strong>Saldo vencido · S/ {float(m_row["SALDO_VENCIDO"]):,.2f}</strong><br>'
                    f'{m_row["APELLIDOS_MENOR"]}, {m_row["NOMBRES_MENOR"]} ({detalle_prog_sec})'
                    f'</div>'
                )

        if not df_laboral.empty:
            for _, l_row in df_laboral[df_laboral["ESTADO_CONTRATO"] == "VIGENTE"].iterrows():
                f_sal = parsear_fecha_segura(l_row.get("FECHA DE SALIDA"))
                if f_sal is not None and 0 <= (f_sal - hoy).days <= 30:
                    dias_rest = (f_sal - hoy).days
                    alertas_html.append(
                        f'<div class="alert-item" style="--alert-color: #A16207; --alert-bg: #FEFCE8;">'
                        f'<strong>Contrato por vencer en {dias_rest} día(s)</strong><br>'
                        f'{l_row["APELLIDOS"]}, {l_row["NOMBRES"]} · {l_row.get("CARGO", "")} (Vence: {f_sal.strftime("%d/%m/%Y")})'
                        f'</div>'
                    )

        if not df_catalogo.empty:
            sin_doc = df_catalogo[
                (df_catalogo["ESTADO"].isin(["ACTIVO", "PROGRAMADO"]))
                & (df_catalogo["DOCENTE"].str.strip() == "")
            ]
            for _, s_row in sin_doc.head(3).iterrows():
                alertas_html.append(
                    f'<div class="alert-item" style="--alert-color: #2B5B84; --alert-bg: #EFF6FF;">'
                    f'<strong>Sección sin docente asignado</strong><br>'
                    f'{s_row["PROGRAMA"]} — Sección {s_row["SECCION"]} ({s_row["TURNO"]} · {s_row["DIAS"]})'
                    f'</div>'
                )

        if alertas_html:
            st.markdown("".join(alertas_html), unsafe_allow_html=True)
        else:
            st.markdown(
                '<div class="alert-item" style="--alert-color: #2E6F56; --alert-bg: #ECFDF5;">'
                '<strong>Operación al día</strong><br>'
                'No se registran saldos vencidos, contratos próximos a vencer ni secciones sin docente.'
                '</div>',
                unsafe_allow_html=True,
            )


# ==============================================================================
# PESTAÑA 1: VISTA GENERAL + MATRÍCULA (NUEVO / AVANZA ETAPA / PARALELO / EDICIÓN)
# ==============================================================================
@_fragment
def render_tab1():
    if df_maestro.empty:
        activos = al_dia = atrasados = por_iniciar = retirados = df_maestro
    else:
        activos = df_maestro[df_maestro["ESTADO_ACADEMICO"] == "EN CURSO"]
        al_dia = activos[activos["ESTADO_FINANCIERO"] == "AL DÍA"]
        atrasados = activos[activos["ESTADO_FINANCIERO"] == "ATRASADO"]
        por_iniciar = df_maestro[df_maestro["ESTADO_ACADEMICO"] == "POR INICIAR"]
        retirados = df_maestro[df_maestro["ESTADO_ACADEMICO"] == "RETIRADO"]

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        render_kpi_card("Niños En Curso", f"{len(activos)}", "Asistencia regular", "#1E4D5C")
    with c2:
        render_kpi_card("Activos Al Día", f"{len(al_dia)}", "Sin cuotas vencidas", "#2E6F56")
    with c3:
        render_kpi_card("Activos Atrasados", f"{len(atrasados)}", "Requieren seguimiento", "#B43C3C")
    with c4:
        render_kpi_card("Por Iniciar", f"{len(por_iniciar)}", "Vacantes reservadas", "#2B5B84")
    with c5:
        render_kpi_card("Retirados", f"{len(retirados)}", "Histórico inactivo", "#849198")

    st.divider()

    render_section_header(
        "Acciones de Matrícula y Secciones",
        "Haz clic en el botón de la operación que deseas realizar",
    )

    if "t1_panel_activo" not in st.session_state:
        st.session_state["t1_panel_activo"] = None
    if "t1_subtipo_mat" not in st.session_state:
        st.session_state["t1_subtipo_mat"] = "nuevo"

    panel_t1 = st.session_state["t1_panel_activo"]

    b1, b2, b3, b4, b5, b6 = st.columns(6)
    if b1.button(
        "+ Matricular Alumno",
        type="primary" if panel_t1 == "matricular" else "secondary",
        use_container_width=True,
        key="btn_t1_open_mat",
    ):
        st.session_state["t1_panel_activo"] = None if panel_t1 == "matricular" else "matricular"
        st.rerun()

    if b2.button(
        "Editar Alumno / Matrícula",
        type="primary" if panel_t1 == "editar" else "secondary",
        use_container_width=True,
        key="btn_t1_open_edit",
    ):
        st.session_state["t1_panel_activo"] = None if panel_t1 == "editar" else "editar"
        st.rerun()

    if b3.button(
        "Pausar / Retomar Alumno",
        type="primary" if panel_t1 == "pausar" else "secondary",
        use_container_width=True,
        key="btn_t1_open_pausa",
    ):
        st.session_state["t1_panel_activo"] = None if panel_t1 == "pausar" else "pausar"
        st.rerun()

    if b4.button(
        "Ampliar Meses / Renovación",
        type="primary" if panel_t1 == "ampliar" else "secondary",
        use_container_width=True,
        key="btn_t1_open_amp",
    ):
        st.session_state["t1_panel_activo"] = None if panel_t1 == "ampliar" else "ampliar"
        st.rerun()

    if b5.button(
        "Cambiar Estado Académico",
        type="primary" if panel_t1 == "estado" else "secondary",
        use_container_width=True,
        key="btn_t1_open_est",
    ):
        st.session_state["t1_panel_activo"] = None if panel_t1 == "estado" else "estado"
        st.rerun()

    if b6.button(
        "+ Nueva Sección en Catálogo",
        type="primary" if panel_t1 == "seccion" else "secondary",
        use_container_width=True,
        key="btn_t1_open_sec",
    ):
        st.session_state["t1_panel_activo"] = None if panel_t1 == "seccion" else "seccion"
        st.rerun()

    panel_t1 = st.session_state["t1_panel_activo"]

    if panel_t1 == "matricular":
        st.write("")
        h_mat1, h_mat2 = st.columns([5, 1])
        with h_mat1:
            render_action_banner("Registro de Matrícula de Menor")
        with h_mat2:
            if st.button("✕ Cerrar", key="close_t1_mat", use_container_width=True):
                st.session_state["t1_panel_activo"] = None
                st.rerun()

        sub_mat = st.session_state["t1_subtipo_mat"]
        sm1, sm2, sm3 = st.columns(3)
        if sm1.button(
            "Alumno Nuevo",
            type="primary" if sub_mat == "nuevo" else "secondary",
            use_container_width=True,
            key="btn_sub_nuevo",
        ):
            st.session_state["t1_subtipo_mat"] = "nuevo"
            st.rerun()
        if sm2.button(
            "Alumno Antiguo (Pasa de Programa)",
            type="primary" if sub_mat == "avanza" else "secondary",
            use_container_width=True,
            key="btn_sub_avanza",
        ):
            st.session_state["t1_subtipo_mat"] = "avanza"
            st.rerun()
        if sm3.button(
            "Alumno Antiguo (Taller en Paralelo)",
            type="primary" if sub_mat == "paralelo" else "secondary",
            use_container_width=True,
            key="btn_sub_paralelo",
        ):
            st.session_state["t1_subtipo_mat"] = "paralelo"
            st.rerun()

        sub_mat = st.session_state["t1_subtipo_mat"]
        st.write("")

        if sub_mat == "nuevo":
            m_top1, m_top2, m_top3 = st.columns([1.15, 1.55, 0.9])
            m_programa = m_top1.selectbox("1. Selecciona el Programa Explora", lista_programas_catalogo, key="mat_prog")
            secs_disponibles = (
                cat_activos[cat_activos["PROGRAMA"] == m_programa]
                if not cat_activos.empty
                else pd.DataFrame()
            )

            fecha_inicio_sec = None
            mod_sec_def = "COMPLETA"
            if not secs_disponibles.empty:
                opciones_sec = {
                    f"{r['SECCION']} [{r['ESTADO']}] — {r['TURNO']} ({r['DIAS']} | {r['HORARIO']}) - Prof. {r['DOCENTE'] or 'Por asignar'}": r
                    for _, r in secs_disponibles.iterrows()
                }
                sel_sec_label = m_top2.selectbox("2. Selecciona la Sección", list(opciones_sec.keys()), key="mat_sec")
                datos_sec = opciones_sec[sel_sec_label]
                m_seccion = datos_sec["SECCION"]
                fecha_inicio_sec = parsear_fecha_segura(datos_sec.get("FECHA INICIO"))
                mod_cat_sec = str(datos_sec.get("MODALIDAD", "")).strip().upper()
                if mod_cat_sec:
                    mod_sec_def = mod_cat_sec
            else:
                m_seccion = m_top2.text_input("2. Sección (ej. A1, B1)").strip().upper()
                info_b = PROGRAMAS_EXPLORA_DEFAULT[PROGRAMAS_EXPLORA_DEFAULT["PROGRAMA"] == m_programa]
                if not info_b.empty:
                    mod_sec_def = str(info_b.iloc[0]["MODALIDAD"]).strip().upper()

            opciones_mod_mat = list(dict.fromkeys(
                [mod_sec_def] + MODALIDADES_PROGRAMA_OPCIONES
                + (df_alumnos["MODALIDAD"].dropna().tolist() if not df_alumnos.empty else [])
            ))
            opciones_mod_mat = [m for m in opciones_mod_mat if str(m).strip()]
            m_modalidad = m_top3.selectbox("3. Modalidad", opciones_mod_mat, key=f"mat_mod_sel_{m_programa}_{m_seccion}")

            with st.form("form_nuevo_alumno", clear_on_submit=True):
                st.markdown("**Datos del Apoderado**")
                ap1, ap2, ap3, ap4 = st.columns([0.9, 1.1, 1.1, 0.9])
                n_dni_apo = ap1.text_input("DNI Apoderado (8 dígitos)").strip()
                n_ape_apo = ap2.text_input("Apellidos del Apoderado").strip().upper()
                n_nom_apo = ap3.text_input("Nombres del Apoderado").strip().upper()
                n_cel_apo = ap4.text_input("Celular").strip()

                st.markdown("**Datos del Menor**")
                mn1, mn2, mn3, mn4 = st.columns([0.9, 1.1, 1.1, 0.9])
                n_dni_men = mn1.text_input("DNI Menor (8 dígitos)").strip()
                n_ape_men = mn2.text_input("Apellidos del Menor").strip().upper()
                n_nom_men = mn3.text_input("Nombres del Menor").strip().upper()
                n_fnac_men = mn4.date_input(
                    "Fecha de Nacimiento",
                    value=datetime.date.today() - datetime.timedelta(days=365),
                    min_value=datetime.date(2018, 1, 1),
                    max_value=datetime.date.today(),
                    format="DD/MM/YYYY",
                )

                st.markdown("**Condiciones de Matrícula y Pago**")
                c_ing, c_frec, f_1, f_2, f_3 = st.columns(5)
                n_fecha_ing = c_ing.date_input("Fecha Ingreso", value=datetime.date.today(), format="DD/MM/YYYY")
                n_frecuencia = c_frec.selectbox("Frecuencia Pago", ["MENSUAL", "TRIMESTRAL", "SEMESTRAL"])
                n_cuota = f_1.number_input("Cuota Pactada (S/)", min_value=0.0, value=250.0, step=10.0)
                n_cuotas_pagar = f_2.number_input("Meses Pactados", min_value=1, value=2, step=1)
                default_primer_pago = fecha_inicio_sec if fecha_inicio_sec is not None else datetime.date.today()
                n_primer_pago = f_3.date_input("Fecha Primer Pago", value=default_primer_pago, format="DD/MM/YYYY")

                n_programas_previos = st.multiselect(
                    "Programas Explora llevados previamente por el menor (opcional)",
                    LISTA_PROGRAMAS_BASE,
                )

                if st.form_submit_button("Guardar Matrícula", type="primary", use_container_width=True):
                    dni_apo_fmt = limpiar_dni(n_dni_apo)
                    dni_men_fmt = limpiar_dni(n_dni_men)
                    if not dni_apo_fmt or not n_ape_apo or not dni_men_fmt or not n_ape_men or not n_nom_men or not m_seccion:
                        st.error("Completa los datos obligatorios del Apoderado, del Menor y la Sección.")
                    elif not df_alumnos.empty and dni_men_fmt in df_alumnos["DNI_MENOR"].values:
                        st.warning(
                            "El DNI del menor ya existe en la base de datos. Haz clic arriba en "
                            "'Alumno Antiguo (Pasa de Programa)' o 'Alumno Antiguo (Taller en Paralelo)'."
                        )
                    else:
                        with st.spinner("Registrando matrícula en Google Sheets..."):
                            edad_str = calcular_edad_menor(n_fnac_men)
                            f_ref_inicio = fecha_inicio_sec if fecha_inicio_sec is not None else n_primer_pago
                            est_acad_inicial = "POR INICIAR" if datetime.date.today() < f_ref_inicio else "EN CURSO"

                            nuevo_reg = pd.DataFrame([{
                                "DNI_APODERADO": dni_apo_fmt,
                                "APELLIDOS_APODERADO": n_ape_apo,
                                "NOMBRES_APODERADO": n_nom_apo,
                                "CELULAR_APODERADO": n_cel_apo,
                                "DNI_MENOR": dni_men_fmt,
                                "APELLIDOS_MENOR": n_ape_men,
                                "NOMBRES_MENOR": n_nom_men,
                                "FECHA_NACIMIENTO": n_fnac_men.strftime("%Y-%m-%d"),
                                "EDAD": edad_str,
                                "PROGRAMA": m_programa,
                                "MODALIDAD": m_modalidad,
                                "SECCION": m_seccion,
                                "FECHA_INGRESO": n_fecha_ing.strftime("%Y-%m-%d"),
                                "ESTADO_ACADEMICO": est_acad_inicial,
                                "FRECUENCIA_PAGO": n_frecuencia,
                                "CUOTA_PACTADA": float(n_cuota),
                                "CUOTAS_A_PAGAR": int(n_cuotas_pagar),
                                "FECHA_PRIMER_PAGO": n_primer_pago.strftime("%Y-%m-%d"),
                                "MESES_PAUSADOS": 0,
                            }])
                            df_actualizado = pd.concat([df_alumnos, nuevo_reg], ignore_index=True)
                            guardar_alumnos_gsheets(df_actualizado)

                            if n_programas_previos:
                                nuevos_hist = [
                                    {
                                        "DNI": dni_men_fmt,
                                        "APELLIDOS": n_ape_men,
                                        "NOMBRES": n_nom_men,
                                        "PROGRAMA": prog,
                                        "ESTADO DEL PROGRAMA": "CULMINADO",
                                        "FECHA REGISTRO": datetime.date.today().strftime("%Y-%m-%d"),
                                    }
                                    for prog in n_programas_previos
                                ]
                                base_hist = df_historial[HISTORIAL_COLS_SHEET] if not df_historial.empty else pd.DataFrame(columns=HISTORIAL_COLS_SHEET)
                                df_hist_upd = pd.concat([base_hist, pd.DataFrame(nuevos_hist)], ignore_index=True)
                                guardar_hoja_estandar_gsheets("HISTORIAL EDUCATIVO", df_hist_upd, HISTORIAL_COLS_SHEET)

                            st.session_state["t1_panel_activo"] = None
                            recargar_app(f"Matriculado: {n_ape_men}, {n_nom_men} ({edad_str}) en {m_programa} ({m_seccion}).")

        elif sub_mat == "avanza":
            if df_alumnos.empty:
                st.warning("No hay niños registrados todavía.")
            else:
                opciones_ant = {
                    f"{r['DNI_MENOR']} - {r['APELLIDOS_MENOR']}, {r['NOMBRES_MENOR']} | Actual: {r['PROGRAMA']} ({r['SECCION']}) [{r['ESTADO_ACADEMICO']}]": idx
                    for idx, r in df_alumnos.sort_values(["APELLIDOS_MENOR", "NOMBRES_MENOR"]).iterrows()
                }
                sel_ant_lbl = st.selectbox(
                    "Busca al menor por DNI o Apellidos (elige el registro que avanza de etapa)",
                    list(opciones_ant.keys()),
                    key="ant_buscar_alu",
                )
                idx_ant = opciones_ant[sel_ant_lbl]
                row_ant = df_alumnos.loc[idx_ant]
                dni_ant = row_ant["DNI_MENOR"]
                edad_ant = calcular_edad_menor(row_ant["FECHA_NACIMIENTO"]) or row_ant["EDAD"]
                prog_sugerido = sugerir_programa_por_edad(row_ant["FECHA_NACIMIENTO"])

                st.info(
                    f"**{row_ant['APELLIDOS_MENOR']}, {row_ant['NOMBRES_MENOR']}** (DNI: `{dni_ant}` · Edad actual: `{edad_ant}`) · "
                    f"**Apoderado:** {row_ant['APELLIDOS_APODERADO']}, {row_ant['NOMBRES_APODERADO']} · "
                    f"**Sugerido por edad:** `{prog_sugerido}`"
                )

                idx_default_prog = (
                    lista_programas_catalogo.index(prog_sugerido)
                    if prog_sugerido in lista_programas_catalogo
                    else 0
                )
                ap_p1, ap_p2, ap_p3 = st.columns([1.15, 1.55, 0.9])
                ant_programa = ap_p1.selectbox(
                    "1. Nuevo Programa Explora a llevar",
                    lista_programas_catalogo,
                    index=idx_default_prog,
                    key="ant_prog",
                )
                secs_ant = (
                    cat_activos[cat_activos["PROGRAMA"] == ant_programa]
                    if not cat_activos.empty
                    else pd.DataFrame()
                )
                mod_ant_def = str(row_ant.get("MODALIDAD", "")).strip().upper() or "COMPLETA"
                if not secs_ant.empty:
                    op_sec_ant = {
                        f"{r['SECCION']} [{r['ESTADO']}] — {r['TURNO']} ({r['DIAS']} | {r['HORARIO']}) - Prof. {r['DOCENTE'] or 'Por asignar'}": r
                        for _, r in secs_ant.iterrows()
                    }
                    sel_s_ant = ap_p2.selectbox("2. Selecciona la Sección", list(op_sec_ant.keys()), key="ant_sec")
                    d_s_ant = op_sec_ant[sel_s_ant]
                    ant_seccion = d_s_ant["SECCION"]
                    ant_f_ini = parsear_fecha_segura(d_s_ant.get("FECHA INICIO")) or datetime.date.today()
                    if str(d_s_ant.get("MODALIDAD", "")).strip():
                        mod_ant_def = str(d_s_ant.get("MODALIDAD", "")).strip().upper()
                else:
                    ant_seccion = ap_p2.text_input("2. Sección (ej. A1, B1)", key="ant_sec_txt").strip().upper()
                    ant_f_ini = datetime.date.today()

                opciones_mod_ant = list(dict.fromkeys(
                    [mod_ant_def] + MODALIDADES_PROGRAMA_OPCIONES
                    + (df_alumnos["MODALIDAD"].dropna().tolist() if not df_alumnos.empty else [])
                ))
                opciones_mod_ant = [m for m in opciones_mod_ant if str(m).strip()]
                ant_modalidad = ap_p3.selectbox("3. Modalidad", opciones_mod_ant, key=f"ant_mod_sel_{ant_programa}_{ant_seccion}")

                with st.form("form_alumno_antiguo", clear_on_submit=False):
                    ac1, ac2, ac3, ac4 = st.columns(4)
                    frec_lista = ["MENSUAL", "TRIMESTRAL", "SEMESTRAL"]
                    frec_act_str = str(row_ant.get("FRECUENCIA_PAGO", "MENSUAL")).strip().upper()
                    idx_frec_ant = frec_lista.index(frec_act_str) if frec_act_str in frec_lista else 0
                    ant_frecuencia = ac1.selectbox("Frecuencia de Pago", frec_lista, index=idx_frec_ant)

                    cuota_default_ant = float(row_ant["CUOTA_PACTADA"]) if float(row_ant["CUOTA_PACTADA"]) > 0 else 250.0
                    ant_cuota = ac2.number_input("Cuota del Nuevo Programa (S/)", min_value=0.0, value=cuota_default_ant, step=10.0)
                    ant_meses = ac3.number_input("Meses / Cuotas del Nuevo Programa", min_value=1, value=2, step=1)
                    ant_fecha_inicio = ac4.date_input("Fecha de Inicio / Primer Pago", value=ant_f_ini, format="DD/MM/YYYY")

                    cerrar_prog_previo = st.checkbox(
                        f"Marcar '{row_ant['PROGRAMA']}' como CULMINADO y abrir contrato limpio en el nuevo programa",
                        value=True,
                    )

                    if st.form_submit_button("Matricular en Siguiente Programa", type="primary", use_container_width=True):
                        if not ant_seccion:
                            st.error("Indica la sección del nuevo programa.")
                        else:
                            with st.spinner("Actualizando etapa del alumno..."):
                                df_hist_upd = df_historial[HISTORIAL_COLS_SHEET].copy() if not df_historial.empty else pd.DataFrame(columns=HISTORIAL_COLS_SHEET)
                                prog_prev_upper = str(row_ant["PROGRAMA"]).strip().upper()
                                est_nuevo = "POR INICIAR" if datetime.date.today() < ant_fecha_inicio else "EN CURSO"
                                df_alu_upd = df_alumnos.copy()

                                if cerrar_prog_previo and prog_prev_upper and prog_prev_upper != ant_programa:
                                    ya_culm = (
                                        not df_hist_upd.empty
                                        and (
                                            (df_hist_upd["DNI"] == dni_ant)
                                            & (df_hist_upd["PROGRAMA"] == prog_prev_upper)
                                            & (df_hist_upd["ESTADO DEL PROGRAMA"] == "CULMINADO")
                                        ).any()
                                    )
                                    if not ya_culm:
                                        fila_culm = pd.DataFrame([{
                                            "DNI": dni_ant,
                                            "APELLIDOS": row_ant["APELLIDOS_MENOR"],
                                            "NOMBRES": row_ant["NOMBRES_MENOR"],
                                            "PROGRAMA": prog_prev_upper,
                                            "ESTADO DEL PROGRAMA": "CULMINADO",
                                            "FECHA REGISTRO": datetime.date.today().strftime("%Y-%m-%d"),
                                        }])
                                        df_hist_upd = pd.concat([df_hist_upd, fila_culm], ignore_index=True)
                                        guardar_hoja_estandar_gsheets("HISTORIAL EDUCATIVO", df_hist_upd, HISTORIAL_COLS_SHEET)

                                    df_alu_upd.at[idx_ant, "EDAD"] = edad_ant
                                    df_alu_upd.at[idx_ant, "ESTADO_ACADEMICO"] = "CULMINADO"

                                    nueva_etapa_row = pd.DataFrame([{
                                        "DNI_APODERADO": row_ant["DNI_APODERADO"],
                                        "APELLIDOS_APODERADO": row_ant["APELLIDOS_APODERADO"],
                                        "NOMBRES_APODERADO": row_ant["NOMBRES_APODERADO"],
                                        "CELULAR_APODERADO": row_ant["CELULAR_APODERADO"],
                                        "DNI_MENOR": dni_ant,
                                        "APELLIDOS_MENOR": row_ant["APELLIDOS_MENOR"],
                                        "NOMBRES_MENOR": row_ant["NOMBRES_MENOR"],
                                        "FECHA_NACIMIENTO": row_ant["FECHA_NACIMIENTO"],
                                        "EDAD": edad_ant,
                                        "PROGRAMA": ant_programa,
                                        "MODALIDAD": ant_modalidad,
                                        "SECCION": ant_seccion,
                                        "FECHA_INGRESO": datetime.date.today().strftime("%Y-%m-%d"),
                                        "ESTADO_ACADEMICO": est_nuevo,
                                        "FRECUENCIA_PAGO": ant_frecuencia,
                                        "CUOTA_PACTADA": float(ant_cuota),
                                        "CUOTAS_A_PAGAR": int(ant_meses),
                                        "FECHA_PRIMER_PAGO": ant_fecha_inicio.strftime("%Y-%m-%d"),
                                        "MESES_PAUSADOS": 0,
                                    }])
                                    df_alu_upd = pd.concat([df_alu_upd, nueva_etapa_row], ignore_index=True)
                                else:
                                    df_alu_upd.at[idx_ant, "EDAD"] = edad_ant
                                    df_alu_upd.at[idx_ant, "PROGRAMA"] = ant_programa
                                    df_alu_upd.at[idx_ant, "MODALIDAD"] = ant_modalidad
                                    df_alu_upd.at[idx_ant, "SECCION"] = ant_seccion
                                    df_alu_upd.at[idx_ant, "ESTADO_ACADEMICO"] = est_nuevo
                                    df_alu_upd.at[idx_ant, "FRECUENCIA_PAGO"] = ant_frecuencia
                                    df_alu_upd.at[idx_ant, "CUOTA_PACTADA"] = float(ant_cuota)
                                    df_alu_upd.at[idx_ant, "CUOTAS_A_PAGAR"] = int(row_ant["CUOTAS_A_PAGAR"]) + int(ant_meses)
                                    df_alu_upd.at[idx_ant, "FECHA_PRIMER_PAGO"] = ant_fecha_inicio.strftime("%Y-%m-%d")

                                guardar_alumnos_gsheets(df_alu_upd)
                                st.session_state["t1_panel_activo"] = None
                                recargar_app(
                                    f"Menor {row_ant['APELLIDOS_MENOR']}, {row_ant['NOMBRES_MENOR']} "
                                    f"avanzó a {ant_programa} ({ant_seccion}) — Estado: {est_nuevo}."
                                )

        else:
            if df_alumnos.empty:
                st.warning("No hay niños registrados todavía.")
            else:
                df_unicos_par = (
                    df_alumnos.sort_values(["APELLIDOS_MENOR", "NOMBRES_MENOR"])
                    .drop_duplicates(subset=["DNI_MENOR"], keep="last")
                )
                opciones_par = {
                    f"{r['DNI_MENOR']} - {r['APELLIDOS_MENOR']}, {r['NOMBRES_MENOR']} (Apod: {r['APELLIDOS_APODERADO']})": r["DNI_MENOR"]
                    for _, r in df_unicos_par.iterrows()
                }
                sel_par_lbl = st.selectbox(
                    "Busca al menor por DNI o Apellidos",
                    list(opciones_par.keys()),
                    key="par_buscar_alu",
                )
                dni_par = opciones_par[sel_par_lbl]
                regs_menor_par = df_alumnos[df_alumnos["DNI_MENOR"] == dni_par]
                row_par = regs_menor_par.iloc[-1]

                progs_activos_par = regs_menor_par[
                    regs_menor_par["ESTADO_ACADEMICO"].isin(["EN CURSO", "POR INICIAR"])
                ]
                detalle_activos = [
                    f"{r['PROGRAMA']} ({r['SECCION']} - {r['ESTADO_ACADEMICO']})"
                    for _, r in progs_activos_par.iterrows()
                ]

                st.info(
                    f"**{row_par['APELLIDOS_MENOR']}, {row_par['NOMBRES_MENOR']}** (DNI: `{dni_par}`) · "
                    f"**Programas actuales activos (se mantendrán activos):** "
                    f"{', '.join(detalle_activos) if detalle_activos else 'Ninguno activo'}"
                )

                pp1, pp2, pp3 = st.columns([1.15, 1.55, 0.9])
                par_programa = pp1.selectbox("1. Segundo Programa / Taller en Paralelo", lista_programas_catalogo, key="par_prog")
                secs_par = (
                    cat_activos[cat_activos["PROGRAMA"] == par_programa]
                    if not cat_activos.empty
                    else pd.DataFrame()
                )
                mod_par_def = "COMPLETA"
                if not secs_par.empty:
                    op_sec_par = {
                        f"{r['SECCION']} [{r['ESTADO']}] — {r['TURNO']} ({r['DIAS']} | {r['HORARIO']}) - Prof. {r['DOCENTE'] or 'Por asignar'}": r
                        for _, r in secs_par.iterrows()
                    }
                    sel_s_par = pp2.selectbox("2. Selecciona la Sección", list(op_sec_par.keys()), key="par_sec")
                    d_s_par = op_sec_par[sel_s_par]
                    par_seccion = d_s_par["SECCION"]
                    par_f_ini = parsear_fecha_segura(d_s_par.get("FECHA INICIO")) or datetime.date.today()
                    if str(d_s_par.get("MODALIDAD", "")).strip():
                        mod_par_def = str(d_s_par.get("MODALIDAD", "")).strip().upper()
                else:
                    par_seccion = pp2.text_input("2. Sección (ej. A1, B1)", key="par_sec_txt").strip().upper()
                    par_f_ini = datetime.date.today()

                opciones_mod_par = list(dict.fromkeys(
                    [mod_par_def] + MODALIDADES_PROGRAMA_OPCIONES
                    + (df_alumnos["MODALIDAD"].dropna().tolist() if not df_alumnos.empty else [])
                ))
                opciones_mod_par = [m for m in opciones_mod_par if str(m).strip()]
                par_modalidad = pp3.selectbox("3. Modalidad", opciones_mod_par, key=f"par_mod_sel_{par_programa}_{par_seccion}")

                with st.form("form_programa_paralelo", clear_on_submit=False):
                    pc1, pc2, pc3, pc4 = st.columns(4)
                    par_frecuencia = pc1.selectbox("Frecuencia de Pago", ["MENSUAL", "TRIMESTRAL", "SEMESTRAL"])
                    par_cuota = pc2.number_input("Cuota Paralelo (S/)", min_value=0.0, value=250.0, step=10.0)
                    par_meses = pc3.number_input("Meses / Cuotas", min_value=1, value=2, step=1)
                    par_fecha_inicio = pc4.date_input("Primer Pago / Inicio", value=par_f_ini, format="DD/MM/YYYY")

                    if st.form_submit_button("Registrar Programa en Paralelo", type="primary", use_container_width=True):
                        if not par_seccion:
                            st.error("Indica la sección para el programa en paralelo.")
                        else:
                            ya_lleva_activo = (
                                (regs_menor_par["PROGRAMA"].map(normalizar_texto) == normalizar_texto(par_programa))
                                & (regs_menor_par["ESTADO_ACADEMICO"].isin(["EN CURSO", "POR INICIAR"]))
                            ).any()
                            if ya_lleva_activo:
                                st.error(
                                    f"{row_par['APELLIDOS_MENOR']}, {row_par['NOMBRES_MENOR']} ya tiene activo "
                                    f"**{par_programa}**."
                                )
                            else:
                                with st.spinner("Registrando programa paralelo..."):
                                    est_par_inicial = "POR INICIAR" if datetime.date.today() < par_fecha_inicio else "EN CURSO"
                                    edad_par = calcular_edad_menor(row_par["FECHA_NACIMIENTO"]) or row_par["EDAD"]
                                    nueva_fila_par = pd.DataFrame([{
                                        "DNI_APODERADO": row_par["DNI_APODERADO"],
                                        "APELLIDOS_APODERADO": row_par["APELLIDOS_APODERADO"],
                                        "NOMBRES_APODERADO": row_par["NOMBRES_APODERADO"],
                                        "CELULAR_APODERADO": row_par["CELULAR_APODERADO"],
                                        "DNI_MENOR": dni_par,
                                        "APELLIDOS_MENOR": row_par["APELLIDOS_MENOR"],
                                        "NOMBRES_MENOR": row_par["NOMBRES_MENOR"],
                                        "FECHA_NACIMIENTO": row_par["FECHA_NACIMIENTO"],
                                        "EDAD": edad_par,
                                        "PROGRAMA": par_programa,
                                        "MODALIDAD": par_modalidad,
                                        "SECCION": par_seccion,
                                        "FECHA_INGRESO": datetime.date.today().strftime("%Y-%m-%d"),
                                        "ESTADO_ACADEMICO": est_par_inicial,
                                        "FRECUENCIA_PAGO": par_frecuencia,
                                        "CUOTA_PACTADA": float(par_cuota),
                                        "CUOTAS_A_PAGAR": int(par_meses),
                                        "FECHA_PRIMER_PAGO": par_fecha_inicio.strftime("%Y-%m-%d"),
                                        "MESES_PAUSADOS": 0,
                                    }])
                                    df_alu_upd = pd.concat([df_alumnos, nueva_fila_par], ignore_index=True)
                                    guardar_alumnos_gsheets(df_alu_upd)
                                    st.session_state["t1_panel_activo"] = None
                                    recargar_app(
                                        f"Programa paralelo registrado: {row_par['APELLIDOS_MENOR']}, {row_par['NOMBRES_MENOR']} "
                                        f"ahora lleva {par_programa} ({par_seccion})."
                                    )

    elif panel_t1 == "editar":
        st.write("")
        hed1, hed2 = st.columns([5, 1])
        with hed1:
            render_action_banner("Editar Datos del Alumno, Apoderado o Condiciones de Matrícula")
        with hed2:
            if st.button("✕ Cerrar", key="close_t1_edit", use_container_width=True):
                st.session_state["t1_panel_activo"] = None
                st.rerun()

        if df_alumnos.empty:
            st.info("No hay alumnos registrados todavía.")
        else:
            opciones_ed_alu = {
                f"{r['DNI_MENOR']} - {r['APELLIDOS_MENOR']}, {r['NOMBRES_MENOR']} | {r['PROGRAMA']} ({r['SECCION']}) [{r['ESTADO_ACADEMICO']}]": idx
                for idx, r in df_alumnos.sort_values(["APELLIDOS_MENOR", "NOMBRES_MENOR"]).iterrows()
            }
            sel_ed_alu_lbl = st.selectbox(
                "Selecciona el registro de matrícula a editar",
                list(opciones_ed_alu.keys()),
                key="t1_edit_sel_alu",
            )
            idx_ed_alu = opciones_ed_alu[sel_ed_alu_lbl]
            row_ed_alu = df_alumnos.loc[idx_ed_alu]

            fnac_ed_def = parsear_fecha_segura(row_ed_alu.get("FECHA_NACIMIENTO")) or (
                datetime.date.today() - datetime.timedelta(days=365)
            )
            fing_ed_def = parsear_fecha_segura(row_ed_alu.get("FECHA_INGRESO")) or datetime.date.today()
            fpp_ed_def = parsear_fecha_segura(row_ed_alu.get("FECHA_PRIMER_PAGO")) or datetime.date.today()

            progs_ed_opts = list(dict.fromkeys(lista_programas_catalogo + [str(row_ed_alu["PROGRAMA"]).strip().upper()]))
            progs_ed_opts = [p for p in progs_ed_opts if p]
            idx_prog_ed = progs_ed_opts.index(str(row_ed_alu["PROGRAMA"]).strip().upper()) if str(row_ed_alu["PROGRAMA"]).strip().upper() in progs_ed_opts else 0

            mod_ed_act = str(row_ed_alu.get("MODALIDAD", "")).strip().upper()
            mods_ed_opts = list(dict.fromkeys(
                ([mod_ed_act] if mod_ed_act else [])
                + MODALIDADES_PROGRAMA_OPCIONES
                + (df_alumnos["MODALIDAD"].dropna().tolist() if not df_alumnos.empty else [])
                + (df_catalogo["MODALIDAD"].dropna().tolist() if not df_catalogo.empty else [])
            ))
            mods_ed_opts = [m for m in mods_ed_opts if str(m).strip()]
            idx_mod_ed = mods_ed_opts.index(mod_ed_act) if mod_ed_act in mods_ed_opts else 0

            estados_ed_opts = ["EN CURSO", "POR INICIAR", "CULMINADO", "EN RESERVA", "RETIRADO"]
            est_ed_act = str(row_ed_alu.get("ESTADO_ACADEMICO", "EN CURSO")).strip().upper()
            idx_est_ed = estados_ed_opts.index(est_ed_act) if est_ed_act in estados_ed_opts else 0

            frec_ed_opts = ["MENSUAL", "TRIMESTRAL", "SEMESTRAL"]
            frec_ed_act = str(row_ed_alu.get("FRECUENCIA_PAGO", "MENSUAL")).strip().upper()
            idx_frec_ed = frec_ed_opts.index(frec_ed_act) if frec_ed_act in frec_ed_opts else 0

            with st.form(f"form_editar_alumno_{idx_ed_alu}", clear_on_submit=False):
                st.markdown("**Datos del Apoderado**")
                eap1, eap2, eap3, eap4 = st.columns([0.9, 1.1, 1.1, 0.9])
                ed_dni_apo = eap1.text_input("DNI Apoderado", value=str(row_ed_alu["DNI_APODERADO"])).strip()
                ed_ape_apo = eap2.text_input("Apellidos Apoderado", value=str(row_ed_alu["APELLIDOS_APODERADO"])).strip().upper()
                ed_nom_apo = eap3.text_input("Nombres Apoderado", value=str(row_ed_alu["NOMBRES_APODERADO"])).strip().upper()
                ed_cel_apo = eap4.text_input("Celular", value=str(row_ed_alu["CELULAR_APODERADO"])).strip()

                st.markdown("**Datos del Menor**")
                emn1, emn2, emn3, emn4 = st.columns([0.9, 1.1, 1.1, 0.9])
                ed_dni_men = emn1.text_input("DNI Menor", value=str(row_ed_alu["DNI_MENOR"])).strip()
                ed_ape_men = emn2.text_input("Apellidos Menor", value=str(row_ed_alu["APELLIDOS_MENOR"])).strip().upper()
                ed_nom_men = emn3.text_input("Nombres Menor", value=str(row_ed_alu["NOMBRES_MENOR"])).strip().upper()
                ed_fnac_men = emn4.date_input(
                    "Fecha de Nacimiento",
                    value=fnac_ed_def,
                    min_value=datetime.date(2018, 1, 1),
                    max_value=datetime.date.today(),
                    format="DD/MM/YYYY",
                )
                emn4.caption(f"Edad calculada: **{calcular_edad_menor(ed_fnac_men)}**")

                st.markdown("**Programa, Modalidad, Sección y Condiciones Económicas**")
                ep1, ep_mod, ep2, ep3, ep4 = st.columns([1.15, 0.95, 0.65, 0.95, 0.95])
                ed_programa = ep1.selectbox("Programa", progs_ed_opts, index=idx_prog_ed)
                ed_modalidad = ep_mod.selectbox("Modalidad", mods_ed_opts, index=idx_mod_ed)
                ed_seccion = ep2.text_input("Sección", value=str(row_ed_alu["SECCION"])).strip().upper()
                ed_fecha_ing = ep3.date_input("Fecha Ingreso", value=fing_ed_def, format="DD/MM/YYYY")
                ed_est_acad = ep4.selectbox("Estado Académico", estados_ed_opts, index=idx_est_ed)

                pausas_actuales_ed = int(obtener_meses_pausa_alumno(df_alumnos.loc[[idx_ed_alu]])[0])
                ef1, ef2, ef3, ef4, ef5 = st.columns(5)
                ed_frecuencia = ef1.selectbox("Frecuencia Pago", frec_ed_opts, index=idx_frec_ed)
                ed_cuota = ef2.number_input("Cuota Pactada (S/)", min_value=0.0, value=float(row_ed_alu["CUOTA_PACTADA"]), step=10.0)
                ed_cuotas_pagar = ef3.number_input("Meses Totales", min_value=1, value=max(1, int(row_ed_alu["CUOTAS_A_PAGAR"])), step=1)
                ed_meses_pausados = ef4.number_input(
                    "Meses Pausados",
                    min_value=0,
                    max_value=24,
                    value=pausas_actuales_ed,
                    step=1,
                    help="Meses en que el alumno pausó asistencia y no se cobran (descuenta de Pactadas y Vencidas).",
                )
                ed_primer_pago = ef5.date_input("Fecha Primer Pago", value=fpp_ed_def, format="DD/MM/YYYY")

                sincronizar_identidad = st.checkbox(
                    "Sincronizar DNI / Apellidos / Nombres del menor en PAGOS e HISTORIAL EDUCATIVO si fueron modificados",
                    value=True,
                )

                if st.form_submit_button("Guardar Cambios de la Matrícula", type="primary", use_container_width=True):
                    dni_apo_clean = limpiar_dni(ed_dni_apo)
                    dni_men_clean = limpiar_dni(ed_dni_men)
                    if not dni_apo_clean or not ed_ape_apo or not dni_men_clean or not ed_ape_men or not ed_nom_men or not ed_seccion:
                        st.error("Completa todos los campos obligatorios del apoderado, menor, programa y sección.")
                    else:
                        with st.spinner("Actualizando ficha de matrícula en Google Sheets..."):
                            dni_men_prev = limpiar_dni(row_ed_alu["DNI_MENOR"])
                            edad_nueva_str = calcular_edad_menor(ed_fnac_men)

                            df_alu_upd = df_alumnos.copy()
                            df_alu_upd.at[idx_ed_alu, "DNI_APODERADO"] = dni_apo_clean
                            df_alu_upd.at[idx_ed_alu, "APELLIDOS_APODERADO"] = ed_ape_apo
                            df_alu_upd.at[idx_ed_alu, "NOMBRES_APODERADO"] = ed_nom_apo
                            df_alu_upd.at[idx_ed_alu, "CELULAR_APODERADO"] = ed_cel_apo
                            df_alu_upd.at[idx_ed_alu, "DNI_MENOR"] = dni_men_clean
                            df_alu_upd.at[idx_ed_alu, "APELLIDOS_MENOR"] = ed_ape_men
                            df_alu_upd.at[idx_ed_alu, "NOMBRES_MENOR"] = ed_nom_men
                            df_alu_upd.at[idx_ed_alu, "FECHA_NACIMIENTO"] = ed_fnac_men.strftime("%Y-%m-%d")
                            df_alu_upd.at[idx_ed_alu, "EDAD"] = edad_nueva_str
                            df_alu_upd.at[idx_ed_alu, "PROGRAMA"] = ed_programa
                            df_alu_upd.at[idx_ed_alu, "MODALIDAD"] = ed_modalidad
                            df_alu_upd.at[idx_ed_alu, "SECCION"] = ed_seccion
                            df_alu_upd.at[idx_ed_alu, "FECHA_INGRESO"] = ed_fecha_ing.strftime("%Y-%m-%d")
                            df_alu_upd.at[idx_ed_alu, "ESTADO_ACADEMICO"] = ed_est_acad
                            df_alu_upd.at[idx_ed_alu, "FRECUENCIA_PAGO"] = ed_frecuencia
                            df_alu_upd.at[idx_ed_alu, "CUOTA_PACTADA"] = float(ed_cuota)
                            df_alu_upd.at[idx_ed_alu, "CUOTAS_A_PAGAR"] = int(ed_cuotas_pagar)
                            df_alu_upd.at[idx_ed_alu, "MESES_PAUSADOS"] = int(ed_meses_pausados)
                            df_alu_upd.at[idx_ed_alu, "FECHA_PRIMER_PAGO"] = ed_primer_pago.strftime("%Y-%m-%d")
                            pausas_dict_ed = dict(st.session_state.get("_meses_pausa_manual", {}))
                            pausas_dict_ed[(dni_men_clean, normalizar_texto(ed_programa))] = int(ed_meses_pausados)
                            st.session_state["_meses_pausa_manual"] = pausas_dict_ed
                            guardar_alumnos_gsheets(df_alu_upd)

                            if sincronizar_identidad and dni_men_prev:
                                if not df_pagos.empty and (df_pagos["DNI"] == dni_men_prev).any():
                                    df_pag_sync = df_pagos[PAGOS_COLS_SHEET].copy()
                                    m_pag = df_pag_sync["DNI"] == dni_men_prev
                                    df_pag_sync.loc[m_pag, "DNI"] = dni_men_clean
                                    df_pag_sync.loc[m_pag, "APELLIDOS"] = ed_ape_men
                                    df_pag_sync.loc[m_pag, "NOMBRES"] = ed_nom_men
                                    guardar_hoja_estandar_gsheets("PAGOS", df_pag_sync, PAGOS_COLS_SHEET)

                                if not df_historial.empty and (df_historial["DNI"] == dni_men_prev).any():
                                    df_hist_sync = df_historial[HISTORIAL_COLS_SHEET].copy()
                                    m_hist = df_hist_sync["DNI"] == dni_men_prev
                                    df_hist_sync.loc[m_hist, "DNI"] = dni_men_clean
                                    df_hist_sync.loc[m_hist, "APELLIDOS"] = ed_ape_men
                                    df_hist_sync.loc[m_hist, "NOMBRES"] = ed_nom_men
                                    guardar_hoja_estandar_gsheets("HISTORIAL EDUCATIVO", df_hist_sync, HISTORIAL_COLS_SHEET)

                            st.session_state["t1_panel_activo"] = None
                            recargar_app(f"Matrícula actualizada: {ed_ape_men}, {ed_nom_men} ({ed_programa} - {ed_seccion}).")

    elif panel_t1 == "pausar":
        st.write("")
        hp1, hp2 = st.columns([5, 1])
        with hp1:
            render_action_banner("Pausar Matrícula Temporalmente o Reincorporar Alumno")
        with hp2:
            if st.button("✕ Cerrar", key="close_t1_pausa", use_container_width=True):
                st.session_state["t1_panel_activo"] = None
                st.rerun()

        if df_alumnos.empty:
            st.info("No hay alumnos registrados todavía.")
        else:
            st.markdown('<div class="surface-panel">', unsafe_allow_html=True)
            opciones_pausa = {
                f"{r['DNI_MENOR']} - {r['APELLIDOS_MENOR']}, {r['NOMBRES_MENOR']} | {r['PROGRAMA']} ({r['SECCION']}) [{r['ESTADO_ACADEMICO']}]": idx
                for idx, r in df_alumnos.sort_values(["APELLIDOS_MENOR", "NOMBRES_MENOR"]).iterrows()
            }
            sel_pausa_lbl = st.selectbox(
                "Selecciona el Menor",
                list(opciones_pausa.keys()),
                key="t1_pausa_sel_alu",
            )
            idx_pausa = opciones_pausa[sel_pausa_lbl]
            row_pausa = df_alumnos.loc[idx_pausa]
            pausa_actual_alu = int(obtener_meses_pausa_alumno(df_alumnos.loc[[idx_pausa]])[0])
            pactadas_orig_alu = int(row_pausa["CUOTAS_A_PAGAR"])
            pactadas_efec_alu = max(0, pactadas_orig_alu - pausa_actual_alu)

            st.info(
                f"**{row_pausa['APELLIDOS_MENOR']}, {row_pausa['NOMBRES_MENOR']}** · "
                f"Estado actual: **{row_pausa['ESTADO_ACADEMICO']}** · "
                f"Meses totales registrados: **{pactadas_orig_alu}** · "
                f"Meses pausados actuales: **{pausa_actual_alu}** → "
                f"Cuotas pactadas efectivas: **{pactadas_efec_alu}**"
            )

            accion_pausa = st.radio(
                "¿Qué acción deseas realizar?",
                [
                    "Pausar alumno temporalmente (marcar EN RESERVA y/o sumar meses en pausa)",
                    "Retomar / Reincorporar alumno (volver a EN CURSO y confirmar meses pausados)",
                ],
                key="t1_pausa_modo",
            )

            pc_1, pc_2 = st.columns([1.2, 1.8])
            if accion_pausa.startswith("Pausar"):
                nuevo_est_pausa = pc_1.selectbox(
                    "Estado durante la pausa",
                    ["EN RESERVA", "EN CURSO"],
                    index=0 if str(row_pausa["ESTADO_ACADEMICO"]).strip().upper() != "EN RESERVA" else 0,
                    help="Usa 'EN RESERVA' si el niño se ausenta desde ahora; usa 'EN CURSO' si ya regresó y solo registras meses pasados que no cursó.",
                    key="t1_pausa_est_sel",
                )
                nuevo_total_pausa = pc_2.number_input(
                    "Total acumulado de meses pausados (ej. 1 si faltó 1 mes)",
                    min_value=0,
                    max_value=24,
                    value=max(1, pausa_actual_alu),
                    step=1,
                    key="t1_pausa_num_pausar",
                )
                if st.button("Guardar Pausa del Alumno", type="primary", key="btn_guardar_pausa_alu"):
                    with st.spinner("Guardando pausa en Google Sheets..."):
                        df_alu_upd = df_alumnos.copy()
                        df_alu_upd.at[idx_pausa, "ESTADO_ACADEMICO"] = nuevo_est_pausa
                        df_alu_upd.at[idx_pausa, "MESES_PAUSADOS"] = int(nuevo_total_pausa)
                        pausas_dict = dict(st.session_state.get("_meses_pausa_manual", {}))
                        pausas_dict[(limpiar_dni(row_pausa["DNI_MENOR"]), normalizar_texto(row_pausa["PROGRAMA"]))] = int(nuevo_total_pausa)
                        st.session_state["_meses_pausa_manual"] = pausas_dict
                        guardar_alumnos_gsheets(df_alu_upd)
                        st.session_state["t1_panel_activo"] = None
                        recargar_app(
                            f"Pausa actualizada para {row_pausa['APELLIDOS_MENOR']}, {row_pausa['NOMBRES_MENOR']}: "
                            f"{int(nuevo_total_pausa)} mes(es) en pausa · Estado: {nuevo_est_pausa}."
                        )
            else:
                pc_1.text_input("Nuevo Estado Académico", value="EN CURSO", disabled=True, key="t1_retomar_est_vis")
                nuevo_total_retomar = pc_2.number_input(
                    "Total de meses que estuvo pausado (no se cobrarán)",
                    min_value=0,
                    max_value=24,
                    value=max(1, pausa_actual_alu),
                    step=1,
                    key="t1_pausa_num_retomar",
                )
                if st.button("Reincorporar Alumno (EN CURSO)", type="primary", key="btn_retomar_alu"):
                    with st.spinner("Reincorporando alumno en Google Sheets..."):
                        df_alu_upd = df_alumnos.copy()
                        df_alu_upd.at[idx_pausa, "ESTADO_ACADEMICO"] = "EN CURSO"
                        df_alu_upd.at[idx_pausa, "MESES_PAUSADOS"] = int(nuevo_total_retomar)
                        pausas_dict = dict(st.session_state.get("_meses_pausa_manual", {}))
                        pausas_dict[(limpiar_dni(row_pausa["DNI_MENOR"]), normalizar_texto(row_pausa["PROGRAMA"]))] = int(nuevo_total_retomar)
                        st.session_state["_meses_pausa_manual"] = pausas_dict
                        guardar_alumnos_gsheets(df_alu_upd)
                        st.session_state["t1_panel_activo"] = None
                        recargar_app(
                            f"Alumno reincorporado (EN CURSO): {row_pausa['APELLIDOS_MENOR']}, {row_pausa['NOMBRES_MENOR']} "
                            f"con {int(nuevo_total_retomar)} mes(es) pausado(s) descontado(s)."
                        )
            st.markdown("</div>", unsafe_allow_html=True)

    elif panel_t1 == "ampliar":
        st.write("")
        h_amp1, h_amp2 = st.columns([5, 1])
        with h_amp1:
            render_action_banner("Ampliación de Meses / Renovación de Permanencia")
        with h_amp2:
            if st.button("✕ Cerrar", key="close_t1_amp", use_container_width=True):
                st.session_state["t1_panel_activo"] = None
                st.rerun()

        if df_alumnos.empty:
            st.info("No hay alumnos registrados todavía.")
        else:
            st.markdown('<div class="surface-panel">', unsafe_allow_html=True)
            opciones_ext = {
                f"{r['DNI_MENOR']} - {r['APELLIDOS_MENOR']}, {r['NOMBRES_MENOR']} | {r['PROGRAMA']} ({r['SECCION']}) - {int(r['CUOTAS_A_PAGAR'])} meses": idx
                for idx, r in df_alumnos.sort_values(["APELLIDOS_MENOR", "NOMBRES_MENOR"]).iterrows()
            }
            ex1, ex2 = st.columns([2, 1])
            sel_ext_label = ex1.selectbox("Selecciona Menor", list(opciones_ext.keys()), key="ext_alu")
            idx_ext = opciones_ext[sel_ext_label]
            row_ext = df_alumnos.loc[idx_ext]

            meses_act = int(row_ext["CUOTAS_A_PAGAR"])
            meses_extra = ex2.number_input("Meses adicionales (+1, +2, +3...)", min_value=1, max_value=12, value=1, step=1)
            st.caption(f"Permanencia pactada actual en **{row_ext['PROGRAMA']}**: **{meses_act} meses** → Nuevo total: **{meses_act + int(meses_extra)} meses**.")
            if st.button("Aplicar Ampliación de Meses", type="primary", key="btn_ext_meses"):
                with st.spinner("Actualizando permanencia..."):
                    df_alu_upd = df_alumnos.copy()
                    nuevo_total = meses_act + int(meses_extra)
                    df_alu_upd.at[idx_ext, "CUOTAS_A_PAGAR"] = nuevo_total
                    guardar_alumnos_gsheets(df_alu_upd)
                    st.session_state["t1_panel_activo"] = None
                    recargar_app(
                        f"Permanencia actualizada de {meses_act} a {nuevo_total} meses para "
                        f"{row_ext['APELLIDOS_MENOR']}, {row_ext['NOMBRES_MENOR']}."
                    )
            st.markdown("</div>", unsafe_allow_html=True)

    elif panel_t1 == "estado":
        st.write("")
        h_est1, h_est2 = st.columns([5, 1])
        with h_est1:
            render_action_banner("Cambio de Estado Académico (Retiro / Culminado / Reserva)")
        with h_est2:
            if st.button("✕ Cerrar", key="close_t1_est", use_container_width=True):
                st.session_state["t1_panel_activo"] = None
                st.rerun()

        if df_alumnos.empty:
            st.info("No hay alumnos registrados todavía.")
        else:
            st.markdown('<div class="surface-panel">', unsafe_allow_html=True)
            opciones_alum = {
                f"{r['DNI_MENOR']} - {r['APELLIDOS_MENOR']}, {r['NOMBRES_MENOR']} ({r['PROGRAMA']} - {r['SECCION']}) [{r['ESTADO_ACADEMICO']}]": idx
                for idx, r in df_alumnos.sort_values(["APELLIDOS_MENOR", "NOMBRES_MENOR"]).iterrows()
            }
            ce1, ce2 = st.columns([2, 1])
            sel_edit = ce1.selectbox("Seleccionar Menor", list(opciones_alum.keys()), key="edit_est_sel")
            nuevo_estado = ce2.selectbox(
                "Nuevo Estado Académico",
                ["EN CURSO", "POR INICIAR", "RETIRADO", "CULMINADO", "EN RESERVA"],
                key="edit_est_val",
            )
            idx_est_preview = opciones_alum[sel_edit]
            pausa_prev_est = int(obtener_meses_pausa_alumno(df_alumnos.loc[[idx_est_preview]])[0])
            meses_pausa_ed = st.number_input(
                "Meses de pausa / ausencia temporal a descontar de deuda (0 si no aplica)",
                min_value=0,
                max_value=24,
                value=pausa_prev_est,
                step=1,
                key="edit_est_meses_pausa",
            )
            registrar_en_historial = st.checkbox(
                "Si pasa a CULMINADO, registrar también en Historial Educativo",
                value=True,
                key="chk_hist_culm",
            )
            if st.button("Guardar Nuevo Estado", type="primary", key="btn_upd_est"):
                with st.spinner("Actualizando estado académico..."):
                    df_alu_upd = df_alumnos.copy()
                    idx = opciones_alum[sel_edit]
                    row_ed = df_alu_upd.loc[idx]
                    df_alu_upd.at[idx, "ESTADO_ACADEMICO"] = nuevo_estado
                    df_alu_upd.at[idx, "MESES_PAUSADOS"] = int(meses_pausa_ed)
                    pausas_dict = dict(st.session_state.get("_meses_pausa_manual", {}))
                    clave_pausa = (limpiar_dni(row_ed["DNI_MENOR"]), normalizar_texto(row_ed["PROGRAMA"]))
                    pausas_dict[clave_pausa] = int(meses_pausa_ed)
                    st.session_state["_meses_pausa_manual"] = pausas_dict
                    guardar_alumnos_gsheets(df_alu_upd)

                    if nuevo_estado == "CULMINADO" and registrar_en_historial:
                        ya_en_hist = (
                            not df_historial.empty
                            and (
                                (df_historial["DNI"] == row_ed["DNI_MENOR"])
                                & (df_historial["PROGRAMA"] == row_ed["PROGRAMA"])
                                & (df_historial["ESTADO DEL PROGRAMA"] == "CULMINADO")
                            ).any()
                        )
                        if not ya_en_hist:
                            nueva_h = pd.DataFrame([{
                                "DNI": row_ed["DNI_MENOR"],
                                "APELLIDOS": row_ed["APELLIDOS_MENOR"],
                                "NOMBRES": row_ed["NOMBRES_MENOR"],
                                "PROGRAMA": row_ed["PROGRAMA"],
                                "ESTADO DEL PROGRAMA": "CULMINADO",
                                "FECHA REGISTRO": datetime.date.today().strftime("%Y-%m-%d"),
                            }])
                            base_hist = df_historial[HISTORIAL_COLS_SHEET] if not df_historial.empty else pd.DataFrame(columns=HISTORIAL_COLS_SHEET)
                            guardar_hoja_estandar_gsheets(
                                "HISTORIAL EDUCATIVO",
                                pd.concat([base_hist, nueva_h], ignore_index=True),
                                HISTORIAL_COLS_SHEET,
                            )

                    st.session_state["t1_panel_activo"] = None
                    recargar_app(f"Estado académico actualizado a {nuevo_estado}.")
            st.markdown("</div>", unsafe_allow_html=True)

    elif panel_t1 == "seccion":
        st.write("")
        h_sec1, h_sec2 = st.columns([5, 1])
        with h_sec1:
            render_action_banner("Apertura de Nuevo Curso o Sección en Catálogo")
        with h_sec2:
            if st.button("✕ Cerrar", key="close_t1_sec", use_container_width=True):
                st.session_state["t1_panel_activo"] = None
                st.rerun()

        render_formulario_nueva_seccion(
            df_catalogo,
            df_trabajadores,
            lista_programas_catalogo,
            key_prefix="t1_cat",
        )

    st.divider()

    render_section_header(
        "Directorio General de Alumnos Matriculados",
        "Filtra por modalidad, etapa pedagógica, sección o busca directamente por DNI y apellidos",
    )

    f1, f2, f3, f4, f5 = st.columns(5)
    mods_extra_t1 = sorted(
        {
            str(m).strip().upper()
            for m in (
                (df_catalogo["MODALIDAD"].dropna().tolist() if not df_catalogo.empty else [])
                + (df_maestro["MODALIDAD"].dropna().tolist() if not df_maestro.empty and "MODALIDAD" in df_maestro.columns else [])
                + (df_maestro["MODALIDAD_PROGRAMA"].dropna().tolist() if not df_maestro.empty and "MODALIDAD_PROGRAMA" in df_maestro.columns else [])
            )
            if str(m).strip() and str(m).strip().upper() not in MODALIDADES_PROGRAMA_OPCIONES
        }
    )
    modalidades_disp = ["TODAS"] + MODALIDADES_PROGRAMA_OPCIONES + mods_extra_t1
    sel_modalidad = f1.selectbox("Modalidad", modalidades_disp, key="t1_mod")

    sel_programa = f2.selectbox("Programa Explora", ["TODOS"] + lista_programas_catalogo, key="t1_prog")

    if sel_programa != "TODOS":
        secs_cat = cat_activos[cat_activos["PROGRAMA"] == sel_programa]["SECCION"].tolist() if not cat_activos.empty else []
        secs_alu = df_maestro[df_maestro["PROGRAMA"] == sel_programa]["SECCION"].tolist() if not df_maestro.empty else []
        secciones_disp = ["TODAS"] + sorted({s for s in (secs_cat + secs_alu) if str(s).strip()})
    else:
        secs_cat = cat_activos["SECCION"].tolist() if not cat_activos.empty else []
        secs_alu = df_maestro["SECCION"].tolist() if not df_maestro.empty else []
        secciones_disp = ["TODAS"] + sorted({s for s in (secs_cat + secs_alu) if str(s).strip()})

    sel_seccion = f3.selectbox("Sección (A1, B1...)", secciones_disp, key="t1_sec")

    estados_acad = ["TODOS", "EN CURSO", "POR INICIAR", "CULMINADO", "EN RESERVA", "RETIRADO"]
    sel_est_acad = f4.selectbox("Estado Académico", estados_acad, key="t1_est")

    busqueda = normalizar_texto(
        f5.text_input("Buscar Menor o Apoderado", placeholder="DNI o apellidos...", key="t1_busq")
    )

    if sel_programa != "TODOS" and sel_seccion != "TODAS" and not cat_activos.empty:
        info_sec = cat_activos[
            (cat_activos["PROGRAMA"] == sel_programa) & (cat_activos["SECCION"] == sel_seccion)
        ]
        if not info_sec.empty:
            s_row = info_sec.iloc[0]
            f_ini_txt = str(s_row.get("FECHA INICIO", "")).strip()
            extra_ini = f" · Inicio: {f_ini_txt}" if f_ini_txt else ""
            aux_txt = f" · Auxiliar: {s_row['AUXILIAR']}" if s_row.get("AUXILIAR") else ""
            st.info(
                f"**{sel_programa} ({s_row.get('RANGO DE EDAD', '')}) — Sección {sel_seccion} [{s_row['ESTADO']}]** | "
                f"Modalidad: {s_row.get('MODALIDAD', '')} | Turno: {s_row['TURNO']} ({s_row['DIAS']} · {s_row['HORARIO']}) | "
                f"Docente: {s_row['DOCENTE'] or 'POR ASIGNAR'}{aux_txt}{extra_ini}"
            )

    if not df_maestro.empty:
        df_filtrado = df_maestro
        if sel_modalidad != "TODAS":
            sel_mod_norm = normalizar_texto(sel_modalidad)
            m_col = (
                df_filtrado["MODALIDAD"].map(normalizar_texto) == sel_mod_norm
                if "MODALIDAD" in df_filtrado.columns
                else pd.Series(False, index=df_filtrado.index)
            )
            mp_col = (
                df_filtrado["MODALIDAD_PROGRAMA"].map(normalizar_texto) == sel_mod_norm
                if "MODALIDAD_PROGRAMA" in df_filtrado.columns
                else pd.Series(False, index=df_filtrado.index)
            )
            df_filtrado = df_filtrado[m_col | mp_col]
        if sel_programa != "TODOS":
            df_filtrado = df_filtrado[df_filtrado["PROGRAMA"] == sel_programa]
        if sel_seccion != "TODAS":
            df_filtrado = df_filtrado[df_filtrado["SECCION"] == sel_seccion]
        if sel_est_acad != "TODOS":
            df_filtrado = df_filtrado[df_filtrado["ESTADO_ACADEMICO"] == sel_est_acad]
        if busqueda:
            df_filtrado = df_filtrado[df_filtrado["_BUSQ_INDEX"].str.contains(busqueda, regex=False, na=False)]

        extra_cols_alu_vis = [
            c for c in df_alumnos.columns
            if c not in ALUMNOS_COLS_INTERNAS
            and not str(c).startswith("_")
            and c in df_filtrado.columns
            and df_filtrado[c].fillna("").astype(str).str.strip().ne("").any()
        ]
        cols_vista = [
            "DNI_MENOR", "APELLIDOS_MENOR", "NOMBRES_MENOR", "EDAD",
            "DNI_APODERADO", "APELLIDOS_APODERADO", "NOMBRES_APODERADO", "CELULAR_APODERADO",
            "PROGRAMA", "MODALIDAD", "SECCION", "DOCENTE", "AUXILIAR",
            "ESTADO_ACADEMICO", "ESTADO_FINANCIERO",
        ] + extra_cols_alu_vis
        cols_vista = [c for c in cols_vista if c in df_filtrado.columns]
        st.dataframe(
            aplicar_estilo_estados(df_filtrado[cols_vista]),
            column_config={
                "DNI_MENOR": st.column_config.TextColumn("DNI Menor", pinned=True),
                "APELLIDOS_MENOR": st.column_config.TextColumn("Apellidos del Menor", pinned=True),
                "NOMBRES_MENOR": st.column_config.TextColumn("Nombres del Menor"),
                "EDAD": st.column_config.TextColumn("Edad"),
                "DNI_APODERADO": st.column_config.TextColumn("DNI Apoderado"),
                "APELLIDOS_APODERADO": st.column_config.TextColumn("Apellidos Apoderado"),
                "NOMBRES_APODERADO": st.column_config.TextColumn("Nombres Apoderado"),
                "CELULAR_APODERADO": st.column_config.TextColumn("Celular"),
                "PROGRAMA": st.column_config.TextColumn("Programa"),
                "MODALIDAD": st.column_config.TextColumn("Modalidad"),
                "SECCION": st.column_config.TextColumn("Sección"),
                "DOCENTE": st.column_config.TextColumn("Docente"),
                "AUXILIAR": st.column_config.TextColumn("Auxiliar"),
                "ESTADO_ACADEMICO": st.column_config.TextColumn("Estado Académico"),
                "ESTADO_FINANCIERO": st.column_config.TextColumn("Estado Financiero"),
            },
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("Aún no hay niños matriculados en la hoja ALUMNOS. Haz clic en '+ Matricular Alumno' arriba para registrar la primera matrícula.")


# ==============================================================================
# PESTAÑA 2: ESTADO FINANCIERO Y BALANCE OPERATIVO
# ==============================================================================
@_fragment
def render_tab2():
    recaudado_total = df_maestro["TOTAL_PAGADO"].sum() if not df_maestro.empty else 0.0
    descuentos_total = df_maestro["TOTAL_DESCUENTOS"].sum() if not df_maestro.empty else 0.0
    deuda_vencida_activos = (
        df_maestro[df_maestro["ESTADO_ACADEMICO"] == "EN CURSO"]["SALDO_VENCIDO"].sum()
        if not df_maestro.empty
        else 0.0
    )
    saldo_futuro_activos = (
        df_maestro[df_maestro["ESTADO_ACADEMICO"].isin(["EN CURSO", "POR INICIAR"])]["SALDO_RESTANTE_TOTAL"].sum()
        if not df_maestro.empty
        else 0.0
    )
    planilla_vigente = (
        df_laboral[df_laboral["ESTADO_CONTRATO"] == "VIGENTE"]["REMUNERACIÓN PERCIBIDA"].sum()
        if not df_laboral.empty
        else 0.0
    )

    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        render_kpi_card("Total Recaudado", f"S/ {recaudado_total:,.2f}", "Ingresos efectivos", "#2E6F56")
    with k2:
        render_kpi_card("Descuentos Otorgados", f"S/ {descuentos_total:,.2f}", "Bonificaciones aplicadas", "#2B5B84")
    with k3:
        render_kpi_card("Deuda Vencida", f"S/ {deuda_vencida_activos:,.2f}", "Alumnos en curso", "#B43C3C")
    with k4:
        render_kpi_card("Saldo por Cobrar", f"S/ {saldo_futuro_activos:,.2f}", "Cuotas futuras pactadas", "#1E4D5C")
    with k5:
        render_kpi_card("Planilla Mensual", f"S/ {planilla_vigente:,.2f}", "Contratos vigentes", "#C86D44")

    st.divider()

    if df_maestro.empty:
        st.info("No hay registros financieros de alumnos todavía.")
        return

    render_section_header(
        "Balance Detallado por Alumno y Contrato",
        "Control de cuotas vencidas, pagos realizados, descuentos y saldos exigibles",
    )

    ff1, ff2, ff3, ff4 = st.columns([1.3, 1, 1, 0.9])
    busq_fin = normalizar_texto(
        ff1.text_input(
            "Buscar por DNI o Apellido",
            placeholder="Ej: 75123456 o Villarreal...",
            key="fin_busq",
        )
    )
    sel_fin = ff2.selectbox(
        "Estado Financiero",
        ["TODOS", "AL DÍA", "ATRASADO", "ADELANTADO", "MATRICULADO", "PENDIENTE PAGO", "RETIRADO"],
        key="fin_estado",
    )
    sel_prog_fin = ff3.selectbox("Programa", ["TODOS"] + lista_programas_catalogo, key="fin_prog")

    if sel_prog_fin != "TODOS":
        secs_fin = ["TODAS"] + sorted(
            {
                s
                for s in (
                    (cat_activos[cat_activos["PROGRAMA"] == sel_prog_fin]["SECCION"].tolist() if not cat_activos.empty else [])
                    + df_maestro[df_maestro["PROGRAMA"] == sel_prog_fin]["SECCION"].tolist()
                )
                if str(s).strip()
            }
        )
    else:
        secs_fin = ["TODAS"] + sorted(
            {
                s
                for s in (
                    (cat_activos["SECCION"].tolist() if not cat_activos.empty else [])
                    + df_maestro["SECCION"].tolist()
                )
                if str(s).strip()
            }
        )
    sel_sec_fin = ff4.selectbox("Sección", secs_fin, key="fin_sec")

    df_fin_view = df_maestro
    if busq_fin:
        df_fin_view = df_fin_view[df_fin_view["_BUSQ_INDEX"].str.contains(busq_fin, regex=False, na=False)]
    if sel_fin != "TODOS":
        df_fin_view = df_fin_view[df_fin_view["ESTADO_FINANCIERO"] == sel_fin]
    if sel_prog_fin != "TODOS":
        df_fin_view = df_fin_view[df_fin_view["PROGRAMA"] == sel_prog_fin]
    if sel_sec_fin != "TODAS":
        df_fin_view = df_fin_view[df_fin_view["SECCION"] == sel_sec_fin]

    cols_fin = [
        "DNI_MENOR", "APELLIDOS_MENOR", "NOMBRES_MENOR",
        "APELLIDOS_APODERADO", "CELULAR_APODERADO",
        "PROGRAMA", "MODALIDAD", "SECCION",
        "CUOTA_PACTADA", "CUOTAS_PACTADAS_EFECTIVAS", "MESES_PAUSA_APLICADOS", "CUOTAS_VENCIDAS",
        "CUOTAS_PAGADAS", "CUOTAS_PENDIENTES", "DEUDA_EXIGIBLE",
        "TOTAL_PAGADO", "TOTAL_DESCUENTOS", "SALDO_VENCIDO",
        "SALDO_RESTANTE_TOTAL", "ESTADO_FINANCIERO",
    ]
    cols_fin = [c for c in cols_fin if c in df_fin_view.columns]
    cols_moneda_fin = [
        "CUOTA_PACTADA", "DEUDA_EXIGIBLE", "TOTAL_PAGADO",
        "TOTAL_DESCUENTOS", "SALDO_VENCIDO", "SALDO_RESTANTE_TOTAL",
    ]
    st.dataframe(
        aplicar_estilo_estados(df_fin_view[cols_fin], cols_moneda=cols_moneda_fin),
        column_config={
            "DNI_MENOR": st.column_config.TextColumn("DNI Menor", pinned=True),
            "APELLIDOS_MENOR": st.column_config.TextColumn("Apellidos del Menor", pinned=True),
            "NOMBRES_MENOR": st.column_config.TextColumn("Nombres del Menor"),
            "APELLIDOS_APODERADO": st.column_config.TextColumn("Apoderado"),
            "CELULAR_APODERADO": st.column_config.TextColumn("Celular"),
            "PROGRAMA": st.column_config.TextColumn("Programa"),
            "MODALIDAD": st.column_config.TextColumn("Modalidad"),
            "SECCION": st.column_config.TextColumn("Sección"),
            "CUOTA_PACTADA": st.column_config.TextColumn("Cuota Pactada"),
            "CUOTAS_PACTADAS_EFECTIVAS": st.column_config.NumberColumn("Pactadas", format="%d"),
            "MESES_PAUSA_APLICADOS": st.column_config.NumberColumn("Pausadas", format="%d"),
            "CUOTAS_VENCIDAS": st.column_config.NumberColumn("Vencidas", format="%d"),
            "CUOTAS_PAGADAS": st.column_config.NumberColumn("Pagadas", format="%d"),
            "CUOTAS_PENDIENTES": st.column_config.NumberColumn("Pendientes", format="%d"),
            "DEUDA_EXIGIBLE": st.column_config.TextColumn("Deuda Exigible"),
            "TOTAL_PAGADO": st.column_config.TextColumn("Total Pagado"),
            "TOTAL_DESCUENTOS": st.column_config.TextColumn("Descuentos"),
            "SALDO_VENCIDO": st.column_config.TextColumn("Saldo Vencido"),
            "SALDO_RESTANTE_TOTAL": st.column_config.TextColumn("Saldo Restante"),
            "ESTADO_FINANCIERO": st.column_config.TextColumn("Estado Financiero"),
        },
        use_container_width=True,
        hide_index=True,
    )

    if not df_fin_view.empty:
        csv_balance = df_fin_view[cols_fin].to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="Descargar Balance Filtrado (CSV)",
            data=csv_balance,
            file_name=f"Balance_Explora_{datetime.date.today().strftime('%Y%m%d')}.csv",
            mime="text/csv",
        )


# ==============================================================================
# PESTAÑA 3: REGISTRAR PAGOS (VINCULADO A MENOR Y APODERADO)
# ==============================================================================
@_fragment
def render_tab3():
    render_section_header(
        "Nuevo Registro de Pago o Abono",
        "Registra ingresos por matrícula, mensualidades o adelantos vinculados al menor",
    )

    if df_maestro.empty:
        st.warning("No hay menores matriculados todavía.")
    else:
        opciones_pago = {
            f"{r['DNI_MENOR']} - {r['APELLIDOS_MENOR']}, {r['NOMBRES_MENOR']} | {r['PROGRAMA']} ({r['SECCION']}) — Apod: {r['APELLIDOS_APODERADO']}": idx
            for idx, r in df_maestro.sort_values(["APELLIDOS_MENOR", "NOMBRES_MENOR"]).iterrows()
        }
        sel_alum_pago = st.selectbox(
            "Selecciona el Menor (DNI - Apellidos y Nombres | Apoderado)",
            list(opciones_pago.keys()),
            key="pago_sel_alu",
        )
        idx_sel_pago = opciones_pago[sel_alum_pago]
        info_alum = df_maestro.loc[idx_sel_pago]
        dni_menor_sel = info_alum["DNI_MENOR"]

        i1, i2, i3, i4 = st.columns(4)
        with i1:
            render_kpi_card("Cuota Pactada", f"S/ {float(info_alum['CUOTA_PACTADA']):.2f}", info_alum["FRECUENCIA_PAGO"], "#1E4D5C")
        with i2:
            pausas_info_caja = int(info_alum.get("MESES_PAUSA_APLICADOS", 0))
            pactadas_info_caja = int(info_alum.get("CUOTAS_PACTADAS_EFECTIVAS", info_alum["CUOTAS_A_PAGAR"]))
            sub_caja_plan = f"Progreso del plan ({pausas_info_caja} mes(es) en pausa)" if pausas_info_caja > 0 else "Progreso del plan"
            render_kpi_card("Cuotas Cubiertas", f"{int(info_alum['CUOTAS_PAGADAS'])} / {pactadas_info_caja}", sub_caja_plan, "#2B5B84")
        with i3:
            render_kpi_card("Saldo Vencido", f"S/ {float(info_alum['SALDO_VENCIDO']):.2f}", "Exigible a la fecha", "#B43C3C" if float(info_alum["SALDO_VENCIDO"]) > 0 else "#2E6F56")
        with i4:
            render_kpi_card("Estado Financiero", f"{info_alum['ESTADO_FINANCIERO']}", f"{info_alum['PROGRAMA']} ({info_alum['SECCION']})", "#C86D44")

        st.write("")

        with st.form("form_registrar_pago", clear_on_submit=True):
            p1, p2, p3, p4 = st.columns(4)
            p_fecha = p1.date_input("Fecha del Pago", value=datetime.date.today(), format="DD/MM/YYYY")
            p_metodo = p2.selectbox("Método de Pago", ["DIGITAL (YAPE/PLIN/TRANSF.)", "EFECTIVO", "POS / TARJETA"])
            p_monto = p3.number_input(
                "Monto Efectivo Pagado (S/)",
                min_value=0.0,
                value=float(info_alum["CUOTA_PACTADA"]),
                step=10.0,
            )
            p_descuento = p4.number_input("Descuento Otorgado (S/)", min_value=0.0, value=0.0, step=10.0)
            p_concepto = st.text_input(
                "Concepto / Observación (ej. MATRÍCULA, MENSUALIDAD ENERO, ADELANTO)"
            ).strip().upper()

            if st.form_submit_button("Registrar Pago en Caja", type="primary", use_container_width=True):
                if p_monto <= 0 and p_descuento <= 0:
                    st.error("Ingresa un monto pagado o un descuento mayor a S/ 0.00.")
                else:
                    with st.spinner("Registrando pago en Google Sheets..."):
                        f_ini_prog = parsear_fecha_segura(info_alum.get("_FECHA_INICIO_PROGRAMA"))
                        es_previo_inicio = (f_ini_prog is not None and p_fecha < f_ini_prog)
                        prog_label = str(info_alum["PROGRAMA"]).strip().upper()
                        concepto_default = (
                            f"ADELANTO {prog_label} - SEPARACION DE VACANTE"
                            if es_previo_inicio
                            else f"PAGO {prog_label}"
                        )
                        cant_progs_menor = (df_maestro["DNI_MENOR"] == dni_menor_sel).sum()
                        if p_concepto:
                            if cant_progs_menor > 1 and normalizar_texto(prog_label) not in normalizar_texto(p_concepto):
                                concepto_final = f"{p_concepto} ({prog_label})"
                            else:
                                concepto_final = p_concepto
                        else:
                            concepto_final = concepto_default

                        nueva_fila = pd.DataFrame([{
                            "FECHA": p_fecha.strftime("%Y-%m-%d"),
                            "DNI": dni_menor_sel,
                            "APELLIDOS": info_alum["APELLIDOS_MENOR"],
                            "NOMBRES": info_alum["NOMBRES_MENOR"],
                            "METODO": p_metodo,
                            "MONTO PAGADO": float(p_monto),
                            "DESCUENTO": float(p_descuento),
                            "CONCEPTO": concepto_final,
                        }])
                        base_pagos = df_pagos[PAGOS_COLS_SHEET] if not df_pagos.empty else pd.DataFrame(columns=PAGOS_COLS_SHEET)
                        df_pagos_upd = pd.concat([base_pagos, nueva_fila], ignore_index=True)
                        guardar_hoja_estandar_gsheets("PAGOS", df_pagos_upd, PAGOS_COLS_SHEET)
                        recargar_app(
                            f"Pago registrado para {info_alum['APELLIDOS_MENOR']}, {info_alum['NOMBRES_MENOR']} "
                            f"(Pagado: S/ {p_monto:.2f} · Descuento: S/ {p_descuento:.2f})."
                        )

    st.divider()
    render_section_header(
        "Historial de Movimientos Recientes",
        "Consulta y filtra todos los abonos y descuentos registrados en caja",
    )

    if not df_pagos.empty:
        bp1, bp2, bp3 = st.columns([1.4, 1.0, 1.6])
        busq_pagos = normalizar_texto(
            bp1.text_input(
                "Buscar pagos por DNI, Apellido, Nombre o Concepto",
                placeholder="Ej: 75123456 o EXPLORA KIDS...",
                key="pagos_hist_busq",
            )
        )
        metodos_disp = ["TODOS"] + sorted({str(m).strip().upper() for m in df_pagos["METODO"].dropna().tolist() if str(m).strip()})
        filtro_metodo_pago = bp2.selectbox("Filtrar por Método", metodos_disp, key="pagos_filtro_metodo")

        df_pagos_vis = df_pagos
        if busq_pagos:
            df_pagos_vis = df_pagos_vis[df_pagos_vis["_BUSQ_INDEX"].str.contains(busq_pagos, regex=False, na=False)]
        if filtro_metodo_pago != "TODOS":
            df_pagos_vis = df_pagos_vis[df_pagos_vis["METODO"] == filtro_metodo_pago]

        total_p_busq = df_pagos_vis["MONTO PAGADO"].sum()
        total_d_busq = df_pagos_vis["DESCUENTO"].sum()
        bp3.info(
            f"**Movimientos:** {len(df_pagos_vis)} · "
            f"**Pagado:** S/ {total_p_busq:,.2f} · "
            f"**Descuentos:** S/ {total_d_busq:,.2f}"
        )

        st.dataframe(
            aplicar_estilo_estados(df_pagos_vis[PAGOS_COLS_SHEET].iloc[::-1], cols_moneda=["MONTO PAGADO", "DESCUENTO"]),
            use_container_width=True,
            hide_index=True,
        )

        with st.expander("Anular / Eliminar Pago Registrado por Error"):
            opciones_anular = {
                f"Fila #{idx + 1} | {r['FECHA']} | {r['DNI']} - {r['APELLIDOS']}, {r['NOMBRES']} | S/ {float(r['MONTO PAGADO']):.2f} ({r['CONCEPTO']})": idx
                for idx, r in df_pagos.iloc[::-1].iterrows()
            }
            sel_anular_lbl = st.selectbox(
                "Selecciona el movimiento a anular",
                list(opciones_anular.keys()),
                key="sel_anular_pago",
            )
            confirmar_anulacion = st.checkbox(
                "Confirmo que deseo eliminar permanentemente este movimiento de la hoja PAGOS",
                key="chk_confirm_anular_pago",
            )
            if st.button("Eliminar Movimiento Seleccionado", type="secondary", key="btn_anular_pago"):
                if not confirmar_anulacion:
                    st.warning("Marca la casilla de confirmación antes de eliminar el pago.")
                else:
                    with st.spinner("Eliminando movimiento de PAGOS..."):
                        idx_drop = opciones_anular[sel_anular_lbl]
                        df_pagos_clean = df_pagos[PAGOS_COLS_SHEET].drop(index=idx_drop).reset_index(drop=True)
                        guardar_hoja_estandar_gsheets("PAGOS", df_pagos_clean, PAGOS_COLS_SHEET)
                        recargar_app("Movimiento eliminado y saldos recalculados correctamente.")
    else:
        st.info("No hay pagos registrados en la hoja PAGOS todavía.")


# ==============================================================================
# PESTAÑA 4: HISTORIAL EDUCATIVO Y PROGRESIÓN DEL MENOR
# ==============================================================================
@_fragment
def render_tab4():
    if df_record.empty:
        st.info("Aún no hay menores registrados para mostrar su historial educativo.")
        return

    en_pre_kinder = len(df_record[df_record["PROGRAMA_ACTUAL"].str.contains("PRE KINDER", na=False)])
    prom_av = int(round(df_record["AVANCE_NUM"].mean())) if not df_record.empty else 0

    r1, r2, r3, r4 = st.columns(4)
    with r1:
        render_kpi_card("Niños Registrados", f"{len(df_record)}", "Padrón histórico", "#1E4D5C")
    with r2:
        render_kpi_card("Programas Culminados", f"{int(df_record['CANT_CULMINADOS'].sum())}", "Etapas completadas", "#2E6F56")
    with r3:
        render_kpi_card("Etapa Pre Kinder", f"{en_pre_kinder}", "Nivel independiente", "#C86D44")
    with r4:
        render_kpi_card("Progresión Promedio", f"{prom_av}%", "Ruta pedagógica Explora", "#2B5B84")

    st.divider()

    render_section_header(
        "Historial Educativo y Progresión por Etapas",
        "Seguimiento evolutivo de cada menor a través de los niveles de estimulación temprana",
    )

    m1, m2 = st.columns([1.2, 1.8])
    sel_prog_hist = m1.selectbox("Filtrar por Programa Actual", ["TODOS"] + lista_programas_catalogo, key="mod_prog")
    busq_mod = normalizar_texto(
        m2.text_input("Buscar por DNI o Apellidos", placeholder="DNI o apellidos...", key="mod_busq")
    )

    df_rec_view = df_record
    if sel_prog_hist != "TODOS":
        df_rec_view = df_rec_view[df_rec_view["PROGRAMA_ACTUAL"].str.contains(sel_prog_hist, regex=False, na=False)]
    if busq_mod:
        df_rec_view = df_rec_view[df_rec_view["_BUSQ_INDEX"].str.contains(busq_mod, regex=False, na=False)]

    cols_rec_vista = [
        "DNI_MENOR", "APELLIDOS_MENOR", "NOMBRES_MENOR", "EDAD",
        "APODERADO", "CELULAR_APODERADO", "PROGRAMA_ACTUAL", "MODALIDAD", "SECCION",
        "ESTADO_ACADEMICO", "MESES_PACTADOS", "CANT_CULMINADOS",
        "PROGRAMAS_CULMINADOS", "SIGUIENTE_PROGRAMA_SUGERIDO",
    ]
    cols_rec_vista = [c for c in cols_rec_vista if c in df_rec_view.columns]
    st.dataframe(
        aplicar_estilo_estados(df_rec_view[cols_rec_vista]),
        column_config={
            "DNI_MENOR": st.column_config.TextColumn("DNI Menor", pinned=True),
            "APELLIDOS_MENOR": st.column_config.TextColumn("Apellidos del Menor", pinned=True),
            "NOMBRES_MENOR": st.column_config.TextColumn("Nombres del Menor"),
            "EDAD": st.column_config.TextColumn("Edad"),
            "APODERADO": st.column_config.TextColumn("Apoderado"),
            "CELULAR_APODERADO": st.column_config.TextColumn("Celular"),
            "PROGRAMA_ACTUAL": st.column_config.TextColumn("Programa Actual"),
            "MODALIDAD": st.column_config.TextColumn("Modalidad"),
            "SECCION": st.column_config.TextColumn("Sección"),
            "ESTADO_ACADEMICO": st.column_config.TextColumn("Estado"),
            "MESES_PACTADOS": st.column_config.NumberColumn("Meses Pactados", format="%d"),
            "CANT_CULMINADOS": st.column_config.NumberColumn("Culminados", format="%d"),
            "PROGRAMAS_CULMINADOS": st.column_config.TextColumn("Historial Culminado"),
            "SIGUIENTE_PROGRAMA_SUGERIDO": st.column_config.TextColumn("Siguiente Etapa Sugerida"),
        },
        use_container_width=True,
        hide_index=True,
    )

    st.divider()

    col_ficha, col_reg_prog = st.columns([1.3, 1])

    with col_ficha:
        render_section_header("Ficha de Desarrollo y Etapas del Menor")
        opciones_ficha = {
            f"{r['DNI_MENOR']} - {r['APELLIDOS_MENOR']}, {r['NOMBRES_MENOR']} ({r['EDAD']})": r["DNI_MENOR"]
            for _, r in df_record.sort_values(["APELLIDOS_MENOR", "NOMBRES_MENOR"]).iterrows()
        }
        sel_ficha_lbl = st.selectbox("Consultar Ficha de:", list(opciones_ficha.keys()), key="ficha_alu")
        dni_ficha = opciones_ficha[sel_ficha_lbl]
        rec_alu = df_record[df_record["DNI_MENOR"] == dni_ficha].iloc[0]

        fc1, fc2, fc3 = st.columns(3)
        fc1.info(f"**Edad Actual:** {rec_alu['EDAD']}")
        sec_ficha_txt = f" ({rec_alu['SECCION']})" if str(rec_alu.get("SECCION", "")).strip() else ""
        fc2.info(f"**Programa Actual:** {rec_alu['PROGRAMA_ACTUAL']}{sec_ficha_txt}")
        fc3.info(f"**Siguiente Etapa:** {rec_alu['SIGUIENTE_PROGRAMA_SUGERIDO']}")

        culm_set = {normalizar_texto(x) for x in rec_alu["PROGRAMAS_CULMINADOS"].split(" / ") if x != "NINGUNO"}
        ec_set = {normalizar_texto(x) for x in rec_alu["PROGRAMAS_EN_CURSO"].split(" / ") if x != "NINGUNO"}

        detalle_etapas = []
        for _, p_row in PROGRAMAS_EXPLORA_DEFAULT.iterrows():
            p_name = p_row["PROGRAMA"]
            pn = normalizar_texto(p_name)
            if pn in culm_set:
                sit = "CULMINADO"
            elif pn in ec_set:
                sit = "EN CURSO"
            else:
                sit = "PENDIENTE"
            detalle_etapas.append({
                "ETAPA": p_row["ORDEN_ETAPA"],
                "PROGRAMA EXPLORA": p_name,
                "RANGO DE EDAD": p_row["RANGO_EDAD"],
                "MODALIDAD": p_row["MODALIDAD"],
                "SITUACIÓN": sit,
            })
        st.dataframe(pd.DataFrame(detalle_etapas), use_container_width=True, hide_index=True)

    with col_reg_prog:
        render_section_header("Registrar Programa en Historial")
        opciones_hist_alu = {
            f"{r['DNI_MENOR']} - {r['APELLIDOS_MENOR']}, {r['NOMBRES_MENOR']}": r
            for _, r in df_record.sort_values(["APELLIDOS_MENOR", "NOMBRES_MENOR"]).iterrows()
        }
        sel_alu_hist = st.selectbox("Menor", list(opciones_hist_alu.keys()), key="sel_alu_hist")
        row_alu_hist = opciones_hist_alu[sel_alu_hist]

        with st.form("form_agregar_historial", clear_on_submit=True):
            prog_elegido = st.selectbox("Programa Explora", lista_programas_catalogo)
            prog_otro = st.text_input("O escribe otro taller/programa (opcional)").strip().upper()
            prog_estado = st.selectbox("Estado del Programa", ["CULMINADO", "EN CURSO", "RETIRADO"])
            prog_fecha = st.date_input("Fecha de Registro / Culminación", value=datetime.date.today(), format="DD/MM/YYYY")
            sincronizar_alu_hist = st.checkbox(
                "Actualizar también el estado en ALUMNOS si coincide con este programa",
                value=True,
            )

            if st.form_submit_button("Guardar en Historial Educativo", type="primary", use_container_width=True):
                nombre_final_prog = prog_otro if prog_otro else prog_elegido
                ya_existe = False
                if not df_historial.empty:
                    ya_existe = (
                        (df_historial["DNI"] == row_alu_hist["DNI_MENOR"])
                        & (df_historial["PROGRAMA"] == nombre_final_prog)
                        & (df_historial["ESTADO DEL PROGRAMA"] == prog_estado)
                    ).any()

                if ya_existe:
                    st.warning(f"El programa {nombre_final_prog} ({prog_estado}) ya está registrado para este menor.")
                else:
                    with st.spinner("Guardando en historial educativo..."):
                        nueva_fila_hist = pd.DataFrame([{
                            "DNI": row_alu_hist["DNI_MENOR"],
                            "APELLIDOS": row_alu_hist["APELLIDOS_MENOR"],
                            "NOMBRES": row_alu_hist["NOMBRES_MENOR"],
                            "PROGRAMA": nombre_final_prog,
                            "ESTADO DEL PROGRAMA": prog_estado,
                            "FECHA REGISTRO": prog_fecha.strftime("%Y-%m-%d"),
                        }])
                        base_hist = df_historial[HISTORIAL_COLS_SHEET] if not df_historial.empty else pd.DataFrame(columns=HISTORIAL_COLS_SHEET)
                        df_hist_upd = pd.concat([base_hist, nueva_fila_hist], ignore_index=True)
                        guardar_hoja_estandar_gsheets("HISTORIAL EDUCATIVO", df_hist_upd, HISTORIAL_COLS_SHEET)

                        if sincronizar_alu_hist and not df_alumnos.empty:
                            mask_alu_prog = (
                                (df_alumnos["DNI_MENOR"] == row_alu_hist["DNI_MENOR"])
                                & (df_alumnos["PROGRAMA"].map(normalizar_texto) == normalizar_texto(nombre_final_prog))
                            )
                            if mask_alu_prog.any():
                                df_alu_sync = df_alumnos.copy()
                                df_alu_sync.loc[mask_alu_prog, "ESTADO_ACADEMICO"] = prog_estado
                                guardar_alumnos_gsheets(df_alu_sync)

                        recargar_app(
                            f"Programa {nombre_final_prog} ({prog_estado}) agregado al historial de "
                            f"{row_alu_hist['APELLIDOS_MENOR']}, {row_alu_hist['NOMBRES_MENOR']}."
                        )


# ==============================================================================
# PESTAÑA 5: PROGRAMAS DISPONIBLES Y SECCIONES (CATÁLOGO EXPLORA)
# ==============================================================================
@_fragment
def render_tab5():
    render_section_header(
        "Oferta de Programas y Secciones Disponibles",
        "Administra horarios, docentes asignados, fechas de inicio/término y vigencia de cada sección",
    )

    if "t5_panel_activo" not in st.session_state:
        st.session_state["t5_panel_activo"] = None

    panel_t5 = st.session_state["t5_panel_activo"]

    c_btn5_1, c_btn5_2, _ = st.columns([1.3, 1.3, 2.4])
    if c_btn5_1.button(
        "+ Crear Nuevo Curso / Sección",
        type="primary" if panel_t5 == "crear" else "secondary",
        use_container_width=True,
        key="btn_t5_open_crear",
    ):
        st.session_state["t5_panel_activo"] = None if panel_t5 == "crear" else "crear"
        st.rerun()

    if c_btn5_2.button(
        "Editar Curso / Sección Existente",
        type="primary" if panel_t5 == "editar" else "secondary",
        use_container_width=True,
        key="btn_t5_open_editar",
    ):
        st.session_state["t5_panel_activo"] = None if panel_t5 == "editar" else "editar"
        st.rerun()

    panel_t5 = st.session_state["t5_panel_activo"]

    if panel_t5 == "crear":
        st.write("")
        hc1, hc2 = st.columns([5, 1])
        with hc1:
            render_action_banner("Crear Nuevo Curso o Sección en Catálogo")
        with hc2:
            if st.button("✕ Cerrar", key="close_t5_crear", use_container_width=True):
                st.session_state["t5_panel_activo"] = None
                st.rerun()

        render_formulario_nueva_seccion(
            df_catalogo,
            df_trabajadores,
            lista_programas_catalogo,
            key_prefix="t5_cat",
        )
        st.divider()

    elif panel_t5 == "editar":
        st.write("")
        he1, he2 = st.columns([5, 1])
        with he1:
            render_action_banner("Editar Curso / Sección Existente")
        with he2:
            if st.button("✕ Cerrar", key="close_t5_editar", use_container_width=True):
                st.session_state["t5_panel_activo"] = None
                st.rerun()

        if df_catalogo.empty:
            st.info("No hay secciones registradas en CATALOGO todavía.")
        else:
            opciones_cat_edit = {
                f"{r['PROGRAMA']} — Sección {r['SECCION']} [{r['ESTADO']}] ({r['TURNO']} | {r['DIAS']} | {r['HORARIO']})": idx
                for idx, r in df_catalogo.iterrows()
            }
            sel_cat_edit_lbl = st.selectbox(
                "Selecciona el Programa y Sección a modificar",
                list(opciones_cat_edit.keys()),
                key="cat_edit_sel_row",
            )
            idx_cat_ed = opciones_cat_edit[sel_cat_edit_lbl]
            row_cat_ed = df_catalogo.loc[idx_cat_ed]

            lista_personal_base = ["SIN ASIGNAR"]
            if not df_trabajadores.empty:
                lista_personal_base += sorted(
                    (df_trabajadores["NOMBRES"] + " " + df_trabajadores["APELLIDOS"]).str.strip().unique().tolist()
                )

            doc_actual = str(row_cat_ed.get("DOCENTE", "")).strip().upper()
            aux_actual = str(row_cat_ed.get("AUXILIAR", "")).strip().upper()

            opciones_doc_ed = list(dict.fromkeys(
                lista_personal_base + ([doc_actual] if doc_actual else [])
            ))
            opciones_aux_ed = list(dict.fromkeys(
                lista_personal_base + ([aux_actual] if aux_actual else [])
            ))

            idx_doc_def = opciones_doc_ed.index(doc_actual) if doc_actual in opciones_doc_ed else 0
            idx_aux_def = opciones_aux_ed.index(aux_actual) if aux_actual in opciones_aux_ed else 0

            turnos_lista = ["MAÑANA", "TARDE", "NOCHE"]
            turno_act = str(row_cat_ed.get("TURNO", "MAÑANA")).strip().upper()
            idx_turno_ed = turnos_lista.index(turno_act) if turno_act in turnos_lista else 0

            mods_lista = list(MODALIDADES_PROGRAMA_OPCIONES)
            mod_act = str(row_cat_ed.get("MODALIDAD", "CON ACOMPAÑAMIENTO")).strip().upper()
            if mod_act and mod_act not in mods_lista:
                mods_lista = [mod_act] + mods_lista
            idx_mod_ed = mods_lista.index(mod_act) if mod_act in mods_lista else 0

            estados_cat_lista = ["ACTIVO", "PROGRAMADO", "TERMINADO"]
            est_cat_act = str(row_cat_ed.get("ESTADO", "ACTIVO")).strip().upper()
            idx_est_cat_ed = estados_cat_lista.index(est_cat_act) if est_cat_act in estados_cat_lista else 0

            dias_ed_default = parsear_dias_guardados(row_cat_ed.get("DIAS", ""))
            h_ini_ed_def, h_fin_ed_def = parsear_rango_horario(row_cat_ed.get("HORARIO", ""))

            f_ini_ed_def = parsear_fecha_segura(row_cat_ed.get("FECHA INICIO")) or datetime.date.today()
            f_fin_ed_def = parsear_fecha_segura(row_cat_ed.get("FECHA TERMINO"))

            with st.form(f"form_editar_catalogo_{idx_cat_ed}", clear_on_submit=False):
                ec1, ec2, ec3 = st.columns([1.4, 0.8, 1])
                ed_programa = ec1.text_input("Programa / Curso", value=str(row_cat_ed["PROGRAMA"])).strip().upper()
                ed_seccion = ec2.text_input("Sección", value=str(row_cat_ed["SECCION"])).strip().upper()
                ed_rango_edad = ec3.text_input("Rango de Edad", value=str(row_cat_ed.get("RANGO DE EDAD", ""))).strip().upper()

                ec4, ec5, ec6 = st.columns(3)
                ed_modalidad = ec4.selectbox("Modalidad", mods_lista, index=idx_mod_ed)
                ed_turno = ec5.selectbox("Turno", turnos_lista, index=idx_turno_ed)
                ed_estado = ec6.selectbox("Estado", estados_cat_lista, index=idx_est_cat_ed)

                ed_dias_sel = st.multiselect(
                    "Días de Clase",
                    DIAS_SEMANA_OPCIONES,
                    default=dias_ed_default,
                )
                eh1, eh2 = st.columns(2)
                ed_hora_ini = eh1.time_input("Hora de Inicio", value=h_ini_ed_def, step=900)
                ed_hora_fin = eh2.time_input("Hora de Término", value=h_fin_ed_def, step=900)

                ed_p1, ed_p2 = st.columns(2)
                ed_docente_sel = ed_p1.selectbox("Docente Responsable", opciones_doc_ed, index=idx_doc_def)
                ed_docente_otro = ed_p1.text_input(
                    "O escribir otro Docente (opcional)",
                    value="",
                    placeholder="Dejar vacío para usar el seleccionado arriba",
                ).strip().upper()

                ed_auxiliar_sel = ed_p2.selectbox("Auxiliar Asignada", opciones_aux_ed, index=idx_aux_def)
                ed_auxiliar_otro = ed_p2.text_input(
                    "O escribir otra Auxiliar (opcional)",
                    value="",
                    placeholder="Dejar vacío para usar la seleccionada arriba",
                ).strip().upper()

                ed_f1, ed_f2, ed_f3 = st.columns(3)
                ed_ambiente = ed_f1.text_input("Ambiente / Sala", value=str(row_cat_ed.get("AMBIENTE", ""))).strip().upper()
                ed_fecha_ini = ed_f2.date_input("Fecha de Inicio", value=f_ini_ed_def, format="DD/MM/YYYY")
                ed_fecha_fin = ed_f3.date_input("Fecha de Término (opcional)", value=f_fin_ed_def, format="DD/MM/YYYY")

                if st.form_submit_button("Guardar Cambios del Programa / Sección", type="primary", use_container_width=True):
                    f_ini_p = parsear_fecha_segura(ed_fecha_ini)
                    f_fin_p = parsear_fecha_segura(ed_fecha_fin)

                    if not ed_programa or not ed_seccion:
                        st.error("El nombre del Programa y la Sección son obligatorios.")
                    elif not ed_dias_sel:
                        st.error("Selecciona al menos un día de clase.")
                    elif ed_hora_fin <= ed_hora_ini:
                        st.error("La hora de término debe ser posterior a la hora de inicio.")
                    elif f_fin_p is not None and f_ini_p is not None and f_fin_p < f_ini_p:
                        st.error("La Fecha de Término no puede ser anterior a la Fecha de Inicio.")
                    else:
                        with st.spinner("Guardando cambios en Google Sheets..."):
                            prog_prev_cat = str(row_cat_ed["PROGRAMA"]).strip().upper()
                            sec_prev_cat = str(row_cat_ed["SECCION"]).strip().upper()
                            mod_prev_cat = str(row_cat_ed.get("MODALIDAD", "")).strip().upper()

                            doc_final = ed_docente_otro if ed_docente_otro else (
                                "" if ed_docente_sel == "SIN ASIGNAR" else ed_docente_sel
                            )
                            aux_final = ed_auxiliar_otro if ed_auxiliar_otro else (
                                "" if ed_auxiliar_sel == "SIN ASIGNAR" else ed_auxiliar_sel
                            )
                            f_ini_str = f_ini_p.strftime("%Y-%m-%d") if f_ini_p else ""
                            f_fin_str = f_fin_p.strftime("%Y-%m-%d") if f_fin_p else ""

                            df_cat_upd = df_catalogo[CATALOGO_COLS_SHEET].copy()
                            df_cat_upd.at[idx_cat_ed, "PROGRAMA"] = ed_programa
                            df_cat_upd.at[idx_cat_ed, "RANGO DE EDAD"] = ed_rango_edad
                            df_cat_upd.at[idx_cat_ed, "MODALIDAD"] = ed_modalidad
                            df_cat_upd.at[idx_cat_ed, "TURNO"] = ed_turno
                            df_cat_upd.at[idx_cat_ed, "DIAS"] = formatear_dias_seleccionados(ed_dias_sel)
                            df_cat_upd.at[idx_cat_ed, "HORARIO"] = formatear_rango_horario(ed_hora_ini, ed_hora_fin)
                            df_cat_upd.at[idx_cat_ed, "SECCION"] = ed_seccion
                            df_cat_upd.at[idx_cat_ed, "DOCENTE"] = doc_final
                            df_cat_upd.at[idx_cat_ed, "AUXILIAR"] = aux_final
                            df_cat_upd.at[idx_cat_ed, "AMBIENTE"] = ed_ambiente
                            df_cat_upd.at[idx_cat_ed, "FECHA INICIO"] = f_ini_str
                            df_cat_upd.at[idx_cat_ed, "FECHA TERMINO"] = f_fin_str
                            df_cat_upd.at[idx_cat_ed, "ESTADO"] = ed_estado

                            guardar_hoja_estandar_gsheets("CATALOGO", df_cat_upd, CATALOGO_COLS_SHEET)

                            if (
                                not df_alumnos.empty
                                and (prog_prev_cat != ed_programa or sec_prev_cat != ed_seccion or mod_prev_cat != ed_modalidad)
                            ):
                                mask_alu_sec = (
                                    (df_alumnos["PROGRAMA"] == prog_prev_cat)
                                    & (df_alumnos["SECCION"] == sec_prev_cat)
                                )
                                if mask_alu_sec.any():
                                    df_alu_sec_sync = df_alumnos.copy()
                                    df_alu_sec_sync.loc[mask_alu_sec, "PROGRAMA"] = ed_programa
                                    df_alu_sec_sync.loc[mask_alu_sec, "SECCION"] = ed_seccion
                                    if mod_prev_cat != ed_modalidad:
                                        mod_actual_alu = df_alu_sec_sync.loc[mask_alu_sec, "MODALIDAD"].fillna("").astype(str).str.strip().str.upper()
                                        mask_mod_heredada = mod_actual_alu.isin(["", mod_prev_cat])
                                        idx_mod_sync = df_alu_sec_sync.loc[mask_alu_sec].index[mask_mod_heredada]
                                        if len(idx_mod_sync) > 0:
                                            df_alu_sec_sync.loc[idx_mod_sync, "MODALIDAD"] = ed_modalidad
                                    guardar_alumnos_gsheets(df_alu_sec_sync)

                            st.session_state["t5_panel_activo"] = None
                            recargar_app(
                                f"Sección actualizada: {ed_programa} — {ed_seccion} "
                                f"(Inicio: {f_ini_str or 'Sin fecha'} · Término: {f_fin_str or 'Abierto'})."
                            )
        st.divider()

    if not df_catalogo.empty:
        if not df_maestro.empty:
            alu_vigentes = df_maestro[df_maestro["ESTADO_ACADEMICO"].isin(["EN CURSO", "POR INICIAR"])]
            conteo_sec = (
                alu_vigentes.groupby(["PROGRAMA", "SECCION"], as_index=False)
                .agg(NIÑOS_INSCRITOS=("DNI_MENOR", "count"))
            )
            df_cat_view = df_catalogo.merge(conteo_sec, on=["PROGRAMA", "SECCION"], how="left")
            df_cat_view["NIÑOS_INSCRITOS"] = df_cat_view["NIÑOS_INSCRITOS"].fillna(0).astype(int)
        else:
            df_cat_view = df_catalogo.copy()
            df_cat_view["NIÑOS_INSCRITOS"] = 0

        orden_est_cat = {"ACTIVO": 0, "PROGRAMADO": 1, "TERMINADO": 2}
        df_cat_view["_ORD_EST"] = df_cat_view["ESTADO"].map(orden_est_cat).fillna(3)
        df_cat_view = df_cat_view.sort_values(["_ORD_EST", "PROGRAMA", "SECCION"]).drop(columns=["_ORD_EST"])

        cols_cat_tabla = [
            "PROGRAMA", "SECCION", "RANGO DE EDAD", "MODALIDAD", "TURNO", "DIAS",
            "HORARIO", "DOCENTE", "AUXILIAR", "AMBIENTE", "FECHA INICIO",
            "FECHA TERMINO", "NIÑOS_INSCRITOS", "ESTADO",
        ]
        st.dataframe(
            aplicar_estilo_estados(df_cat_view[cols_cat_tabla]),
            column_config={
                "PROGRAMA": st.column_config.TextColumn("Programa / Curso", pinned=True),
                "SECCION": st.column_config.TextColumn("Sección", pinned=True),
                "RANGO DE EDAD": st.column_config.TextColumn("Rango de Edad"),
                "MODALIDAD": st.column_config.TextColumn("Modalidad"),
                "TURNO": st.column_config.TextColumn("Turno"),
                "DIAS": st.column_config.TextColumn("Días"),
                "HORARIO": st.column_config.TextColumn("Horario"),
                "DOCENTE": st.column_config.TextColumn("Docente"),
                "AUXILIAR": st.column_config.TextColumn("Auxiliar"),
                "AMBIENTE": st.column_config.TextColumn("Ambiente"),
                "FECHA INICIO": st.column_config.TextColumn("Inicio"),
                "FECHA TERMINO": st.column_config.TextColumn("Término"),
                "NIÑOS_INSCRITOS": st.column_config.NumberColumn("Niños Inscritos", format="%d"),
                "ESTADO": st.column_config.TextColumn("Estado"),
            },
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No hay secciones registradas en la hoja CATALOGO.")

    st.divider()
    render_section_header(
        "Malla Curricular y Programas Consolidados — Explora",
        "Estructura pedagógica del centro y oferta adicional registrada",
    )

    df_malla_cons = construir_malla_y_programas_consolidados(df_catalogo)
    colores_malla = ["#1E4D5C", "#2E6F56", "#C86D44", "#2B5B84", "#6B5B95", "#0E7490"]

    for start_idx in range(0, len(df_malla_cons), 3):
        chunk = df_malla_cons.iloc[start_idx : start_idx + 3]
        cols_cards = st.columns(3)
        for col_c, (_, m_row) in zip(cols_cards, chunk.iterrows()):
            color_card = colores_malla[(start_idx + list(chunk.index).index(_)) % len(colores_malla)]
            with col_c:
                st.markdown(
                    f'<div class="stage-card" style="--stage-color: {color_card};">'
                    f'<span class="stage-badge">{m_row["TIPO_ETAPA"]} · {m_row["RANGO_EDAD"]}</span>'
                    f'<div class="stage-title">{m_row["PROGRAMA"]}</div>'
                    f'<div class="stage-meta">'
                    f'<strong>Modalidad:</strong> {m_row["MODALIDAD"]}<br>'
                    f'<strong>Secciones:</strong> {m_row["SECCIONES_ABIERTAS"]}<br>'
                    f'<strong>Docente(s):</strong> {m_row["DOCENTES_ASIGNADOS"]}'
                    f'</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )


# ==============================================================================
# PESTAÑA 6: PERSONAL DOCENTE, AUXILIAR Y PLANILLA
# ==============================================================================
@_fragment
def render_tab6():
    contratos_vigentes = (
        df_laboral[df_laboral["ESTADO_CONTRATO"] == "VIGENTE"]
        if not df_laboral.empty
        else pd.DataFrame()
    )
    total_trab = len(df_trabajadores) if not df_trabajadores.empty else 0
    total_planilla = contratos_vigentes["REMUNERACIÓN PERCIBIDA"].sum() if not contratos_vigentes.empty else 0.0
    docentes_cnt = (
        len(contratos_vigentes[contratos_vigentes["CARGO"].str.contains("DOCENTE|ESTIMULADORA|PSICOLOGA", na=False)])
        if not contratos_vigentes.empty
        else 0
    )
    auxiliares_cnt = (
        len(contratos_vigentes[contratos_vigentes["CARGO"].str.contains("AUXILIAR", na=False)])
        if not contratos_vigentes.empty
        else 0
    )

    p1, p2, p3, p4 = st.columns(4)
    with p1:
        render_kpi_card("Personal Registrado", f"{total_trab}", "Ficha institucional", "#1E4D5C")
    with p2:
        render_kpi_card("Contratos Vigentes", f"{len(contratos_vigentes)}", "Activos en planilla", "#2E6F56")
    with p3:
        render_kpi_card("Docentes / Auxiliares", f"{docentes_cnt} / {auxiliares_cnt}", "Equipo pedagógico", "#2B5B84")
    with p4:
        render_kpi_card("Planilla Mensual", f"S/ {total_planilla:,.2f}", "Remuneración total", "#C86D44")

    st.divider()

    render_section_header(
        "Acciones de Personal y Contratos",
        "Haz clic en el botón de la operación que deseas realizar",
    )

    if "t6_panel_activo" not in st.session_state:
        st.session_state["t6_panel_activo"] = None

    panel_t6 = st.session_state["t6_panel_activo"]

    b6_1, b6_2, b6_3 = st.columns(3)
    if b6_1.button(
        "+ Registrar Nuevo Trabajador",
        type="primary" if panel_t6 == "nuevo" else "secondary",
        use_container_width=True,
        key="btn_t6_open_nuevo",
    ):
        st.session_state["t6_panel_activo"] = None if panel_t6 == "nuevo" else "nuevo"
        st.rerun()

    if b6_2.button(
        "Editar Ficha / Contrato",
        type="primary" if panel_t6 == "editar" else "secondary",
        use_container_width=True,
        key="btn_t6_open_editar",
    ):
        st.session_state["t6_panel_activo"] = None if panel_t6 == "editar" else "editar"
        st.rerun()

    if b6_3.button(
        "Renovar Contrato / Cese",
        type="primary" if panel_t6 == "renovar" else "secondary",
        use_container_width=True,
        key="btn_t6_open_renovar",
    ):
        st.session_state["t6_panel_activo"] = None if panel_t6 == "renovar" else "renovar"
        st.rerun()

    panel_t6 = st.session_state["t6_panel_activo"]

    if panel_t6 == "nuevo":
        st.write("")
        hn1, hn2 = st.columns([5, 1])
        with hn1:
            render_action_banner("Registro Integral de Trabajador y Contrato")
        with hn2:
            if st.button("✕ Cerrar", key="close_t6_nuevo", use_container_width=True):
                st.session_state["t6_panel_activo"] = None
                st.rerun()

        with st.form("form_nuevo_trabajador", clear_on_submit=True):
            st.markdown("**1. Datos Personales y Formación Académica**")
            t1, t2, t3, t4 = st.columns([0.85, 1.15, 1.15, 0.85])
            t_dni = t1.text_input("DNI (8 dígitos)").strip()
            t_ape = t2.text_input("Apellidos").strip().upper()
            t_nom = t3.text_input("Nombres").strip().upper()
            t_cel = t4.text_input("Celular").strip()

            t5, t6 = st.columns([1.6, 1])
            t_formacion = t5.text_input(
                "Formación Académica (ej. LIC. EDUCACIÓN INICIAL, ESTUDIANTE PSICOLOGÍA)"
            ).strip().upper()
            t_fnac = t6.date_input(
                "Fecha de Nacimiento",
                value=datetime.date(1998, 1, 1),
                min_value=datetime.date(1955, 1, 1),
                max_value=datetime.date.today() - datetime.timedelta(days=6200),
                format="DD/MM/YYYY",
            )

            st.markdown("**2. Condiciones Contractuales y Horario Laboral**")
            l1, l2, l3 = st.columns(3)
            t_mod_cont = l1.selectbox(
                "Modalidad Contractual",
                ["LOCACIÓN DE SERVICIOS", "PLANILLA / MYPE", "PRÁCTICAS PREPROFESIONALES", "PRÁCTICAS PROFESIONALES", "TIEMPO PARCIAL"],
            )
            t_cargo = l2.selectbox(
                "Cargo",
                ["DOCENTE", "AUXILIAR", "ESTIMULADORA", "COORDINADORA ACADÉMICA", "ADMINISTRACIÓN", "PSICÓLOGA", "OTRO"],
            )
            t_cargo_otro = l2.text_input("Especificar cargo (si eligió OTRO)").strip().upper()
            t_remun = l3.number_input("Remuneración Mensual (S/)", min_value=0.0, value=1200.0, step=50.0)

            l4, l5, l6, l7 = st.columns([0.9, 1.3, 0.9, 0.9])
            t_fing = l4.date_input("Fecha Ingreso", value=datetime.date.today(), format="DD/MM/YYYY")
            t_dias_sel = l5.multiselect(
                "Días Laborales",
                DIAS_SEMANA_OPCIONES,
                default=["LU", "MA", "MI", "JU", "VI"],
            )
            t_h_ini = l6.time_input("Hora Entrada", value=datetime.time(8, 30), step=900)
            t_h_fin = l7.time_input("Hora Salida", value=datetime.time(13, 30), step=900)

            t_tiene_fin = st.checkbox("El contrato tiene fecha de término definida", value=True)
            t_fsal = st.date_input(
                "Fecha de Salida / Término de Contrato",
                value=datetime.date.today() + datetime.timedelta(days=180),
                format="DD/MM/YYYY",
                disabled=not t_tiene_fin,
            )

            if st.form_submit_button("Guardar Trabajador y Contrato", type="primary", use_container_width=True):
                dni_t_fmt = limpiar_dni(t_dni)
                cargo_final = t_cargo_otro if (t_cargo == "OTRO" and t_cargo_otro) else t_cargo
                if not dni_t_fmt or not t_ape or not t_nom:
                    st.error("DNI, Apellidos y Nombres son obligatorios.")
                elif not t_dias_sel:
                    st.error("Selecciona al menos un día laboral.")
                elif t_h_fin <= t_h_ini:
                    st.error("La hora de salida laboral debe ser posterior a la hora de entrada.")
                elif not df_trabajadores.empty and dni_t_fmt in df_trabajadores["DNI"].values:
                    st.warning("Este DNI ya existe en TRABAJADORES. Usa 'Editar Ficha / Contrato' o 'Renovar Contrato / Cese'.")
                else:
                    with st.spinner("Registrando personal en Google Sheets..."):
                        edad_t = calcular_edad_adulto(t_fnac)
                        fsal_str = t_fsal.strftime("%Y-%m-%d") if t_tiene_fin else ""
                        dur_str = calcular_duracion_contrato(t_fing, fsal_str)
                        t_dias_fmt = formatear_dias_seleccionados(t_dias_sel)
                        t_hor_fmt = formatear_rango_horario(t_h_ini, t_h_fin)

                        nuevo_trab = pd.DataFrame([{
                            "DNI": dni_t_fmt,
                            "APELLIDOS": t_ape,
                            "NOMBRES": t_nom,
                            "CELULAR": t_cel,
                            "FORMACIÓN ACADÉMICA": t_formacion,
                            "FECHA DE NACIMIENTO": t_fnac.strftime("%Y-%m-%d"),
                            "EDAD": int(edad_t),
                        }])
                        base_trab = df_trabajadores[TRABAJADORES_COLS_SHEET] if not df_trabajadores.empty else pd.DataFrame(columns=TRABAJADORES_COLS_SHEET)
                        guardar_hoja_estandar_gsheets(
                            "TRABAJADORES",
                            pd.concat([base_trab, nuevo_trab], ignore_index=True),
                            TRABAJADORES_COLS_SHEET,
                        )

                        nuevo_lab = pd.DataFrame([{
                            "DNI": dni_t_fmt,
                            "APELLIDOS": t_ape,
                            "NOMBRES": t_nom,
                            "MODALIDAD CONTRACTUAL": t_mod_cont,
                            "CARGO": cargo_final,
                            "REMUNERACIÓN PERCIBIDA": float(t_remun),
                            "FECHA INGRESO": t_fing.strftime("%Y-%m-%d"),
                            "DIAS LABORALES": t_dias_fmt,
                            "HORARIO": t_hor_fmt,
                            "FECHA DE SALIDA": fsal_str,
                            "DURACIÓN DEL CONTRATO ": dur_str,
                        }])
                        base_lab = df_laboral[LABORAL_COLS_SHEET] if not df_laboral.empty else pd.DataFrame(columns=LABORAL_COLS_SHEET)
                        guardar_hoja_estandar_gsheets(
                            "INFORMACIÓN LABORAL",
                            pd.concat([base_lab, nuevo_lab], ignore_index=True),
                            LABORAL_COLS_SHEET,
                        )
                        st.session_state["t6_panel_activo"] = None
                        recargar_app(f"Trabajador registrado: {t_ape}, {t_nom} ({cargo_final}).")

    elif panel_t6 == "editar":
        st.write("")
        hed_t1, hed_t2 = st.columns([5, 1])
        with hed_t1:
            render_action_banner("Editar Ficha Personal y Contrato del Colaborador")
        with hed_t2:
            if st.button("✕ Cerrar", key="close_t6_editar", use_container_width=True):
                st.session_state["t6_panel_activo"] = None
                st.rerun()

        if df_trabajadores.empty and df_laboral.empty:
            st.info("No hay personal registrado todavía.")
        else:
            dnis_unicos_edit = []
            nombres_map_edit = {}
            if not df_trabajadores.empty:
                for _, r in df_trabajadores.iterrows():
                    d = r["DNI"]
                    if d and d not in nombres_map_edit:
                        dnis_unicos_edit.append(d)
                        nombres_map_edit[d] = f"{d} - {r['APELLIDOS']}, {r['NOMBRES']}"
            if not df_laboral.empty:
                for _, r in df_laboral.iterrows():
                    d = r["DNI"]
                    if d and d not in nombres_map_edit:
                        dnis_unicos_edit.append(d)
                        nombres_map_edit[d] = f"{d} - {r['APELLIDOS']}, {r['NOMBRES']}"

            opciones_edit_t = {nombres_map_edit[d]: d for d in dnis_unicos_edit}
            sel_edit_t_lbl = st.selectbox(
                "Selecciona el Colaborador a editar",
                list(opciones_edit_t.keys()),
                key="t6_edit_sel_trab",
            )
            dni_ed = opciones_edit_t[sel_edit_t_lbl]

            sub_trab_ed = df_trabajadores[df_trabajadores["DNI"] == dni_ed] if not df_trabajadores.empty else pd.DataFrame()
            sub_lab_ed = df_laboral[df_laboral["DNI"] == dni_ed] if not df_laboral.empty else pd.DataFrame()

            idx_trab_ed = sub_trab_ed.index[-1] if not sub_trab_ed.empty else None
            idx_lab_ed = sub_lab_ed.index[-1] if not sub_lab_ed.empty else None

            row_t = sub_trab_ed.iloc[-1] if not sub_trab_ed.empty else pd.Series(dtype=object)
            row_l = sub_lab_ed.iloc[-1] if not sub_lab_ed.empty else pd.Series(dtype=object)

            ape_def = str(row_t.get("APELLIDOS") or row_l.get("APELLIDOS") or "").strip().upper()
            nom_def = str(row_t.get("NOMBRES") or row_l.get("NOMBRES") or "").strip().upper()
            cel_def = str(row_t.get("CELULAR") or "").strip()
            form_def = str(row_t.get("FORMACIÓN ACADÉMICA") or "").strip().upper()
            fnac_def = parsear_fecha_segura(row_t.get("FECHA DE NACIMIENTO")) or datetime.date(1998, 1, 1)

            mods_cont_lista = [
                "LOCACIÓN DE SERVICIOS", "PLANILLA / MYPE", "PRÁCTICAS PREPROFESIONALES",
                "PRÁCTICAS PROFESIONALES", "TIEMPO PARCIAL",
            ]
            mod_c_act = str(row_l.get("MODALIDAD CONTRACTUAL") or "LOCACIÓN DE SERVICIOS").strip().upper()
            if mod_c_act and mod_c_act not in mods_cont_lista:
                mods_cont_lista = [mod_c_act] + mods_cont_lista
            idx_mod_c = mods_cont_lista.index(mod_c_act) if mod_c_act in mods_cont_lista else 0

            cargo_def = str(row_l.get("CARGO") or "DOCENTE").strip().upper()
            remun_def = float(row_l.get("REMUNERACIÓN PERCIBIDA") or 0.0)
            fing_def = parsear_fecha_segura(row_l.get("FECHA INGRESO")) or datetime.date.today()
            fsal_def = parsear_fecha_segura(row_l.get("FECHA DE SALIDA"))
            dias_lab_def = parsear_dias_guardados(row_l.get("DIAS LABORALES", "")) or ["LU", "MA", "MI", "JU", "VI"]
            h_ini_lab_def, h_fin_lab_def = parsear_rango_horario(
                row_l.get("HORARIO", ""),
                default_ini=datetime.time(8, 30),
                default_fin=datetime.time(13, 30),
            )

            with st.form(f"form_editar_trabajador_{dni_ed}", clear_on_submit=False):
                st.markdown("**1. Datos Personales (Hoja TRABAJADORES)**")
                et1, et2, et3, et4 = st.columns([0.85, 1.15, 1.15, 0.85])
                ed_dni_t = et1.text_input("DNI", value=dni_ed).strip()
                ed_ape_t = et2.text_input("Apellidos", value=ape_def).strip().upper()
                ed_nom_t = et3.text_input("Nombres", value=nom_def).strip().upper()
                ed_cel_t = et4.text_input("Celular", value=cel_def).strip()

                et5, et6 = st.columns([1.6, 1])
                ed_form_t = et5.text_input("Formación Académica", value=form_def).strip().upper()
                ed_fnac_t = et6.date_input(
                    "Fecha de Nacimiento",
                    value=fnac_def,
                    min_value=datetime.date(1955, 1, 1),
                    max_value=datetime.date.today() - datetime.timedelta(days=6200),
                    format="DD/MM/YYYY",
                )
                et6.caption(f"Edad calculada automáticamente: **{calcular_edad_adulto(ed_fnac_t)} años**")

                st.markdown("**2. Información Laboral (Hoja INFORMACIÓN LABORAL)**")
                el1, el2, el3 = st.columns(3)
                ed_mod_c = el1.selectbox("Modalidad Contractual", mods_cont_lista, index=idx_mod_c)
                ed_cargo_t = el2.text_input("Cargo", value=cargo_def).strip().upper()
                ed_remun_t = el3.number_input("Remuneración Mensual (S/)", min_value=0.0, value=remun_def, step=50.0)

                el4, el5, el6, el7 = st.columns([0.9, 1.3, 0.9, 0.9])
                ed_fing_t = el4.date_input("Fecha Ingreso", value=fing_def, format="DD/MM/YYYY")
                ed_dias_t = el5.multiselect("Días Laborales", DIAS_SEMANA_OPCIONES, default=dias_lab_def)
                ed_h_ini_t = el6.time_input("Hora Entrada", value=h_ini_lab_def, step=900)
                ed_h_fin_t = el7.time_input("Hora Salida", value=h_fin_lab_def, step=900)

                ed_tiene_fin = st.checkbox(
                    "Contrato con fecha de salida / término definida",
                    value=(fsal_def is not None),
                )
                ed_fsal_t = st.date_input(
                    "Fecha de Salida / Término (dejar desmarcado arriba si es indeterminado)",
                    value=fsal_def or (datetime.date.today() + datetime.timedelta(days=180)),
                    format="DD/MM/YYYY",
                    disabled=not ed_tiene_fin,
                )

                if st.form_submit_button("Guardar Cambios del Colaborador", type="primary", use_container_width=True):
                    dni_nuevo_clean = limpiar_dni(ed_dni_t)
                    if not dni_nuevo_clean or not ed_ape_t or not ed_nom_t:
                        st.error("DNI, Apellidos y Nombres son obligatorios.")
                    elif not ed_dias_t:
                        st.error("Selecciona al menos un día laboral.")
                    elif ed_h_fin_t <= ed_h_ini_t:
                        st.error("La hora de salida laboral debe ser posterior a la hora de entrada.")
                    else:
                        with st.spinner("Actualizando ficha personal y laboral en Google Sheets..."):
                            edad_recalc = int(calcular_edad_adulto(ed_fnac_t))
                            fsal_final_str = ed_fsal_t.strftime("%Y-%m-%d") if ed_tiene_fin else ""
                            dur_final_str = calcular_duracion_contrato(ed_fing_t, fsal_final_str)

                            df_trab_upd = df_trabajadores[TRABAJADORES_COLS_SHEET].copy() if not df_trabajadores.empty else pd.DataFrame(columns=TRABAJADORES_COLS_SHEET)
                            fila_trab_dict = {
                                "DNI": dni_nuevo_clean,
                                "APELLIDOS": ed_ape_t,
                                "NOMBRES": ed_nom_t,
                                "CELULAR": ed_cel_t,
                                "FORMACIÓN ACADÉMICA": ed_form_t,
                                "FECHA DE NACIMIENTO": ed_fnac_t.strftime("%Y-%m-%d"),
                                "EDAD": edad_recalc,
                            }
                            if idx_trab_ed is not None:
                                for k_col, v_col in fila_trab_dict.items():
                                    df_trab_upd.at[idx_trab_ed, k_col] = v_col
                            else:
                                df_trab_upd = pd.concat([df_trab_upd, pd.DataFrame([fila_trab_dict])], ignore_index=True)
                            guardar_hoja_estandar_gsheets("TRABAJADORES", df_trab_upd, TRABAJADORES_COLS_SHEET)

                            df_lab_upd = df_laboral[LABORAL_COLS_SHEET].copy() if not df_laboral.empty else pd.DataFrame(columns=LABORAL_COLS_SHEET)
                            fila_lab_dict = {
                                "DNI": dni_nuevo_clean,
                                "APELLIDOS": ed_ape_t,
                                "NOMBRES": ed_nom_t,
                                "MODALIDAD CONTRACTUAL": ed_mod_c,
                                "CARGO": ed_cargo_t,
                                "REMUNERACIÓN PERCIBIDA": float(ed_remun_t),
                                "FECHA INGRESO": ed_fing_t.strftime("%Y-%m-%d"),
                                "DIAS LABORALES": formatear_dias_seleccionados(ed_dias_t),
                                "HORARIO": formatear_rango_horario(ed_h_ini_t, ed_h_fin_t),
                                "FECHA DE SALIDA": fsal_final_str,
                                "DURACIÓN DEL CONTRATO ": dur_final_str,
                            }
                            if idx_lab_ed is not None:
                                for k_col, v_col in fila_lab_dict.items():
                                    df_lab_upd.at[idx_lab_ed, k_col] = v_col
                            else:
                                df_lab_upd = pd.concat([df_lab_upd, pd.DataFrame([fila_lab_dict])], ignore_index=True)
                            guardar_hoja_estandar_gsheets("INFORMACIÓN LABORAL", df_lab_upd, LABORAL_COLS_SHEET)

                            st.session_state["t6_panel_activo"] = None
                            recargar_app(f"Ficha actualizada: {ed_ape_t}, {ed_nom_t} (Edad: {edad_recalc} años).")

    elif panel_t6 == "renovar":
        st.write("")
        hr1, hr2 = st.columns([5, 1])
        with hr1:
            render_action_banner("Renovación de Contrato / Registro de Fecha de Cese")
        with hr2:
            if st.button("✕ Cerrar", key="close_t6_renovar", use_container_width=True):
                st.session_state["t6_panel_activo"] = None
                st.rerun()

        if df_laboral.empty:
            st.info("No hay contratos laborales registrados todavía.")
        else:
            st.markdown('<div class="surface-panel">', unsafe_allow_html=True)
            opciones_cont = {
                f"{r['DNI']} - {r['APELLIDOS']}, {r['NOMBRES']} ({r['CARGO']} | S/ {float(r['REMUNERACIÓN PERCIBIDA']):.2f})": idx
                for idx, r in df_laboral.iterrows()
            }
            rc1, rc2, rc3 = st.columns([1.8, 1, 1])
            sel_cont_lbl = rc1.selectbox("Selecciona Contrato", list(opciones_cont.keys()), key="sel_cont_upd")
            idx_c = opciones_cont[sel_cont_lbl]
            row_c = df_laboral.loc[idx_c]

            nueva_rem = rc2.number_input(
                "Nueva Remuneración (S/)",
                min_value=0.0,
                value=float(row_c["REMUNERACIÓN PERCIBIDA"]),
                step=50.0,
            )
            fecha_sal_actual = parsear_fecha_segura(row_c["FECHA DE SALIDA"])
            nueva_fsal = rc3.date_input(
                "Nueva Fecha Salida / Término",
                value=fecha_sal_actual or datetime.date.today(),
                format="DD/MM/YYYY",
            )
            sin_fecha_salida = st.checkbox(
                "Contrato vigente sin fecha de salida (Indeterminado)",
                value=(fecha_sal_actual is None),
            )
            if st.button("Actualizar Contrato", type="primary", key="btn_upd_contrato"):
                with st.spinner("Actualizando información laboral..."):
                    df_lab_upd = df_laboral[LABORAL_COLS_SHEET].copy()
                    fsal_final = "" if sin_fecha_salida else nueva_fsal.strftime("%Y-%m-%d")
                    df_lab_upd.at[idx_c, "REMUNERACIÓN PERCIBIDA"] = float(nueva_rem)
                    df_lab_upd.at[idx_c, "FECHA DE SALIDA"] = fsal_final
                    df_lab_upd.at[idx_c, "DURACIÓN DEL CONTRATO "] = calcular_duracion_contrato(
                        row_c["FECHA INGRESO"], fsal_final
                    )
                    guardar_hoja_estandar_gsheets("INFORMACIÓN LABORAL", df_lab_upd, LABORAL_COLS_SHEET)
                    st.session_state["t6_panel_activo"] = None
                    recargar_app(f"Contrato actualizado para {row_c['APELLIDOS']}, {row_c['NOMBRES']}.")
            st.markdown("</div>", unsafe_allow_html=True)

    st.divider()

    render_section_header(
        "Fichas del Personal Docente, Auxiliar y Administrativo",
        "Directorio visual de colaboradores con formación académica, carga horaria y condiciones contractuales",
    )

    if not df_trabajadores.empty or not df_laboral.empty:
        dnis_todos = []
        if not df_trabajadores.empty:
            dnis_todos.extend(df_trabajadores["DNI"].tolist())
        if not df_laboral.empty:
            for d in df_laboral["DNI"].tolist():
                if d not in dnis_todos:
                    dnis_todos.append(d)

        fichas_personal = []
        for dni_p in dnis_todos:
            if not dni_p:
                continue
            r_t = df_trabajadores[df_trabajadores["DNI"] == dni_p].iloc[-1] if (not df_trabajadores.empty and (df_trabajadores["DNI"] == dni_p).any()) else pd.Series(dtype=object)
            r_l = df_laboral[df_laboral["DNI"] == dni_p].iloc[-1] if (not df_laboral.empty and (df_laboral["DNI"] == dni_p).any()) else pd.Series(dtype=object)

            ape = str(r_t.get("APELLIDOS") or r_l.get("APELLIDOS") or "").strip()
            nom = str(r_t.get("NOMBRES") or r_l.get("NOMBRES") or "").strip()
            cel = str(r_t.get("CELULAR") or "").strip() or "No registrado"
            formacion = str(r_t.get("FORMACIÓN ACADÉMICA") or "").strip() or "No especificada"
            fnac_p = str(r_t.get("FECHA DE NACIMIENTO") or "").strip()
            edad_p = r_t.get("EDAD")
            edad_txt = f"{int(edad_p)} años" if (str(edad_p).strip().isdigit() and int(edad_p) > 0) else "—"
            fnac_txt = f"{fnac_p} ({edad_txt})" if fnac_p else edad_txt

            cargo = str(r_l.get("CARGO") or "").strip() or "SIN CARGO"
            mod_c = str(r_l.get("MODALIDAD CONTRACTUAL") or "").strip() or "No especificada"
            remun = float(r_l.get("REMUNERACIÓN PERCIBIDA") or 0.0)
            fing_p = str(r_l.get("FECHA INGRESO") or "").strip() or "—"
            fsal_p = str(r_l.get("FECHA DE SALIDA") or "").strip() or "Indeterminado"
            dias_p = str(r_l.get("DIAS LABORALES") or "").strip() or "—"
            hor_p = str(r_l.get("HORARIO") or "").strip() or "—"
            dur_p = str(r_l.get("DURACIÓN DEL CONTRATO ") or "").strip() or "—"
            est_c = str(r_l.get("ESTADO_CONTRATO") or "VIGENTE").strip()

            fichas_personal.append({
                "DNI": dni_p,
                "NOMBRE_COMPLETO": f"{ape}, {nom}".strip(", "),
                "CELULAR": cel,
                "FORMACION": formacion,
                "FNAC_EDAD": fnac_txt,
                "CARGO": cargo,
                "MODALIDAD": mod_c,
                "REMUNERACION": remun,
                "INGRESO": fing_p,
                "SALIDA": fsal_p,
                "DIAS": dias_p,
                "HORARIO": hor_p,
                "DURACION": dur_p,
                "ESTADO": est_c,
            })

        df_fichas = pd.DataFrame(fichas_personal)

        fp1, fp2, fp3 = st.columns([1.4, 1, 1])
        busq_pers = normalizar_texto(
            fp1.text_input(
                "Buscar colaborador por DNI, Nombre, Cargo o Formación",
                placeholder="Ej: Morales, Docente, Psicología...",
                key="pers_busq_card",
            )
        )
        cargos_disp = ["TODOS"] + sorted({c for c in df_fichas["CARGO"].tolist() if c})
        sel_cargo_f = fp2.selectbox("Filtrar por Cargo", cargos_disp, key="pers_filtro_cargo")
        sel_est_f = fp3.selectbox("Estado Contractual", ["TODOS", "VIGENTE", "FINALIZADO"], key="pers_filtro_est")

        df_fichas_vis = df_fichas.copy()
        if busq_pers:
            idx_busq_p = construir_indice_busqueda(
                df_fichas_vis, ["DNI", "NOMBRE_COMPLETO", "CARGO", "FORMACION", "MODALIDAD"]
            )
            df_fichas_vis = df_fichas_vis[idx_busq_p.str.contains(busq_pers, regex=False, na=False)]
        if sel_cargo_f != "TODOS":
            df_fichas_vis = df_fichas_vis[df_fichas_vis["CARGO"] == sel_cargo_f]
        if sel_est_f != "TODOS":
            df_fichas_vis = df_fichas_vis[df_fichas_vis["ESTADO"] == sel_est_f]

        if df_fichas_vis.empty:
            st.info("No se encontraron colaboradores con los filtros seleccionados.")
        else:
            for start_i in range(0, len(df_fichas_vis), 2):
                par_cards = df_fichas_vis.iloc[start_i : start_i + 2]
                cols_p_cards = st.columns(2, gap="medium")
                for col_pc, (_, f_row) in zip(cols_p_cards, par_cards.iterrows()):
                    es_vig = f_row["ESTADO"] == "VIGENTE"
                    badge_bg = "#DCFCE7" if es_vig else "#F1F5F9"
                    badge_fg = "#166534" if es_vig else "#475569"
                    accent_c = "#1E4D5C" if es_vig else "#94A3B8"
                    with col_pc:
                        st.markdown(
                            f'<div class="staff-card" style="--staff-accent: {accent_c};">'
                            f'<div class="staff-card-top">'
                            f'<div class="staff-name">{f_row["NOMBRE_COMPLETO"]}</div>'
                            f'<span class="staff-badge" style="background-color:{badge_bg}; color:{badge_fg};">{f_row["ESTADO"]}</span>'
                            f'</div>'
                            f'<div class="staff-role-row">'
                            f'<span class="staff-role">{f_row["CARGO"]}</span>'
                            f'<span class="staff-salary-pill">S/ {f_row["REMUNERACION"]:,.2f} / mes</span>'
                            f'</div>'
                            f'<div class="staff-section-label">Datos Personales y Formación</div>'
                            f'<div class="staff-personal-list">'
                            f'<div class="staff-row-item"><strong>DNI:</strong><span>{f_row["DNI"]}</span></div>'
                            f'<div class="staff-row-item"><strong>Celular:</strong><span>{f_row["CELULAR"]}</span></div>'
                            f'<div class="staff-row-item"><strong>Nacimiento:</strong><span>{f_row["FNAC_EDAD"]}</span></div>'
                            f'<div class="staff-row-item"><strong>Formación:</strong><span>{f_row["FORMACION"]}</span></div>'
                            f'</div>'
                            f'<div class="staff-contract-box">'
                            f'<div class="staff-section-label" style="margin-bottom:0.15rem;">Condiciones Contractuales</div>'
                            f'<div class="staff-row-item"><strong>Modalidad:</strong><span>{f_row["MODALIDAD"]}</span></div>'
                            f'<div class="staff-row-item"><strong>Jornada:</strong><span>{f_row["DIAS"]} · {f_row["HORARIO"]}</span></div>'
                            f'<div class="staff-row-item"><strong>Vigencia:</strong><span>Ingreso {f_row["INGRESO"]} · Término {f_row["SALIDA"]}</span></div>'
                            f'<div class="staff-row-item"><strong>Duración:</strong><span>{f_row["DURACION"]}</span></div>'
                            f'</div>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )
    else:
        st.info("No hay personal ni contratos registrados todavía.")


if pestana_activa == "Dashboard":
    render_tab0()
elif pestana_activa == "Matrícula y Alumnos":
    render_tab1()
elif pestana_activa == "Finanzas y Balance":
    render_tab2()
elif pestana_activa == "Caja y Pagos":
    render_tab3()
elif pestana_activa == "Historial y Progresión":
    render_tab4()
elif pestana_activa == "Programas y Secciones":
    render_tab5()
elif pestana_activa == "Personal y Planilla":
    render_tab6()
