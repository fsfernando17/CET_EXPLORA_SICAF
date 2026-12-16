from __future__ import annotations

import calendar
import io
import re
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

import gspread
import pandas as pd
import streamlit as st
from google.oauth2.service_account import Credentials
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


# ==============================================================================
# 1. CONFIGURACIÓN GENERAL DE PÁGINA Y ESTILOS VISUALES (CSS)
# ==============================================================================
st.set_page_config(
    page_title="SIGAF Explora | Gestión Académica y Financiera",
    page_icon="🧸",
    layout="wide",
    initial_sidebar_state="collapsed",
)

ESTILOS_SIGAF = """
<style>
/* --------------------------------------------------------------------------
   1. PALETA DE COLORES Y TIPOGRAFÍA BASE
   -------------------------------------------------------------------------- */
:root {
    --bg-canvas: #f7f5f0;
    --bg-surface: #ffffff;
    --bg-pill: #f4f1ea;
    --bg-pill-hover: #eae3d5;
    --border-light: #e5dfd3;
    --border-medium: #cbc1ae;
    --text-dark: #1c1917;
    --text-body: #44403c;
    --text-muted: #78716c;
    --brand-navy: #0f3d5e;
    --brand-navy-light: #e8f1f8;
    --brand-green: #166534;
    --brand-green-light: #dcfce7;
    --brand-blue: #1d4ed8;
    --brand-amber: #b45309;
    --brand-amber-light: #fef3c7;
    --brand-red: #b91c1c;
    --brand-red-light: #fee2e2;
    --brand-coral: #c2410c;
}

.stApp {
    background-color: var(--bg-canvas);
    color: var(--text-dark);
}

.block-container {
    padding-top: 1.15rem !important;
    padding-bottom: 2.5rem !important;
    max-width: 1440px !important;
}

#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header[data-testid="stHeader"] {
    background: transparent !important;
}

/* --------------------------------------------------------------------------
   2. CABECERA INSTITUCIONAL
   -------------------------------------------------------------------------- */
.sigaf-header {
    background: var(--bg-surface);
    border: 1px solid var(--border-light);
    border-radius: 16px;
    padding: 1rem 1.4rem;
    margin-bottom: 0.85rem;
    box-shadow: 0 2px 8px rgba(28, 25, 23, 0.04);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.75rem;
}

.sigaf-header-title {
    font-size: 1.42rem;
    font-weight: 800;
    color: var(--text-dark);
    margin: 0;
    letter-spacing: -0.02em;
    line-height: 1.2;
}

.sigaf-header-sub {
    font-size: 0.9rem;
    color: var(--text-muted);
    margin: 0.2rem 0 0 0;
}

.sigaf-badge-online {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    background: var(--brand-green-light);
    color: var(--brand-green);
    border: 1px solid #86efac;
    border-radius: 999px;
    padding: 0.34rem 0.85rem;
    font-size: 0.79rem;
    font-weight: 700;
}

/* --------------------------------------------------------------------------
   3. BOTONES DE NAVEGACIÓN SUPERIORES (PÍLDORAS LIMPIAS SIN CASILLA)
   -------------------------------------------------------------------------- */
div[data-testid="stRadio"] > label {
    display: none !important;
}

div[data-testid="stRadio"] div[role="radiogroup"] {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: wrap !important;
    align-items: center !important;
    gap: 0.45rem !important;
    background: var(--bg-surface) !important;
    border: 1px solid var(--border-light) !important;
    border-radius: 14px !important;
    padding: 0.45rem 0.55rem !important;
    box-shadow: 0 2px 6px rgba(28, 25, 23, 0.04) !important;
    margin-bottom: 1.15rem !important;
}

div[data-testid="stRadio"] div[role="radiogroup"] > label {
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    background-color: var(--bg-pill) !important;
    border: 1px solid transparent !important;
    border-radius: 10px !important;
    padding: 0.52rem 0.95rem !important;
    margin: 0 !important;
    cursor: pointer !important;
    transition: all 0.16s ease-in-out !important;
    min-height: 38px !important;
}

/* Ocultar por completo el círculo/radio nativo en cualquier versión de Streamlit */
div[data-testid="stRadio"] div[role="radiogroup"] > label > div:first-child,
div[data-testid="stRadio"] [data-baseweb="radio"] > div:first-child,
div[data-testid="stRadio"] input[type="radio"],
div[data-testid="stRadio"] svg {
    display: none !important;
    width: 0 !important;
    height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
    opacity: 0 !important;
    position: absolute !important;
    pointer-events: none !important;
}

div[data-testid="stRadio"] div[role="radiogroup"] > label p {
    font-size: 0.88rem !important;
    font-weight: 600 !important;
    color: var(--text-body) !important;
    margin: 0 !important;
    white-space: nowrap !important;
}

div[data-testid="stRadio"] div[role="radiogroup"] > label:hover {
    background-color: var(--bg-pill-hover) !important;
    border-color: var(--border-medium) !important;
}

div[data-testid="stRadio"] div[role="radiogroup"] > label:hover p {
    color: var(--text-dark) !important;
}

div[data-testid="stRadio"] div[role="radiogroup"] > label:has(input:checked) {
    background-color: var(--brand-navy) !important;
    border-color: var(--brand-navy) !important;
    box-shadow: 0 2px 6px rgba(15, 61, 94, 0.24) !important;
}

div[data-testid="stRadio"] div[role="radiogroup"] > label:has(input:checked) p {
    color: #ffffff !important;
    font-weight: 700 !important;
}

/* --------------------------------------------------------------------------
   4. TARJETAS KPI UNIFORMES
   -------------------------------------------------------------------------- */
.kpi-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-light);
    border-top: 3.5px solid var(--brand-navy);
    border-radius: 14px;
    padding: 0.95rem 1.15rem;
    box-shadow: 0 2px 6px rgba(28, 25, 23, 0.03);
    height: 100%;
}

.kpi-card.green { border-top-color: var(--brand-green); }
.kpi-card.blue  { border-top-color: var(--brand-blue); }
.kpi-card.red   { border-top-color: var(--brand-red); }
.kpi-card.coral { border-top-color: var(--brand-coral); }
.kpi-card.amber { border-top-color: var(--brand-amber); }

.kpi-title {
    font-size: 0.73rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--text-muted);
    margin-bottom: 0.35rem;
}

.kpi-value {
    font-size: 1.62rem;
    font-weight: 800;
    color: var(--text-dark);
    line-height: 1.15;
    margin-bottom: 0.35rem;
}

.kpi-sub {
    font-size: 0.8rem;
    color: var(--text-body);
}

/* --------------------------------------------------------------------------
   5. PANELES DE POBLACIÓN Y ESTADO DE CARTERA
   -------------------------------------------------------------------------- */
.board-panel {
    background: var(--bg-surface);
    border: 1px solid var(--border-light);
    border-radius: 16px;
    padding: 1.2rem 1.35rem;
    box-shadow: 0 2px 6px rgba(28, 25, 23, 0.03);
    height: 100%;
}

.board-panel-title {
    font-size: 1.15rem;
    font-weight: 800;
    color: var(--text-dark);
    margin: 0 0 0.15rem 0;
}

.board-panel-sub {
    font-size: 0.85rem;
    color: var(--text-muted);
    margin: 0 0 1rem 0;
}

.bar-item {
    margin-bottom: 0.88rem;
}

.bar-item-header {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    font-size: 0.85rem;
    margin-bottom: 0.28rem;
    gap: 0.5rem;
}

.bar-item-name {
    font-weight: 700;
    color: var(--text-dark);
}

.bar-item-tag {
    color: var(--text-muted);
    font-weight: 500;
    font-size: 0.79rem;
}

.bar-item-metric {
    color: var(--text-body);
    font-weight: 600;
    white-space: nowrap;
}

.bar-track {
    width: 100%;
    height: 7px;
    background-color: #ebe7de;
    border-radius: 999px;
    overflow: hidden;
}

.bar-fill-navy  { height: 100%; background-color: var(--brand-navy); border-radius: 999px; }
.bar-fill-green { height: 100%; background-color: var(--brand-green); border-radius: 999px; }
.bar-fill-amber { height: 100%; background-color: var(--brand-amber); border-radius: 999px; }
.bar-fill-red   { height: 100%; background-color: var(--brand-red); border-radius: 999px; }
.bar-fill-gray  { height: 100%; background-color: #78716c; border-radius: 999px; }

/* --------------------------------------------------------------------------
   6. GUÍAS AMIGABLES, TARJETAS DE SECCIÓN Y RECIBOS
   -------------------------------------------------------------------------- */
.guide-box {
    background: #eff6ff;
    border-left: 4px solid #1d4ed8;
    border-radius: 8px;
    padding: 0.68rem 1rem;
    font-size: 0.85rem;
    color: #1e3a8a;
    margin-bottom: 0.9rem;
}

.receipt-box {
    background: #fffdf8;
    border: 1.5px dashed #b8ae99;
    border-radius: 12px;
    padding: 1.1rem 1.35rem;
    margin-top: 0.8rem;
    line-height: 1.6;
}

.section-card {
    background: #ffffff;
    border: 1px solid var(--border-light);
    border-radius: 14px;
    padding: 1rem 1.15rem;
    margin-bottom: 0.75rem;
    box-shadow: 0 1px 4px rgba(28, 25, 23, 0.03);
}

.pill-badge {
    display: inline-block;
    padding: 0.18rem 0.6rem;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 700;
}
.pill-green { background: #dcfce7; color: #166534; }
.pill-amber { background: #fef3c7; color: #b45309; }
.pill-red   { background: #fee2e2; color: #b91c1c; }
.pill-navy  { background: #e0f2fe; color: #075985; }
</style>
"""

st.markdown(ESTILOS_SIGAF, unsafe_allow_html=True)


# ==============================================================================
# 2. DEFINICIÓN DEL ESQUEMA ÚNICO Y EQUIVALENCIAS DE COLUMNAS
# ==============================================================================
ESQUEMAS_OFICIALES: Dict[str, List[str]] = {
    "ALUMNOS": [
        "ID_MATRICULA",
        "DNI",
        "APELLIDOS_NOMBRES",
        "FECHA_NACIMIENTO",
        "APODERADO",
        "CELULAR",
        "PROGRAMA",
        "SECCION",
        "MODALIDAD",
        "FECHA_INICIO",
        "ESTADO",
        "MATRICULA_PAGADA",
        "CUOTA_MENSUAL",
        "NUM_CUOTAS",
        "TOTAL_PAGADO",
        "OBSERVACION",
    ],
    "PAGOS": [
        "ID_PAGO",
        "FECHA",
        "ID_MATRICULA",
        "DNI",
        "ALUMNO",
        "PROGRAMA",
        "CONCEPTO",
        "MONTO",
        "DESCUENTO",
        "METODO_PAGO",
        "OBSERVACION",
    ],
    "HISTORIAL_EDUCATIVO": [
        "ID_HISTORIAL",
        "DNI",
        "ALUMNO",
        "PROGRAMA",
        "SECCION",
        "PERIODO",
        "ESTADO",
        "OBSERVACION",
    ],
    "CATALOGO": [
        "CODIGO",
        "PROGRAMA",
        "RANGO_EDAD",
        "SECCION",
        "TURNO",
        "HORARIO",
        "DOCENTE",
        "AFORO",
        "MENSUALIDAD_BASE",
        "DURACION_MESES",
        "ESTADO_SECCION",
    ],
    "TRABAJADORES": [
        "DNI",
        "APELLIDOS_NOMBRES",
        "CARGO",
        "CELULAR",
        "CORREO",
        "ESTADO",
    ],
    "INFORMACION_LABORAL": [
        "ID_CONTRATO",
        "DNI",
        "TRABAJADOR",
        "CARGO",
        "TIPO_CONTRATO",
        "FECHA_INICIO",
        "FECHA_FIN",
        "SUELDO_MENSUAL",
        "ESTADO",
    ],
}

ALIAS_COLUMNAS: Dict[str, Dict[str, str]] = {
    "ALUMNOS": {
        "CODIGO": "ID_MATRICULA",
        "COD_MATRICULA": "ID_MATRICULA",
        "ID_ALUMNO": "ID_MATRICULA",
        "NOMBRES_Y_APELLIDOS": "APELLIDOS_NOMBRES",
        "ALUMNO": "APELLIDOS_NOMBRES",
        "NOMBRE_ALUMNO": "APELLIDOS_NOMBRES",
        "NOMBRE_DEL_NINO": "APELLIDOS_NOMBRES",
        "FEC_NACIMIENTO": "FECHA_NACIMIENTO",
        "NOMBRE_APODERADO": "APODERADO",
        "TELEFONO": "CELULAR",
        "GRUPO": "SECCION",
        "ESTADO_ACADEMICO": "ESTADO",
        "ESTADO_MATRICULA": "ESTADO",
        "MATRICULA": "MATRICULA_PAGADA",
        "MONTO_MATRICULA": "MATRICULA_PAGADA",
        "CUOTA_PACTADA": "CUOTA_MENSUAL",
        "MENSUALIDAD": "CUOTA_MENSUAL",
        "MONTO_CUOTA": "CUOTA_MENSUAL",
        "CANTIDAD_CUOTAS": "NUM_CUOTAS",
        "CUOTAS_PACTADAS": "NUM_CUOTAS",
        "TOTAL_CUOTAS": "NUM_CUOTAS",
        "MESES": "NUM_CUOTAS",
        "MONTO_PAGADO": "TOTAL_PAGADO",
        "ACUMULADO_PAGADO": "TOTAL_PAGADO",
        "PAGADO": "TOTAL_PAGADO",
        "OBSERVACIONES": "OBSERVACION",
    },
    "PAGOS": {
        "CODIGO_PAGO": "ID_PAGO",
        "FECHA_PAGO": "FECHA",
        "FECHA_DEL_PAGO": "FECHA",
        "CODIGO_MATRICULA": "ID_MATRICULA",
        "APELLIDOS_NOMBRES": "ALUMNO",
        "NOMBRE_ALUMNO": "ALUMNO",
        "MONTO_PAGADO": "MONTO",
        "MONTO_EFECTIVO": "MONTO",
        "IMPORTE": "MONTO",
        "DESCUENTO_OTORGADO": "DESCUENTO",
        "FORMA_PAGO": "METODO_PAGO",
        "MEDIO_PAGO": "METODO_PAGO",
        "DETALLE": "OBSERVACION",
        "OBSERVACIONES": "OBSERVACION",
    },
    "HISTORIAL_EDUCATIVO": {
        "CODIGO": "ID_HISTORIAL",
        "APELLIDOS_NOMBRES": "ALUMNO",
        "GRUPO": "SECCION",
        "ANIO": "PERIODO",
        "OBSERVACIONES": "OBSERVACION",
    },
    "CATALOGO": {
        "ID_SECCION": "CODIGO",
        "EDAD": "RANGO_EDAD",
        "GRUPO": "SECCION",
        "CAPACIDAD": "AFORO",
        "CUOTA_BASE": "MENSUALIDAD_BASE",
        "MENSUALIDAD": "MENSUALIDAD_BASE",
        "DURACION": "DURACION_MESES",
        "ESTADO": "ESTADO_SECCION",
    },
    "TRABAJADORES": {
        "NOMBRE": "APELLIDOS_NOMBRES",
        "PUESTO": "CARGO",
        "TELEFONO": "CELULAR",
        "EMAIL": "CORREO",
    },
    "INFORMACION_LABORAL": {
        "CODIGO": "ID_CONTRATO",
        "APELLIDOS_NOMBRES": "TRABAJADOR",
        "NOMBRE": "TRABAJADOR",
        "PUESTO": "CARGO",
        "MODALIDAD": "TIPO_CONTRATO",
        "SUELDO": "SUELDO_MENSUAL",
        "REMUNERACION": "SUELDO_MENSUAL",
    },
}

PROGRAMAS_ESTANDAR: List[Tuple[str, str]] = [
    ("EXPLORA BABY", "4 A 11 MESES"),
    ("EXPLORA KIDS", "1 A 2 AÑOS"),
    ("EXPLORA JUNIOR", "2 A 3 AÑOS"),
    ("EXPLORA PRE KINDER", "2 A 3 AÑOS"),
    ("EXPLORA PRE INICIAL", "3 A 4 AÑOS"),
    ("MINI SCHOOL", "2 A 3 AÑOS"),
]

ESTADOS_ALUMNO_ACTIVO = {
    "ACTIVO",
    "ACTIVA",
    "EN CURSO",
    "VIGENTE",
    "MATRICULADO",
    "MATRICULADA",
    "REGULAR",
}

ESTADOS_SECCION_ACTIVA = {
    "EN CURSO",
    "ACTIVO",
    "ACTIVA",
    "ABIERTA",
    "VIGENTE",
}

MESES_ES = [
    "ENERO",
    "FEBRERO",
    "MARZO",
    "ABRIL",
    "MAYO",
    "JUNIO",
    "JULIO",
    "AGOSTO",
    "SEPTIEMBRE",
    "OCTUBRE",
    "NOVIEMBRE",
    "DICIEMBRE",
]


# ==============================================================================
# 3. FUNCIONES AUXILIARES DE NORMALIZACIÓN Y FORMATO ÚNICO
# ==============================================================================
def limpiar_texto_plano(valor: Any) -> str:
    """Estandariza textos a mayúsculas sin tildes ni espacios dobles."""
    if valor is None or (isinstance(valor, float) and pd.isna(valor)):
        return ""
    txt = str(valor).strip().upper()
    txt = "".join(
        c for c in unicodedata.normalize("NFD", txt)
        if unicodedata.category(c) != "Mn"
    )
    txt = re.sub(r"[-_/]+", " ", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt


def normalizar_nombre_programa(valor: Any) -> str:
    """
    Unifica variantes de escritura en las hojas de Explora:
      - 'EXPLORA PRE-INCIAL', 'PRE INICIAL', 'EXPLORA PRE INICIAL (A1)' -> 'EXPLORA PRE INICIAL'
      - 'PRE-KINDER', 'PREKINDER' -> 'EXPLORA PRE KINDER'
      - 'MINISCHOOL' -> 'MINI SCHOOL'
    """
    s = limpiar_texto_plano(valor)
    if not s:
        return "SIN PROGRAMA"
    s = re.sub(r"\(.*?\)", "", s).strip()
    s = re.sub(r"\bGRUPO\s+[A-Z0-9]+\b", "", s).strip()
    s = re.sub(r"\bSECCION\s+[A-Z0-9]+\b", "", s).strip()

    s = s.replace("PRE INCIAL", "PRE INICIAL")
    s = s.replace("PREINICIAL", "PRE INICIAL")
    s = s.replace("PREKINDER", "PRE KINDER")
    s = s.replace("MINISCHOOL", "MINI SCHOOL")
    s = re.sub(r"\s+", " ", s).strip()

    if s in {"BABY", "KIDS", "JUNIOR", "PRE KINDER", "PRE INICIAL"}:
        s = f"EXPLORA {s}"
    return s


def parsear_monto(valor: Any) -> float:
    """
    Convierte cualquier celda monetaria a float con 2 decimales.
    Maneja 'S/. 400,00', 'S/ 400.00', 'EXONERADO', 'NUEVO', 'NO SE CUENTA', etc.
    """
    if valor is None or (isinstance(valor, float) and pd.isna(valor)):
        return 0.0
    if isinstance(valor, (int, float)):
        return round(float(valor), 2)

    txt = str(valor).strip().upper()
    if txt in {
        "",
        "-",
        "NONE",
        "NAN",
        "NULL",
        "EXONERADO",
        "NUEVO",
        "NO SE CUENTA",
        "PENDIENTE",
        "SIN PAGO",
    }:
        return 0.0

    coincidencias = re.findall(r"-?\d[\d.,]*", txt)
    if not coincidencias:
        return 0.0
    num_str = coincidencias[0]

    if "," in num_str and "." in num_str:
        if num_str.rfind(",") > num_str.rfind("."):
            num_str = num_str.replace(".", "").replace(",", ".")
        else:
            num_str = num_str.replace(",", "")
    elif "," in num_str:
        partes = num_str.split(",")
        if len(partes[-1]) in (1, 2):
            num_str = num_str.replace(",", ".")
        else:
            num_str = num_str.replace(",", "")

    try:
        return round(float(num_str), 2)
    except ValueError:
        return 0.0


def parsear_entero(valor: Any, defecto: int = 1) -> int:
    num = parsear_monto(valor)
    return int(round(num)) if num > 0 else defecto


def formatear_soles(valor: Any) -> str:
    """Formato único e invariable en todo el sistema: S/ 1,250.00"""
    return f"S/ {parsear_monto(valor):,.2f}"


def calcular_edad_texto(fecha_nac_str: Any) -> str:
    """Calcula edad legible en años y meses."""
    if not fecha_nac_str or str(fecha_nac_str).strip() == "":
        return "No registrada"
    dt = pd.to_datetime(str(fecha_nac_str).strip(), dayfirst=True, errors="coerce")
    if pd.isna(dt):
        return "No registrada"
    hoy = pd.Timestamp.today()
    meses_tot = (hoy.year - dt.year) * 12 + (hoy.month - dt.month)
    if hoy.day < dt.day:
        meses_tot -= 1
    if meses_tot < 0:
        return "0 meses"
    anios = meses_tot // 12
    meses = meses_tot % 12
    if anios == 0:
        return f"{meses} mes(es)"
    return f"{anios} año(s) - {meses:02d} mes(es)"


def es_alumno_activo(estado: Any) -> bool:
    return limpiar_texto_plano(estado) in ESTADOS_ALUMNO_ACTIVO


def es_seccion_activa(estado: Any) -> bool:
    return limpiar_texto_plano(estado) in ESTADOS_SECCION_ACTIVA


def formatear_cuota_ratio(cubiertas: float, total: int) -> str:
    cub_txt = (
        f"{int(cubiertas)}"
        if float(cubiertas).is_integer()
        else f"{cubiertas:.1f}"
    )
    return f"{cub_txt} / {int(total)}"


def construir_cronograma_alumno(alumno_row: pd.Series) -> pd.DataFrame:
    """
    Genera el detalle cuota por cuota (Cuota 1 .. Cuota N) para el alumno,
    indicando el mes estimado, monto pactado, monto aplicado y estado de cada cuota.
    """
    cuota = float(alumno_row["CUOTA_MENSUAL"])
    ncuotas = max(1, int(alumno_row["NUM_CUOTAS"]))
    total_pagado = float(alumno_row["TOTAL_PAGADO"])
    f_ini = pd.to_datetime(alumno_row["FECHA_INICIO"], dayfirst=True, errors="coerce")
    hoy = pd.Timestamp.today()

    saldo_disponible = total_pagado
    filas = []

    for i in range(1, ncuotas + 1):
        if pd.notna(f_ini):
            fecha_cuota = f_ini + pd.DateOffset(months=i - 1)
            mes_etiqueta = f"{MESES_ES[fecha_cuota.month - 1]} {fecha_cuota.year}"
            vencida = fecha_cuota < hoy.replace(day=1)
        else:
            mes_etiqueta = f"MES {i}"
            vencida = False

        if cuota <= 0:
            cubierto = 0.0
            estado_c = "EXONERADA"
        elif saldo_disponible >= cuota - 0.01:
            cubierto = cuota
            saldo_disponible = round(saldo_disponible - cuota, 2)
            estado_c = "PAGADA"
        elif saldo_disponible > 0:
            cubierto = round(saldo_disponible, 2)
            saldo_disponible = 0.0
            estado_c = "PARCIAL"
        else:
            cubierto = 0.0
            estado_c = "VENCIDA" if vencida else "PENDIENTE"

        pendiente_c = max(0.0, round(cuota - cubierto, 2))
        filas.append(
            {
                "Cuota": f"Cuota {i:02d}",
                "Periodo": mes_etiqueta,
                "Monto Cuota": formatear_soles(cuota),
                "Pagado": formatear_soles(cubierto),
                "Pendiente": formatear_soles(pendiente_c),
                "Estado": estado_c,
            }
        )

    return pd.DataFrame(filas)


# ==============================================================================
# 4. CONEXIÓN Y SINCRONIZACIÓN CON GOOGLE SHEETS
# ==============================================================================
@st.cache_resource(show_spinner=False)
def conectar_gspread() -> gspread.Client:
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    if "gcp_service_account" not in st.secrets:
        raise RuntimeError(
            "Falta la sección [gcp_service_account] en .streamlit/secrets.toml"
        )
    creds = Credentials.from_service_account_info(
        dict(st.secrets["gcp_service_account"]), scopes=scopes
    )
    return gspread.authorize(creds)


def obtener_spreadsheet() -> gspread.Spreadsheet:
    client = conectar_gspread()
    if "sheet_id" in st.secrets and str(st.secrets["sheet_id"]).strip():
        return client.open_by_key(str(st.secrets["sheet_id"]).strip())
    if "spreadsheet_id" in st.secrets and str(st.secrets["spreadsheet_id"]).strip():
        return client.open_by_key(str(st.secrets["spreadsheet_id"]).strip())
    nombre = st.secrets.get(
        "sheet_name", st.secrets.get("spreadsheet_name", "SIGAF_EXPLORA")
    )
    return client.open(str(nombre).strip())


def leer_pestana_normalizada(
    libro: gspread.Spreadsheet, nombre_hoja: str
) -> pd.DataFrame:
    """Lee una pestaña de Google Sheets, estandariza encabezados y asegura esquema."""
    cols_oficiales = ESQUEMAS_OFICIALES[nombre_hoja]
    try:
        ws = libro.worksheet(nombre_hoja)
    except gspread.WorksheetNotFound:
        ws = libro.add_worksheet(
            title=nombre_hoja, rows=500, cols=len(cols_oficiales)
        )
        ws.append_row(cols_oficiales, value_input_option="USER_ENTERED")
        return pd.DataFrame(columns=cols_oficiales)

    valores = ws.get_all_values()
    if not valores or len(valores) < 2:
        return pd.DataFrame(columns=cols_oficiales)

    raw_headers = [
        limpiar_texto_plano(h).replace(" ", "_") for h in valores[0]
    ]
    headers_unicos: List[str] = []
    vistos: Dict[str, int] = {}
    for idx, h in enumerate(raw_headers):
        base = h if h else f"COL_{idx+1}"
        if base in vistos:
            vistos[base] += 1
            headers_unicos.append(f"{base}_{vistos[base]}")
        else:
            vistos[base] = 0
            headers_unicos.append(base)

    df = pd.DataFrame(valores[1:], columns=headers_unicos)

    mapa_alias = ALIAS_COLUMNAS.get(nombre_hoja, {})
    renombres = {}
    for col_actual, col_destino in mapa_alias.items():
        if col_actual in df.columns and col_destino not in df.columns:
            renombres[col_actual] = col_destino
    if renombres:
        df = df.rename(columns=renombres)

    for col in cols_oficiales:
        if col not in df.columns:
            df[col] = ""

    df = df[cols_oficiales].copy()
    df = df[
        df.apply(lambda fila: any(str(v).strip() != "" for v in fila), axis=1)
    ].reset_index(drop=True)
    return df


def reconstruir_y_sanear_tablas(
    tablas: Dict[str, pd.DataFrame]
) -> Dict[str, pd.DataFrame]:
    """
    Sanea y concilia todas las tablas en memoria:
      1. Corrige cruces entre CUOTA_MENSUAL y NUM_CUOTAS (ej. cuota=9 y num_cuotas=400).
      2. Concilia pagos registrados en PAGOS con TOTAL_PAGADO en ALUMNOS.
      3. Normaliza nombres de programas ('EXPLORA PRE-INCIAL' -> 'EXPLORA PRE INICIAL').
      4. Calcula situación financiera real de cada matrícula.
    """
    df_a = tablas["ALUMNOS"].copy()
    df_p = tablas["PAGOS"].copy()
    df_h = tablas["HISTORIAL_EDUCATIVO"].copy()
    df_c = tablas["CATALOGO"].copy()
    df_t = tablas["TRABAJADORES"].copy()
    df_l = tablas["INFORMACION_LABORAL"].copy()

    # 1. Sanear PAGOS
    if not df_p.empty:
        df_p["MONTO"] = df_p["MONTO"].apply(parsear_monto)
        df_p["DESCUENTO"] = df_p["DESCUENTO"].apply(parsear_monto)
        df_p["PROGRAMA"] = df_p["PROGRAMA"].apply(normalizar_nombre_programa)
        df_p["ID_MATRICULA"] = df_p["ID_MATRICULA"].astype(str).str.strip()
        df_p["DNI"] = df_p["DNI"].astype(str).str.strip()

    pagos_por_mat: Dict[str, float] = {}
    pagos_por_dni: Dict[str, float] = {}
    if not df_p.empty:
        for _, rp in df_p.iterrows():
            idm = str(rp["ID_MATRICULA"]).strip()
            dni = str(rp["DNI"]).strip()
            monto_ef = parsear_monto(rp["MONTO"]) + parsear_monto(rp["DESCUENTO"])
            if idm:
                pagos_por_mat[idm] = round(pagos_por_mat.get(idm, 0.0) + monto_ef, 2)
            if dni:
                pagos_por_dni[dni] = round(pagos_por_dni.get(dni, 0.0) + monto_ef, 2)

    # 2. Sanear ALUMNOS
    if not df_a.empty:
        df_a["ID_MATRICULA"] = df_a["ID_MATRICULA"].astype(str).str.strip()
        df_a["DNI"] = df_a["DNI"].astype(str).str.strip()
        df_a["PROGRAMA_NORM"] = df_a["PROGRAMA"].apply(normalizar_nombre_programa)
        df_a["SECCION_NORM"] = df_a["SECCION"].apply(
            lambda x: limpiar_texto_plano(x) if str(x).strip() else "A1"
        )
        df_a["ESTADO_NORM"] = df_a["ESTADO"].apply(
            lambda x: limpiar_texto_plano(x) if str(x).strip() else "ACTIVO"
        )
        df_a["ES_ACTIVO"] = df_a["ESTADO_NORM"].apply(es_alumno_activo)
        df_a["EDAD_CALC"] = df_a["FECHA_NACIMIENTO"].apply(calcular_edad_texto)

        cuotas_limpias: List[float] = []
        num_cuotas_limpias: List[int] = []
        matriculas_limpias: List[float] = []
        totales_contratados: List[float] = []
        totales_pagados: List[float] = []
        cuotas_cubiertas_list: List[float] = []
        saldos_pendientes: List[float] = []
        saldos_vencidos: List[float] = []
        estados_cartera: List[str] = []

        hoy = pd.Timestamp.today()

        for idx, row in df_a.iterrows():
            idm = row["ID_MATRICULA"] or f"MAT-{idx+1:04d}"
            df_a.at[idx, "ID_MATRICULA"] = idm
            dni = row["DNI"]

            mat_pag = parsear_monto(row["MATRICULA_PAGADA"])
            cuota = parsear_monto(row["CUOTA_MENSUAL"])
            ncuotas = parsear_entero(row["NUM_CUOTAS"], defecto=1)

            # Autocorrección si cuota mensual y número de cuotas vinieron invertidos
            if 0 < cuota <= 24 and ncuotas >= 50:
                cuota, ncuotas = float(ncuotas), int(round(cuota))

            if cuota == 0 and not df_c.empty:
                match_cat = df_c[
                    df_c["PROGRAMA"].apply(normalizar_nombre_programa)
                    == row["PROGRAMA_NORM"]
                ]
                if not match_cat.empty:
                    base_cat = parsear_monto(match_cat.iloc[0]["MENSUALIDAD_BASE"])
                    if base_cat > 0:
                        cuota = base_cat

            pagado_hoja = parsear_monto(row["TOTAL_PAGADO"])
            pagado_caja = pagos_por_mat.get(idm, pagos_por_dni.get(dni, 0.0))
            total_pagado = max(pagado_hoja, pagado_caja)

            total_contrato = round(cuota * ncuotas, 2)
            saldo_pend = max(0.0, round(total_contrato - total_pagado, 2))

            if cuota > 0:
                cubiertas = round(total_pagado / cuota, 1)
                if cubiertas > ncuotas:
                    cubiertas = float(ncuotas)
            else:
                cubiertas = float(ncuotas) if total_contrato == 0 else 0.0

            saldo_venc = 0.0
            est_acad = row["ESTADO_NORM"]
            if est_acad == "RETIRADO":
                cartera = "RETIRADO"
            elif total_contrato == 0 or saldo_pend == 0:
                cartera = "AL DÍA"
            elif total_pagado == 0 and mat_pag == 0:
                cartera = "MATRICULADO"
            else:
                f_ini = pd.to_datetime(
                    row["FECHA_INICIO"], dayfirst=True, errors="coerce"
                )
                if pd.notna(f_ini):
                    meses_trans = (
                        (hoy.year - f_ini.year) * 12 + (hoy.month - f_ini.month) + 1
                    )
                    meses_trans = max(1, min(ncuotas, meses_trans))
                    esperado_hoy = round(meses_trans * cuota, 2)
                    if total_pagado + 0.01 < esperado_hoy:
                        saldo_venc = round(esperado_hoy - total_pagado, 2)
                        cartera = "ATRASADO"
                    elif cubiertas > meses_trans:
                        cartera = "ADELANTADO"
                    else:
                        cartera = "AL DÍA"
                else:
                    cartera = "AL DÍA"

            cuotas_limpias.append(cuota)
            num_cuotas_limpias.append(ncuotas)
            matriculas_limpias.append(mat_pag)
            totales_contratados.append(total_contrato)
            totales_pagados.append(total_pagado)
            cuotas_cubiertas_list.append(cubiertas)
            saldos_pendientes.append(saldo_pend)
            saldos_vencidos.append(saldo_venc)
            estados_cartera.append(cartera)

        df_a["MATRICULA_PAGADA"] = matriculas_limpias
        df_a["CUOTA_MENSUAL"] = cuotas_limpias
        df_a["NUM_CUOTAS"] = num_cuotas_limpias
        df_a["TOTAL_CONTRATADO"] = totales_contratados
        df_a["TOTAL_PAGADO"] = totales_pagados
        df_a["CUOTAS_CUBIERTAS"] = cuotas_cubiertas_list
        df_a["SALDO_PENDIENTE"] = saldos_pendientes
        df_a["SALDO_VENCIDO"] = saldos_vencidos
        df_a["ESTADO_CARTERA"] = estados_cartera

    # 3. Sanear CATALOGO
    if not df_c.empty:
        df_c["PROGRAMA_NORM"] = df_c["PROGRAMA"].apply(normalizar_nombre_programa)
        df_c["SECCION_NORM"] = df_c["SECCION"].apply(
            lambda x: limpiar_texto_plano(x) if str(x).strip() else "A1"
        )
        df_c["MENSUALIDAD_BASE"] = df_c["MENSUALIDAD_BASE"].apply(parsear_monto)
        df_c["AFORO"] = df_c["AFORO"].apply(lambda x: parsear_entero(x, 12))
        df_c["DURACION_MESES"] = df_c["DURACION_MESES"].apply(
            lambda x: parsear_entero(x, 9)
        )
        df_c["ACTIVA_BOOL"] = df_c["ESTADO_SECCION"].apply(es_seccion_activa)

    # 4. Sanear INFORMACION_LABORAL
    if not df_l.empty:
        df_l["SUELDO_MENSUAL"] = df_l["SUELDO_MENSUAL"].apply(parsear_monto)
        df_l["VIGENTE_BOOL"] = df_l["ESTADO"].apply(es_alumno_activo)

    return {
        "ALUMNOS": df_a,
        "PAGOS": df_p,
        "HISTORIAL_EDUCATIVO": df_h,
        "CATALOGO": df_c,
        "TRABAJADORES": df_t,
        "INFORMACION_LABORAL": df_l,
    }


def cargar_base_completa(forzar_recarga: bool = False) -> Dict[str, pd.DataFrame]:
    if "sigaf_cache" in st.session_state and not forzar_recarga:
        return st.session_state["sigaf_cache"]

    libro = obtener_spreadsheet()
    nombres = list(ESQUEMAS_OFICIALES.keys())
    with ThreadPoolExecutor(max_workers=6) as pool:
        resultados = list(
            pool.map(lambda h: leer_pestana_normalizada(libro, h), nombres)
        )

    crudo = dict(zip(nombres, resultados))
    saneado = reconstruir_y_sanear_tablas(crudo)
    st.session_state["sigaf_cache"] = saneado
    st.session_state["sigaf_last_sync"] = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    return saneado


def guardar_pestana_en_sheets(nombre_hoja: str, df: pd.DataFrame) -> None:
    """Sobrescribe una pestaña en Google Sheets con esquema limpio y columnas oficiales."""
    libro = obtener_spreadsheet()
    ws = libro.worksheet(nombre_hoja)
    cols = ESQUEMAS_OFICIALES[nombre_hoja]

    df_out = pd.DataFrame()
    for c in cols:
        if c in df.columns:
            df_out[c] = df[c].fillna("")
        else:
            df_out[c] = ""

    filas = [cols] + df_out.values.tolist()
    ws.clear()
    ws.update("A1", filas, value_input_option="USER_ENTERED")
    cargar_base_completa(forzar_recarga=True)


def insertar_registro_en_sheets(nombre_hoja: str, registro: Dict[str, Any]) -> None:
    """Inserta una nueva fila en la hoja especificada."""
    libro = obtener_spreadsheet()
    ws = libro.worksheet(nombre_hoja)
    cols = ESQUEMAS_OFICIALES[nombre_hoja]
    fila = [registro.get(c, "") for c in cols]
    ws.append_row(fila, value_input_option="USER_ENTERED")
    cargar_base_completa(forzar_recarga=True)


# ==============================================================================
# 5. EXPORTACIONES EXCEL PROFESIONALES E IMPORTADOR MENSUAL
# ==============================================================================
def generar_excel_profesional(hojas_dict: Dict[str, pd.DataFrame]) -> bytes:
    """Genera un libro Excel estilizado listo para descargar o imprimir."""
    wb = Workbook()
    wb.remove(wb.active)

    fill_header = PatternFill(
        start_color="0F3D5E", end_color="0F3D5E", fill_type="solid"
    )
    fill_zebra = PatternFill(
        start_color="F8FAFC", end_color="F8FAFC", fill_type="solid"
    )
    font_header = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    font_body = Font(name="Calibri", size=10, color="1E293B")
    borde_suave = Border(
        left=Side(style="thin", color="CBD5E1"),
        right=Side(style="thin", color="CBD5E1"),
        top=Side(style="thin", color="CBD5E1"),
        bottom=Side(style="thin", color="CBD5E1"),
    )

    for titulo_hoja, df in hojas_dict.items():
        ws = wb.create_sheet(title=titulo_hoja[:31])
        if df is None or df.empty:
            ws["A1"] = "Sin registros disponibles"
            continue

        columnas = list(df.columns)
        for col_idx, col_name in enumerate(columnas, start=1):
            celda = ws.cell(row=1, column=col_idx, value=str(col_name))
            celda.fill = fill_header
            celda.font = font_header
            celda.alignment = Alignment(horizontal="center", vertical="center")
            celda.border = borde_suave

        for row_idx, fila in enumerate(df.itertuples(index=False), start=2):
            for col_idx, val in enumerate(fila, start=1):
                celda = ws.cell(row=row_idx, column=col_idx, value=val)
                celda.font = font_body
                celda.border = borde_suave
                if row_idx % 2 == 1:
                    celda.fill = fill_zebra

        ws.freeze_panes = "A2"
        ws.auto_filter.ref = f"A1:{get_column_letter(len(columnas))}{len(df)+1}"

        for col_idx, col_name in enumerate(columnas, start=1):
            max_len = max(
                [len(str(col_name))]
                + [len(str(v)) for v in df[col_name].astype(str).tolist()[:150]]
            )
            ws.column_dimensions[get_column_letter(col_idx)].width = min(
                42, max_len + 4
            )

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()


def generar_excel_asistencia_salon(
    programa: str,
    seccion: str,
    docente: str,
    turno: str,
    horario: str,
    mes_num: int,
    anio: int,
    df_ninos: pd.DataFrame,
) -> bytes:
    """
    Genera la hoja de asistencia mensual estilo operativo de Explora
    con los días hábiles de lunes a viernes y leyenda (A) Asistencia, (F) Falta, (FE) Feriado.
    """
    wb = Workbook()
    ws = wb.active
    ws.title = f"ASIST_{MESES_ES[mes_num - 1][:10]}"

    dias_habiles: List[date] = []
    num_dias = calendar.monthrange(anio, mes_num)[1]
    for d in range(1, num_dias + 1):
        fecha_d = date(anio, mes_num, d)
        if fecha_d.weekday() < 5:  # Lunes a Viernes
            dias_habiles.append(fecha_d)

    font_title = Font(name="Calibri", size=12, bold=True, color="0F3D5E")
    font_meta = Font(name="Calibri", size=10, bold=True, color="334155")
    font_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    fill_hdr = PatternFill(start_color="0F3D5E", end_color="0F3D5E", fill_type="solid")
    borde = Border(
        left=Side(style="thin", color="94A3B8"),
        right=Side(style="thin", color="94A3B8"),
        top=Side(style="thin", color="94A3B8"),
        bottom=Side(style="thin", color="94A3B8"),
    )

    ws["A1"] = f"{MESES_ES[mes_num - 1]} {anio} — ASISTENCIA '{seccion}' {programa}"
    ws["A1"].font = font_title
    ws["A2"] = f"TURNO: {turno}   |   HORARIO: {horario}   |   DOCENTE: {docente}"
    ws["A2"].font = font_meta
    ws["A3"] = "LEYENDA:   (A) ASISTENCIA     (F) FALTA     (FE) FERIADO"
    ws["A3"].font = font_meta

    row_hdr = 5
    ws.cell(row=row_hdr, column=1, value="N°").fill = fill_hdr
    ws.cell(row=row_hdr, column=1).font = font_hdr
    ws.cell(row=row_hdr, column=1).alignment = Alignment(horizontal="center")

    ws.cell(row=row_hdr, column=2, value="APELLIDOS Y NOMBRES DEL ALUMNO").fill = fill_hdr
    ws.cell(row=row_hdr, column=2).font = font_hdr

    for idx_d, fd in enumerate(dias_habiles, start=3):
        c = ws.cell(row=row_hdr, column=idx_d, value=fd.strftime("%d/%m"))
        c.fill = fill_hdr
        c.font = font_hdr
        c.alignment = Alignment(horizontal="center")
        ws.column_dimensions[get_column_letter(idx_d)].width = 7

    ws.column_dimensions["A"].width = 5
    ws.column_dimensions["B"].width = 36

    for idx_n, (_, rn) in enumerate(df_ninos.iterrows(), start=1):
        r_curr = row_hdr + idx_n
        c1 = ws.cell(row=r_curr, column=1, value=idx_n)
        c1.alignment = Alignment(horizontal="center")
        c1.border = borde

        c2 = ws.cell(row=r_curr, column=2, value=rn["APELLIDOS_NOMBRES"])
        c2.border = borde

        for idx_d in range(3, len(dias_habiles) + 3):
            cd = ws.cell(row=r_curr, column=idx_d, value="")
            cd.alignment = Alignment(horizontal="center")
            cd.border = borde

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()


def importar_excel_mensual_explora(
    archivo_bytes: bytes,
    programa_destino: str,
    seccion_destino: str,
    cuota_default: float = 400.0,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Lee archivos mensuales de Explora (como GRUPO 'A'_PRE INICIAL.xlsx) con columnas
    ENERO..DICIEMBRE y textos como EXONERADO, NUEVO, NO SE CUENTA, y los transforma
    en registros estandarizados para ALUMNOS y PAGOS.
    """
    xls = pd.ExcelFile(io.BytesIO(archivo_bytes))
    hoja_pagos = xls.sheet_names[0]
    raw = pd.read_excel(xls, sheet_name=hoja_pagos, header=None)

    fila_header = None
    for i in range(min(15, len(raw))):
        fila_txt = " ".join(str(x).upper() for x in raw.iloc[i].tolist())
        if "NOMBRES" in fila_txt or "APODERADO" in fila_txt or "ENERO" in fila_txt:
            fila_header = i
            break

    if fila_header is None:
        raise ValueError(
            "No se identificó la fila de encabezados (Nombres, Apoderado, Enero...)."
        )

    df_raw = pd.read_excel(xls, sheet_name=hoja_pagos, header=fila_header)

    alumnos_nuevos = []
    pagos_nuevos = []
    estado_bloque = "ACTIVO"

    for _, r in df_raw.iterrows():
        valores_fila = [str(v).strip() for v in r.tolist()]
        texto_completo = " ".join(valores_fila).upper()
        if "RETIRADO" in texto_completo and len(texto_completo) < 40:
            estado_bloque = "RETIRADO"
            continue

        nombre_nino = ""
        fecha_nac = ""
        apoderado = ""
        dni = ""
        celular = ""
        estado_fila = estado_bloque
        modalidad = "DIARIO"
        fecha_ini = ""
        matricula_monto = 0.0
        obs = ""
        pagos_meses: List[Tuple[str, float]] = []

        for col_name in df_raw.columns:
            c_up = limpiar_texto_plano(col_name)
            val = r[col_name]
            val_str = "" if pd.isna(val) else str(val).strip()

            if "NOMBRE" in c_up and not nombre_nino and val_str and not val_str.isdigit():
                nombre_nino = val_str.upper()
            elif "NACIMIENTO" in c_up:
                fecha_nac = val_str
            elif "APODERADO" in c_up:
                apoderado = val_str.upper()
            elif "DNI" in c_up:
                dni = re.sub(r"\D", "", val_str)
            elif "CELULAR" in c_up:
                celular = val_str
            elif "ESTADO" in c_up and val_str:
                estado_fila = limpiar_texto_plano(val_str)
            elif "MODALIDAD" in c_up and val_str:
                modalidad = limpiar_texto_plano(val_str)
            elif "INICIO" in c_up:
                fecha_ini = val_str
            elif "MATRICULA" in c_up and "FICHA" not in c_up:
                matricula_monto = parsear_monto(val_str)
            elif "OBSERVACION" in c_up:
                obs = val_str
            elif c_up in MESES_ES:
                monto_m = parsear_monto(val_str)
                if monto_m > 0:
                    pagos_meses.append((c_up, monto_m))

        if not nombre_nino or nombre_nino in {"NAN", "NOMBRES Y APELLIDOS"}:
            continue

        id_mat = f"EXP-{len(alumnos_nuevos)+1:04d}"
        total_meses_pagados = sum(m for _, m in pagos_meses)
        total_pag = round(matricula_monto + total_meses_pagados, 2)
        num_cuotas_est = max(len(pagos_meses), 9)

        alumnos_nuevos.append(
            {
                "ID_MATRICULA": id_mat,
                "DNI": dni,
                "APELLIDOS_NOMBRES": nombre_nino,
                "FECHA_NACIMIENTO": fecha_nac,
                "APODERADO": apoderado,
                "CELULAR": celular,
                "PROGRAMA": normalizar_nombre_programa(programa_destino),
                "SECCION": seccion_destino.upper(),
                "MODALIDAD": modalidad,
                "FECHA_INICIO": fecha_ini,
                "ESTADO": estado_fila
                if estado_fila in {"ACTIVO", "RETIRADO"}
                else "ACTIVO",
                "MATRICULA_PAGADA": matricula_monto,
                "CUOTA_MENSUAL": cuota_default,
                "NUM_CUOTAS": num_cuotas_est,
                "TOTAL_PAGADO": total_pag,
                "OBSERVACION": obs,
            }
        )

        if matricula_monto > 0:
            pagos_nuevos.append(
                {
                    "ID_PAGO": f"PAG-{len(pagos_nuevos)+1:05d}",
                    "FECHA": fecha_ini or date.today().strftime("%d/%m/%Y"),
                    "ID_MATRICULA": id_mat,
                    "DNI": dni,
                    "ALUMNO": nombre_nino,
                    "PROGRAMA": normalizar_nombre_programa(programa_destino),
                    "CONCEPTO": "MATRÍCULA",
                    "MONTO": matricula_monto,
                    "DESCUENTO": 0.0,
                    "METODO_PAGO": "DIGITAL (YAPE/PLIN/TRANSF.)",
                    "OBSERVACION": "Importado desde padrón mensual",
                }
            )

        for mes_nom, monto_m in pagos_meses:
            pagos_nuevos.append(
                {
                    "ID_PAGO": f"PAG-{len(pagos_nuevos)+1:05d}",
                    "FECHA": date.today().strftime("%d/%m/%Y"),
                    "ID_MATRICULA": id_mat,
                    "DNI": dni,
                    "ALUMNO": nombre_nino,
                    "PROGRAMA": normalizar_nombre_programa(programa_destino),
                    "CONCEPTO": f"MENSUALIDAD {mes_nom}",
                    "MONTO": monto_m,
                    "DESCUENTO": 0.0,
                    "METODO_PAGO": "DIGITAL (YAPE/PLIN/TRANSF.)",
                    "OBSERVACION": "Importado desde padrón mensual",
                }
            )

    return pd.DataFrame(alumnos_nuevos), pd.DataFrame(pagos_nuevos)


# ==============================================================================
# 6. CABECERA PRINCIPAL Y NAVEGACIÓN POR PÍLDORAS
# ==============================================================================
col_head, col_sync = st.columns([5.6, 1.4])
with col_head:
    st.markdown(
        """
        <div class="sigaf-header">
            <div>
                <h1 class="sigaf-header-title">🧸 SIGAF Explora — Gestión Integral</h1>
                <p class="sigaf-header-sub">Control consolidado de matrículas, cobranzas, secciones pedagógicas y planilla</p>
            </div>
            <span class="sigaf-badge-online">● Base Conectada</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_sync:
    st.write("")
    if st.button(
        "🔄 Actualizar Datos",
        use_container_width=True,
        help="Sincronizar nuevamente con Google Sheets",
    ):
        cargar_base_completa(forzar_recarga=True)
        st.rerun()

try:
    datos_sistema = cargar_base_completa()
except Exception as err:
    st.error(
        f"No se pudo conectar con Google Sheets. Verifica tus credenciales en Secrets.\n\nDetalle: {err}"
    )
    st.stop()

MODULOS_MENU = [
    "Dashboard",
    "Matrícula y Alumnos",
    "Finanzas y Balance",
    "Caja y Pagos",
    "Historial y Progresión",
    "Programas y Secciones",
    "Personal y Planilla",
]

if "modulo_activo" not in st.session_state:
    st.session_state["modulo_activo"] = "Dashboard"

modulo_actual = st.radio(
    "Navegación Principal",
    MODULOS_MENU,
    horizontal=True,
    key="modulo_activo",
    label_visibility="collapsed",
)

df_alumnos: pd.DataFrame = datos_sistema["ALUMNOS"]
df_pagos: pd.DataFrame = datos_sistema["PAGOS"]
df_historial: pd.DataFrame = datos_sistema["HISTORIAL_EDUCATIVO"]
df_catalogo: pd.DataFrame = datos_sistema["CATALOGO"]
df_trabajadores: pd.DataFrame = datos_sistema["TRABAJADORES"]
df_laboral: pd.DataFrame = datos_sistema["INFORMACION_LABORAL"]


# ==============================================================================
# MÓDULO 1: DASHBOARD EJECUTIVO
# ==============================================================================
if modulo_actual == "Dashboard":
    activos_df = (
        df_alumnos[df_alumnos["ES_ACTIVO"]].copy()
        if not df_alumnos.empty
        else pd.DataFrame()
    )
    por_iniciar_df = (
        df_alumnos[df_alumnos["ESTADO_NORM"] == "POR INICIAR"].copy()
        if not df_alumnos.empty
        else pd.DataFrame()
    )

    total_ninos_activos = len(activos_df)
    menores_unicos = (
        activos_df["DNI"].replace("", pd.NA).dropna().nunique()
        if not activos_df.empty
        else 0
    )
    if menores_unicos == 0 and total_ninos_activos > 0:
        menores_unicos = activos_df["APELLIDOS_NOMBRES"].nunique()
    total_por_iniciar = len(por_iniciar_df)

    total_secciones = len(df_catalogo)
    secciones_en_curso = (
        int(df_catalogo["ACTIVA_BOOL"].sum()) if not df_catalogo.empty else 0
    )
    secciones_programadas = max(0, total_secciones - secciones_en_curso)

    recaudado_pagos = float(df_pagos["MONTO"].sum()) if not df_pagos.empty else 0.0
    recaudado_alumnos = (
        float(df_alumnos["TOTAL_PAGADO"].sum()) if not df_alumnos.empty else 0.0
    )
    recaudacion_total = max(recaudado_pagos, recaudado_alumnos)

    contratado_activo = (
        float(activos_df["TOTAL_CONTRATADO"].sum()) if not activos_df.empty else 0.0
    )
    pagado_activo = (
        float(activos_df["TOTAL_PAGADO"].sum()) if not activos_df.empty else 0.0
    )
    pct_avance_cobro = (
        int(round((pagado_activo / contratado_activo) * 100))
        if contratado_activo > 0
        else 0
    )

    atrasados_df = (
        activos_df[activos_df["ESTADO_CARTERA"] == "ATRASADO"]
        if not activos_df.empty
        else pd.DataFrame()
    )
    saldo_vencido_total = (
        float(atrasados_df["SALDO_VENCIDO"].sum()) if not atrasados_df.empty else 0.0
    )
    cant_atrasados = len(atrasados_df)

    contratos_vigentes = (
        df_laboral[df_laboral["VIGENTE_BOOL"]]
        if not df_laboral.empty
        else pd.DataFrame()
    )
    planilla_mensual = (
        float(contratos_vigentes["SUELDO_MENSUAL"].sum())
        if not contratos_vigentes.empty
        else 0.0
    )

    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-title">Niños Activos</div>
                <div class="kpi-value">{total_ninos_activos}</div>
                <div class="kpi-sub">{menores_unicos} menores únicos · {total_por_iniciar} por iniciar</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            f"""
            <div class="kpi-card green">
                <div class="kpi-title">Cursos y Secciones</div>
                <div class="kpi-value">{total_secciones}</div>
                <div class="kpi-sub">{secciones_en_curso} en curso · {secciones_programadas} programadas</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f"""
            <div class="kpi-card blue">
                <div class="kpi-title">Recaudación Total</div>
                <div class="kpi-value">{formatear_soles(recaudacion_total)}</div>
                <div class="kpi-sub">{pct_avance_cobro}% del monto contratado activo</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k4:
        clase_k4 = "red" if saldo_vencido_total > 0 else "green"
        st.markdown(
            f"""
            <div class="kpi-card {clase_k4}">
                <div class="kpi-title">Saldo Vencido</div>
                <div class="kpi-value">{formatear_soles(saldo_vencido_total)}</div>
                <div class="kpi-sub">{cant_atrasados} matrícula(s) con retraso</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k5:
        st.markdown(
            f"""
            <div class="kpi-card coral">
                <div class="kpi-title">Planilla Mensual</div>
                <div class="kpi-value">{formatear_soles(planilla_mensual)}</div>
                <div class="kpi-sub">{len(contratos_vigentes)} contrato(s) vigente(s)</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")

    col_prog, col_cart = st.columns([1.45, 1.0])

    with col_prog:
        programas_lista = list(PROGRAMAS_ESTANDAR)
        nombres_registrados = {p[0] for p in programas_lista}

        if not df_catalogo.empty:
            for _, rc in df_catalogo.iterrows():
                p_nom = rc["PROGRAMA_NORM"]
                if p_nom and p_nom not in nombres_registrados and p_nom != "SIN PROGRAMA":
                    programas_lista.append((p_nom, str(rc.get("RANGO_EDAD", ""))))
                    nombres_registrados.add(p_nom)
        if not activos_df.empty:
            for p_nom in activos_df["PROGRAMA_NORM"].unique():
                if p_nom and p_nom not in nombres_registrados and p_nom != "SIN PROGRAMA":
                    programas_lista.append((p_nom, "ETAPA ACTIVA"))
                    nombres_registrados.add(p_nom)

        base_pct = max(1, total_ninos_activos)
        html_filas_prog = ""
        for p_nom, p_edad in programas_lista:
            cant_ninos = (
                len(activos_df[activos_df["PROGRAMA_NORM"] == p_nom])
                if not activos_df.empty
                else 0
            )
            cant_secs = (
                len(df_catalogo[df_catalogo["PROGRAMA_NORM"] == p_nom])
                if not df_catalogo.empty
                else 0
            )
            pct = (
                int(round((cant_ninos / base_pct) * 100))
                if total_ninos_activos > 0
                else 0
            )
            edad_badge = (
                f" · <span class='bar-item-tag'>{p_edad}</span>" if p_edad else ""
            )
            html_filas_prog += f"""
            <div class="bar-item">
                <div class="bar-item-header">
                    <div><span class="bar-item-name">{p_nom}</span>{edad_badge}</div>
                    <div class="bar-item-metric">{cant_ninos} niño(s) · {cant_secs} sección(es) ({pct}%)</div>
                </div>
                <div class="bar-track">
                    <div class="bar-fill-navy" style="width: {min(100, pct)}%;"></div>
                </div>
            </div>
            """

        st.markdown(
            f"""
            <div class="board-panel">
                <div class="board-panel-title">Población por Etapa y Programa</div>
                <div class="board-panel-sub">Distribución de matrículas vigentes y secciones abiertas en catálogo</div>
                {html_filas_prog}
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_cart:
        total_matriculas = len(df_alumnos)
        categorias_cartera = [
            ("AL DÍA", "bar-fill-green"),
            ("MATRICULADO", "bar-fill-navy"),
            ("ADELANTADO", "bar-fill-navy"),
            ("ATRASADO", "bar-fill-red"),
            ("RETIRADO", "bar-fill-gray"),
        ]

        html_filas_cart = ""
        for cat_nombre, fill_css in categorias_cartera:
            cant_cat = (
                len(df_alumnos[df_alumnos["ESTADO_CARTERA"] == cat_nombre])
                if not df_alumnos.empty
                else 0
            )
            pct_cat = (
                int(round((cant_cat / total_matriculas) * 100))
                if total_matriculas > 0
                else 0
            )
            html_filas_cart += f"""
            <div class="bar-item">
                <div class="bar-item-header">
                    <div class="bar-item-name">{cat_nombre}</div>
                    <div class="bar-item-metric">{cant_cat} ({pct_cat}%)</div>
                </div>
                <div class="bar-track">
                    <div class="{fill_css}" style="width: {min(100, pct_cat)}%;"></div>
                </div>
            </div>
            """

        st.markdown(
            f"""
            <div class="board-panel">
                <div class="board-panel-title">Estado de Cartera y Cobranzas</div>
                <div class="board-panel-sub">Clasificación financiera de las matrículas registradas</div>
                {html_filas_cart}
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")

    with st.expander(
        "📋 Ver detalle por programa, alertas de gestión y últimos pagos",
        expanded=False,
    ):
        c_d1, c_d2 = st.columns(2)
        with c_d1:
            st.markdown("**Resumen por Programa y Sección**")
            if not activos_df.empty:
                res_prog = (
                    activos_df.groupby(["PROGRAMA_NORM", "SECCION_NORM"], as_index=False)
                    .agg(
                        Ninos=("ID_MATRICULA", "count"),
                        Pagado=("TOTAL_PAGADO", "sum"),
                        Saldo=("SALDO_PENDIENTE", "sum"),
                    )
                )
                res_prog["Pagado"] = res_prog["Pagado"].apply(formatear_soles)
                res_prog["Saldo"] = res_prog["Saldo"].apply(formatear_soles)
                res_prog.columns = [
                    "Programa",
                    "Sección",
                    "Niños",
                    "Total Pagado",
                    "Por Cobrar",
                ]
                st.dataframe(res_prog, use_container_width=True, hide_index=True)
            else:
                st.info("No hay alumnos activos registrados.")

        with c_d2:
            st.markdown("**Últimos 10 Pagos Registrados**")
            if not df_pagos.empty:
                ult_pagos = df_pagos.tail(10).iloc[::-1].copy()
                ult_pagos["MONTO"] = ult_pagos["MONTO"].apply(formatear_soles)
                st.dataframe(
                    ult_pagos[["FECHA", "ALUMNO", "CONCEPTO", "MONTO"]],
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.info("No hay pagos registrados todavía.")


# ==============================================================================
# MÓDULO 2: MATRÍCULA Y ALUMNOS
# ==============================================================================
elif modulo_actual == "Matrícula y Alumnos":
    st.markdown(
        """
        <div class="guide-box">
            <b>Guía rápida:</b> Consulta el padrón general, registra una nueva matrícula, actualiza datos
            de un menor o importa registros desde un archivo Excel mensual de Explora.
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_padron, tab_ficha, tab_inscribir, tab_editar, tab_importar = st.tabs(
        [
            "📋 Padrón General",
            "🪪 Ficha y Cronograma del Alumno",
            "➕ Nueva Matrícula",
            "✏️ Editar Alumno / Estado",
            "📥 Importar Excel Mensual",
        ]
    )

    with tab_padron:
        f1, f2, f3, f4 = st.columns([2.2, 1.3, 1.1, 1.1])
        texto_busq = f1.text_input(
            "Buscar por niño, DNI, código o apoderado",
            placeholder="Ej. Ayvar, 71394080, MAT-0001...",
        )
        lista_progs = ["TODOS"] + (
            sorted(df_alumnos["PROGRAMA_NORM"].unique().tolist())
            if not df_alumnos.empty
            else [p[0] for p in PROGRAMAS_ESTANDAR]
        )
        filtro_programa = f2.selectbox("Programa", lista_progs)
        filtro_estado = f3.selectbox(
            "Estado Académico", ["TODOS", "ACTIVO", "POR INICIAR", "RETIRADO"]
        )
        filtro_cartera = f4.selectbox(
            "Situación Financiera",
            ["TODOS", "AL DÍA", "MATRICULADO", "ADELANTADO", "ATRASADO", "RETIRADO"],
        )

        df_filtrado = df_alumnos.copy()
        if not df_filtrado.empty:
            if texto_busq.strip():
                q = limpiar_texto_plano(texto_busq)
                cond = (
                    df_filtrado["ID_MATRICULA"]
                    .apply(limpiar_texto_plano)
                    .str.contains(q, na=False)
                    | df_filtrado["DNI"].astype(str).str.contains(q, na=False)
                    | df_filtrado["APELLIDOS_NOMBRES"]
                    .apply(limpiar_texto_plano)
                    .str.contains(q, na=False)
                    | df_filtrado["APODERADO"]
                    .apply(limpiar_texto_plano)
                    .str.contains(q, na=False)
                )
                df_filtrado = df_filtrado[cond]
            if filtro_programa != "TODOS":
                df_filtrado = df_filtrado[
                    df_filtrado["PROGRAMA_NORM"] == filtro_programa
                ]
            if filtro_estado != "TODOS":
                if filtro_estado == "ACTIVO":
                    df_filtrado = df_filtrado[df_filtrado["ES_ACTIVO"]]
                else:
                    df_filtrado = df_filtrado[
                        df_filtrado["ESTADO_NORM"] == filtro_estado
                    ]
            if filtro_cartera != "TODOS":
                df_filtrado = df_filtrado[
                    df_filtrado["ESTADO_CARTERA"] == filtro_cartera
                ]

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Alumnos mostrados", len(df_filtrado))
            m2.metric(
                "Total Contratado",
                formatear_soles(df_filtrado["TOTAL_CONTRATADO"].sum()),
            )
            m3.metric(
                "Total Pagado",
                formatear_soles(df_filtrado["TOTAL_PAGADO"].sum()),
            )
            m4.metric(
                "Saldo Pendiente",
                formatear_soles(df_filtrado["SALDO_PENDIENTE"].sum()),
            )

            tabla_padron = pd.DataFrame(
                {
                    "Código": df_filtrado["ID_MATRICULA"],
                    "DNI": df_filtrado["DNI"],
                    "Apellidos y Nombres": df_filtrado["APELLIDOS_NOMBRES"],
                    "Edad": df_filtrado["EDAD_CALC"],
                    "Apoderado": df_filtrado["APODERADO"],
                    "Celular": df_filtrado["CELULAR"],
                    "Programa": df_filtrado["PROGRAMA_NORM"],
                    "Sección": df_filtrado["SECCION_NORM"],
                    "Estado": df_filtrado["ESTADO_NORM"],
                    "Cuota Pactada": df_filtrado["CUOTA_MENSUAL"].apply(formatear_soles),
                    "Cuotas": df_filtrado.apply(
                        lambda r: formatear_cuota_ratio(
                            r["CUOTAS_CUBIERTAS"], r["NUM_CUOTAS"]
                        ),
                        axis=1,
                    ),
                    "Total Pagado": df_filtrado["TOTAL_PAGADO"].apply(formatear_soles),
                    "Saldo": df_filtrado["SALDO_PENDIENTE"].apply(formatear_soles),
                    "Situación": df_filtrado["ESTADO_CARTERA"],
                }
            )
            st.dataframe(tabla_padron, use_container_width=True, hide_index=True)

            excel_padron = generar_excel_profesional({"PADRON_ALUMNOS": tabla_padron})
            st.download_button(
                "📥 Descargar Padrón Filtrado en Excel (.xlsx)",
                data=excel_padron,
                file_name=f"Padron_Explora_{date.today().strftime('%Y%m%d')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        else:
            st.info("No hay alumnos registrados todavía.")

    with tab_ficha:
        if df_alumnos.empty:
            st.info("No hay alumnos registrados.")
        else:
            mapa_ficha = {
                f"{r['ID_MATRICULA']} — {r['APELLIDOS_NOMBRES']} ({r['PROGRAMA_NORM']})": idx
                for idx, r in df_alumnos.iterrows()
            }
            sel_f = st.selectbox(
                "Selecciona un alumno para ver su ficha completa",
                list(mapa_ficha.keys()),
            )
            al_f = df_alumnos.loc[mapa_ficha[sel_f]]

            fc1, fc2 = st.columns([1.1, 1.4])
            with fc1:
                st.markdown(
                    f"""
                    <div class="section-card">
                        <b>🪪 FICHA DE MATRÍCULA: {al_f['ID_MATRICULA']}</b><br><br>
                        <b>Menor:</b> {al_f['APELLIDOS_NOMBRES']}<br>
                        <b>DNI:</b> {al_f['DNI'] or 'No registrado'} &nbsp;|&nbsp; <b>Edad:</b> {al_f['EDAD_CALC']}<br>
                        <b>Nacimiento:</b> {al_f['FECHA_NACIMIENTO'] or 'No registrado'}<br>
                        <b>Apoderado:</b> {al_f['APODERADO']}<br>
                        <b>Celular:</b> {al_f['CELULAR'] or 'No registrado'}<br>
                        <b>Programa:</b> {al_f['PROGRAMA_NORM']} (Sección {al_f['SECCION_NORM']})<br>
                        <b>Modalidad:</b> {al_f['MODALIDAD']} &nbsp;|&nbsp; <b>Inicio:</b> {al_f['FECHA_INICIO']}<br>
                        <b>Estado Académico:</b> {al_f['ESTADO_NORM']} &nbsp;|&nbsp; <b>Situación Pago:</b> {al_f['ESTADO_CARTERA']}<br>
                        <b>Plan Económico:</b> {al_f['NUM_CUOTAS']} cuota(s) de {formatear_soles(al_f['CUOTA_MENSUAL'])}<br>
                        <b>Observación:</b> {al_f['OBSERVACION'] or 'Ninguna'}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            with fc2:
                st.markdown("**📅 Cronograma Detallado de Cuotas**")
                cronograma_df = construir_cronograma_alumno(al_f)
                st.dataframe(cronograma_df, use_container_width=True, hide_index=True)

    with tab_inscribir:
        st.subheader("Registrar Nueva Matrícula")
        with st.form("form_alta_alumno", clear_on_submit=True):
            c1, c2, c3 = st.columns([1.2, 2.2, 1.2])
            dni_nuevo = c1.text_input("DNI del Menor", max_chars=12)
            nombre_nuevo = c2.text_input("Apellidos y Nombres del Menor *")
            fnac_nuevo = c3.date_input(
                "Fecha de Nacimiento",
                value=date(2023, 6, 1),
                min_value=date(2016, 1, 1),
                max_value=date.today(),
            )

            c4, c5, c6 = st.columns([2, 1.2, 1.5])
            apod_nuevo = c4.text_input("Nombre Completo del Apoderado *")
            cel_nuevo = c5.text_input("Celular / WhatsApp")
            progs_catalogo = (
                sorted(df_catalogo["PROGRAMA_NORM"].unique().tolist())
                if not df_catalogo.empty
                else [p[0] for p in PROGRAMAS_ESTANDAR]
            )
            prog_nuevo = c6.selectbox("Programa Educativo *", progs_catalogo)

            c7, c8, c9, c10 = st.columns(4)
            sec_nueva = c7.text_input("Sección / Grupo", value="A1")
            mod_nueva = c8.selectbox(
                "Modalidad",
                ["DIARIO", "INTERDIARIO", "2 VECES POR SEMANA", "TALLER"],
            )
            fini_nueva = c9.date_input("Fecha de Inicio", value=date.today())
            est_nuevo = c10.selectbox("Estado Inicial", ["ACTIVO", "POR INICIAR"])

            c11, c12, c13, c14 = st.columns(4)
            cuota_nueva = c11.number_input(
                "Cuota Mensual Pactada (S/)",
                min_value=0.0,
                value=400.0,
                step=10.0,
                format="%.2f",
            )
            ncuotas_nueva = c12.number_input(
                "N° de Cuotas del Plan",
                min_value=1,
                max_value=24,
                value=9,
                step=1,
            )
            mat_nueva = c13.number_input(
                "Pago Inicial / Matrícula (S/)",
                min_value=0.0,
                value=0.0,
                step=10.0,
                format="%.2f",
            )
            metodo_ini = c14.selectbox(
                "Método Pago Inicial",
                ["DIGITAL (YAPE/PLIN/TRANSF.)", "EFECTIVO", "TARJETA"],
            )

            obs_nueva = st.text_input(
                "Observaciones importantes (contactos autorizados, alergias, promoción)"
            )
            guardar_mat = st.form_submit_button("✅ Guardar Matrícula", type="primary")

            if guardar_mat:
                if not nombre_nuevo.strip() or not apod_nuevo.strip():
                    st.warning("Completa al menos los nombres del menor y del apoderado.")
                else:
                    correlativo = len(df_alumnos) + 1
                    cod_generado = f"MAT-{correlativo:04d}"
                    prog_limpio = normalizar_nombre_programa(prog_nuevo)
                    sec_limpia = sec_nueva.strip().upper() or "A1"

                    fila_alumno = {
                        "ID_MATRICULA": cod_generado,
                        "DNI": dni_nuevo.strip(),
                        "APELLIDOS_NOMBRES": nombre_nuevo.strip().upper(),
                        "FECHA_NACIMIENTO": fnac_nuevo.strftime("%d/%m/%Y"),
                        "APODERADO": apod_nuevo.strip().upper(),
                        "CELULAR": cel_nuevo.strip(),
                        "PROGRAMA": prog_limpio,
                        "SECCION": sec_limpia,
                        "MODALIDAD": mod_nueva,
                        "FECHA_INICIO": fini_nueva.strftime("%d/%m/%Y"),
                        "ESTADO": est_nuevo,
                        "MATRICULA_PAGADA": round(mat_nueva, 2),
                        "CUOTA_MENSUAL": round(cuota_nueva, 2),
                        "NUM_CUOTAS": int(ncuotas_nueva),
                        "TOTAL_PAGADO": round(mat_nueva, 2),
                        "OBSERVACION": obs_nueva.strip(),
                    }
                    insertar_registro_en_sheets("ALUMNOS", fila_alumno)

                    insertar_registro_en_sheets(
                        "HISTORIAL_EDUCATIVO",
                        {
                            "ID_HISTORIAL": f"HIS-{len(df_historial)+1:04d}",
                            "DNI": dni_nuevo.strip(),
                            "ALUMNO": nombre_nuevo.strip().upper(),
                            "PROGRAMA": prog_limpio,
                            "SECCION": sec_limpia,
                            "PERIODO": fini_nueva.strftime("%Y-%m"),
                            "ESTADO": est_nuevo,
                            "OBSERVACION": f"Matrícula inicial ({cod_generado})",
                        },
                    )

                    if mat_nueva > 0:
                        insertar_registro_en_sheets(
                            "PAGOS",
                            {
                                "ID_PAGO": f"PAG-{len(df_pagos)+1:05d}",
                                "FECHA": date.today().strftime("%d/%m/%Y"),
                                "ID_MATRICULA": cod_generado,
                                "DNI": dni_nuevo.strip(),
                                "ALUMNO": nombre_nuevo.strip().upper(),
                                "PROGRAMA": prog_limpio,
                                "CONCEPTO": "MATRÍCULA / INICIAL",
                                "MONTO": round(mat_nueva, 2),
                                "DESCUENTO": 0.0,
                                "METODO_PAGO": metodo_ini,
                                "OBSERVACION": obs_nueva.strip() or "Pago al matricular",
                            },
                        )

                    st.success(
                        f"¡Matrícula registrada! Código asignado: **{cod_generado}** ({nombre_nuevo.strip().upper()})."
                    )
                    st.rerun()

    with tab_editar:
        st.subheader("Modificar Ficha del Alumno o Cambiar Estado")
        if df_alumnos.empty:
            st.info("No hay alumnos para editar.")
        else:
            opciones_ed = {
                f"{r['ID_MATRICULA']} — {r['APELLIDOS_NOMBRES']} ({r['PROGRAMA_NORM']} - {r['ESTADO_NORM']})": idx
                for idx, r in df_alumnos.iterrows()
            }
            sel_ed = st.selectbox(
                "Selecciona el alumno a modificar", list(opciones_ed.keys())
            )
            idx_ed = opciones_ed[sel_ed]
            reg_actual = df_alumnos.loc[idx_ed]

            with st.form("form_editar_alumno"):
                e1, e2, e3 = st.columns([1.2, 2.2, 1.3])
                ed_dni = e1.text_input("DNI", value=str(reg_actual["DNI"]))
                ed_nom = e2.text_input(
                    "Apellidos y Nombres", value=str(reg_actual["APELLIDOS_NOMBRES"])
                )
                ed_fnac = e3.text_input(
                    "Fecha Nacimiento (DD/MM/AAAA)",
                    value=str(reg_actual["FECHA_NACIMIENTO"]),
                )

                e4, e5, e6 = st.columns([2, 1.3, 1.5])
                ed_apod = e4.text_input("Apoderado", value=str(reg_actual["APODERADO"]))
                ed_cel = e5.text_input("Celular", value=str(reg_actual["CELULAR"]))
                lista_progs_ed = sorted(
                    list(
                        {p[0] for p in PROGRAMAS_ESTANDAR}
                        | {reg_actual["PROGRAMA_NORM"]}
                    )
                )
                ed_prog = e6.selectbox(
                    "Programa",
                    lista_progs_ed,
                    index=lista_progs_ed.index(reg_actual["PROGRAMA_NORM"]),
                )

                e7, e8, e9 = st.columns(3)
                ed_sec = e7.text_input("Sección", value=str(reg_actual["SECCION_NORM"]))
                estados_opciones = ["ACTIVO", "POR INICIAR", "RETIRADO"]
                est_act_val = (
                    reg_actual["ESTADO_NORM"]
                    if reg_actual["ESTADO_NORM"] in estados_opciones
                    else "ACTIVO"
                )
                ed_est = e8.selectbox(
                    "Estado Académico",
                    estados_opciones,
                    index=estados_opciones.index(est_act_val),
                )
                ed_mod = e9.text_input("Modalidad", value=str(reg_actual["MODALIDAD"]))

                e10, e11, e12 = st.columns(3)
                ed_cuota = e10.number_input(
                    "Cuota Mensual Pactada (S/)",
                    min_value=0.0,
                    value=float(reg_actual["CUOTA_MENSUAL"]),
                    step=10.0,
                    format="%.2f",
                )
                ed_ncuotas = e11.number_input(
                    "Cantidad de Cuotas",
                    min_value=1,
                    max_value=24,
                    value=int(reg_actual["NUM_CUOTAS"]),
                    step=1,
                )
                ed_pagado = e12.number_input(
                    "Total Pagado Acumulado (S/)",
                    min_value=0.0,
                    value=float(reg_actual["TOTAL_PAGADO"]),
                    step=10.0,
                    format="%.2f",
                )

                ed_obs = st.text_input(
                    "Observación", value=str(reg_actual["OBSERVACION"])
                )
                if st.form_submit_button("💾 Guardar Cambios del Alumno", type="primary"):
                    df_mod = df_alumnos.copy()
                    df_mod.loc[idx_ed, "DNI"] = ed_dni.strip()
                    df_mod.loc[idx_ed, "APELLIDOS_NOMBRES"] = ed_nom.strip().upper()
                    df_mod.loc[idx_ed, "FECHA_NACIMIENTO"] = ed_fnac.strip()
                    df_mod.loc[idx_ed, "APODERADO"] = ed_apod.strip().upper()
                    df_mod.loc[idx_ed, "CELULAR"] = ed_cel.strip()
                    df_mod.loc[idx_ed, "PROGRAMA"] = normalizar_nombre_programa(ed_prog)
                    df_mod.loc[idx_ed, "SECCION"] = ed_sec.strip().upper()
                    df_mod.loc[idx_ed, "ESTADO"] = ed_est
                    df_mod.loc[idx_ed, "MODALIDAD"] = ed_mod.strip().upper()
                    df_mod.loc[idx_ed, "CUOTA_MENSUAL"] = round(ed_cuota, 2)
                    df_mod.loc[idx_ed, "NUM_CUOTAS"] = int(ed_ncuotas)
                    df_mod.loc[idx_ed, "TOTAL_PAGADO"] = round(ed_pagado, 2)
                    df_mod.loc[idx_ed, "OBSERVACION"] = ed_obs.strip()

                    guardar_pestana_en_sheets("ALUMNOS", df_mod)
                    st.success("Ficha del alumno actualizada correctamente.")
                    st.rerun()

    with tab_importar:
        st.subheader("Importar desde Excel Mensual de Explora")
        st.write(
            "Convierte automáticamente las hojas mensuales con columnas **ENERO a DICIEMBRE** "
            "(como `GRUPO A_PRE INICIAL.xlsx`) al esquema estandarizado del sistema."
        )
        archivo_xls = st.file_uploader(
            "Sube el archivo Excel (.xlsx)", type=["xlsx", "xls"]
        )
        ic1, ic2, ic3 = st.columns(3)
        imp_prog = ic1.selectbox(
            "Programa destino", [p[0] for p in PROGRAMAS_ESTANDAR], index=4
        )
        imp_sec = ic2.text_input("Sección destino", value="A1")
        imp_cuota = ic3.number_input(
            "Cuota mensual estándar (S/)", min_value=0.0, value=400.0, step=10.0
        )

        if archivo_xls is not None:
            try:
                df_imp_a, df_imp_p = importar_excel_mensual_explora(
                    archivo_xls.getvalue(), imp_prog, imp_sec, imp_cuota
                )
                st.success(
                    f"Vista previa lista: **{len(df_imp_a)} alumnos** y **{len(df_imp_p)} pagos** detectados."
                )
                st.dataframe(df_imp_a, use_container_width=True, hide_index=True)

                if st.button(
                    "🚀 Incorporar estos registros a Google Sheets", type="primary"
                ):
                    df_comb_a = pd.concat([df_alumnos, df_imp_a], ignore_index=True)
                    df_comb_p = pd.concat([df_pagos, df_imp_p], ignore_index=True)
                    guardar_pestana_en_sheets("ALUMNOS", df_comb_a)
                    guardar_pestana_en_sheets("PAGOS", df_comb_p)
                    st.success("¡Importación completada sin errores!")
                    st.rerun()
            except Exception as ex:
                st.error(f"No se pudo procesar el archivo Excel: {ex}")


# ==============================================================================
# MÓDULO 3: FINANZAS Y BALANCE
# ==============================================================================
elif modulo_actual == "Finanzas y Balance":
    st.markdown(
        """
        <div class="guide-box">
            <b>Balance Económico y Cobranzas:</b> Revisa el total recaudado, los saldos pendientes por programa,
            el flujo mensual de ingresos y envía recordatorios amables por WhatsApp a los apoderados.
        </div>
        """,
        unsafe_allow_html=True,
    )

    ingresos_totales = max(
        float(df_pagos["MONTO"].sum()) if not df_pagos.empty else 0.0,
        float(df_alumnos["TOTAL_PAGADO"].sum()) if not df_alumnos.empty else 0.0,
    )
    saldo_por_cobrar = (
        float(df_alumnos[df_alumnos["ES_ACTIVO"]]["SALDO_PENDIENTE"].sum())
        if not df_alumnos.empty
        else 0.0
    )
    egreso_planilla = (
        float(df_laboral[df_laboral["VIGENTE_BOOL"]]["SUELDO_MENSUAL"].sum())
        if not df_laboral.empty
        else 0.0
    )
    resultado_neto = ingresos_totales - egreso_planilla

    b1, b2, b3, b4 = st.columns(4)
    with b1:
        st.markdown(
            f"""<div class="kpi-card green">
                <div class="kpi-title">Ingresos Recaudados</div>
                <div class="kpi-value">{formatear_soles(ingresos_totales)}</div>
                <div class="kpi-sub">{len(df_pagos)} movimiento(s) en caja</div>
            </div>""",
            unsafe_allow_html=True,
        )
    with b2:
        st.markdown(
            f"""<div class="kpi-card blue">
                <div class="kpi-title">Por Cobrar (Alumnos Activos)</div>
                <div class="kpi-value">{formatear_soles(saldo_por_cobrar)}</div>
                <div class="kpi-sub">Cuotas pendientes del periodo</div>
            </div>""",
            unsafe_allow_html=True,
        )
    with b3:
        st.markdown(
            f"""<div class="kpi-card coral">
                <div class="kpi-title">Planilla Mensual</div>
                <div class="kpi-value">{formatear_soles(egreso_planilla)}</div>
                <div class="kpi-sub">Sueldos vigentes del personal</div>
            </div>""",
            unsafe_allow_html=True,
        )
    with b4:
        st.markdown(
            f"""<div class="kpi-card">
                <div class="kpi-title">Balance Operativo</div>
                <div class="kpi-value">{formatear_soles(resultado_neto)}</div>
                <div class="kpi-sub">Ingresos acumulados menos planilla</div>
            </div>""",
            unsafe_allow_html=True,
        )

    st.write("")
    col_fin1, col_fin2 = st.columns([1.4, 1])

    with col_fin1:
        st.subheader("Ingresos y Saldos por Programa")
        if not df_alumnos.empty:
            act_fin = df_alumnos[df_alumnos["ES_ACTIVO"]]
            if not act_fin.empty:
                tabla_fin_prog = (
                    act_fin.groupby("PROGRAMA_NORM", as_index=False)
                    .agg(
                        Ninos=("ID_MATRICULA", "count"),
                        Contratado=("TOTAL_CONTRATADO", "sum"),
                        Recaudado=("TOTAL_PAGADO", "sum"),
                        Pendiente=("SALDO_PENDIENTE", "sum"),
                    )
                )
                tabla_fin_prog["Avance"] = tabla_fin_prog.apply(
                    lambda r: f"{int(round((r['Recaudado']/r['Contratado'])*100))}%"
                    if r["Contratado"] > 0
                    else "100%",
                    axis=1,
                )
                tabla_fin_prog["Contratado"] = tabla_fin_prog["Contratado"].apply(
                    formatear_soles
                )
                tabla_fin_prog["Recaudado"] = tabla_fin_prog["Recaudado"].apply(
                    formatear_soles
                )
                tabla_fin_prog["Pendiente"] = tabla_fin_prog["Pendiente"].apply(
                    formatear_soles
                )
                tabla_fin_prog.columns = [
                    "Programa",
                    "Niños",
                    "Contratado",
                    "Recaudado",
                    "Por Cobrar",
                    "% Cobro",
                ]
                st.dataframe(tabla_fin_prog, use_container_width=True, hide_index=True)

    with col_fin2:
        st.subheader("Recaudación por Método de Pago")
        if not df_pagos.empty:
            res_met = (
                df_pagos.groupby("METODO_PAGO", as_index=False)
                .agg(Operaciones=("ID_PAGO", "count"), Total=("MONTO", "sum"))
            )
            res_met["Total"] = res_met["Total"].apply(formatear_soles)
            res_met.columns = ["Método", "N° Pagos", "Total Recaudado"]
            st.dataframe(res_met, use_container_width=True, hide_index=True)
        else:
            st.info("Sin registros de métodos de pago aún.")

    st.divider()
    st.subheader("📲 Seguimiento de Saldos Pendientes y Recordatorio WhatsApp")
    if not df_alumnos.empty:
        con_saldo = df_alumnos[
            (df_alumnos["ES_ACTIVO"]) & (df_alumnos["SALDO_PENDIENTE"] > 0)
        ].copy()
        if not con_saldo.empty:
            vista_cob = pd.DataFrame(
                {
                    "Código": con_saldo["ID_MATRICULA"],
                    "Niño(a)": con_saldo["APELLIDOS_NOMBRES"],
                    "Apoderado": con_saldo["APODERADO"],
                    "Celular": con_saldo["CELULAR"],
                    "Programa": con_saldo["PROGRAMA_NORM"],
                    "Cuotas": con_saldo.apply(
                        lambda r: formatear_cuota_ratio(
                            r["CUOTAS_CUBIERTAS"], r["NUM_CUOTAS"]
                        ),
                        axis=1,
                    ),
                    "Saldo Pendiente": con_saldo["SALDO_PENDIENTE"].apply(
                        formatear_soles
                    ),
                    "Estado": con_saldo["ESTADO_CARTERA"],
                }
            )
            st.dataframe(vista_cob, use_container_width=True, hide_index=True)

            sel_rec = st.selectbox(
                "Generar mensaje de recordatorio amable para:",
                con_saldo["APELLIDOS_NOMBRES"].tolist(),
            )
            fila_rec = con_saldo[con_saldo["APELLIDOS_NOMBRES"] == sel_rec].iloc[0]
            mensaje_wa = (
                f"Estimado(a) {fila_rec['APODERADO']}, le saludamos de *Explora* 🧸. "
                f"Le recordamos que la cuenta del menor *{fila_rec['APELLIDOS_NOMBRES']}* "
                f"({fila_rec['PROGRAMA_NORM']}) presenta {formatear_cuota_ratio(fila_rec['CUOTAS_CUBIERTAS'], fila_rec['NUM_CUOTAS'])} "
                f"cuotas cubiertas y un saldo pendiente de *{formatear_soles(fila_rec['SALDO_PENDIENTE'])}* "
                f"(cuota mensual: {formatear_soles(fila_rec['CUOTA_MENSUAL'])}). "
                f"¡Muchas gracias por su confianza!"
            )
            st.text_area(
                "Mensaje listo para copiar y enviar por WhatsApp:",
                mensaje_wa,
                height=95,
            )
        else:
            st.success(
                "Todos los alumnos activos se encuentran al día sin saldos pendientes."
            )


# ==============================================================================
# MÓDULO 4: CAJA Y PAGOS
# ==============================================================================
elif modulo_actual == "Caja y Pagos":
    st.markdown(
        """
        <div class="guide-box">
            <b>¿Cómo registrar un pago?</b> 1) Selecciona al menor en la lista.
            2) Revisa sus 4 tarjetas de resumen financiero.
            3) Completa el monto pagado y presiona <b>Registrar Pago en Caja</b>.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("Nuevo Registro de Pago o Abono")
    st.caption(
        "Registra ingresos por matrícula, mensualidades o adelantos vinculados al menor"
    )

    if df_alumnos.empty:
        st.info(
            "No hay alumnos matriculados todavía. Registra primero un alumno en 'Matrícula y Alumnos'."
        )
    else:
        opciones_caja: Dict[str, int] = {}
        for idx, r in df_alumnos.iterrows():
            cod_mostrar = r["DNI"] if str(r["DNI"]).strip() else r["ID_MATRICULA"]
            etiqueta = (
                f"{cod_mostrar} - {r['APELLIDOS_NOMBRES']} | "
                f"{r['PROGRAMA_NORM']} ({r['SECCION_NORM']}) — Apod: {r['APODERADO']}"
            )
            opciones_caja[etiqueta] = idx

        seleccion_caja = st.selectbox(
            "Selecciona el Menor (DNI / Código - Apellidos y Nombres | Programa — Apoderado)",
            list(opciones_caja.keys()),
        )
        idx_sel = opciones_caja[seleccion_caja]
        alumno_sel = df_alumnos.loc[idx_sel]

        cuota_pactada = float(alumno_sel["CUOTA_MENSUAL"])
        num_cuotas = int(alumno_sel["NUM_CUOTAS"])
        total_contrato = float(alumno_sel["TOTAL_CONTRATADO"])
        total_pagado = float(alumno_sel["TOTAL_PAGADO"])
        saldo_pendiente = float(alumno_sel["SALDO_PENDIENTE"])
        saldo_vencido = float(alumno_sel["SALDO_VENCIDO"])
        cuotas_cubiertas = float(alumno_sel["CUOTAS_CUBIERTAS"])
        estado_fin = str(alumno_sel["ESTADO_CARTERA"])

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-title">Cuota Pactada</div>
                    <div class="kpi-value">{formatear_soles(cuota_pactada)}</div>
                    <div class="kpi-sub">Plan de {num_cuotas} cuota(s) · Total {formatear_soles(total_contrato)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with c2:
            st.markdown(
                f"""
                <div class="kpi-card blue">
                    <div class="kpi-title">Cuotas Cubiertas</div>
                    <div class="kpi-value">{formatear_cuota_ratio(cuotas_cubiertas, num_cuotas)}</div>
                    <div class="kpi-sub">Pagado acumulado: {formatear_soles(total_pagado)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with c3:
            clase_c3 = "red" if saldo_vencido > 0 else "green"
            st.markdown(
                f"""
                <div class="kpi-card {clase_c3}">
                    <div class="kpi-title">Saldo Vencido</div>
                    <div class="kpi-value">{formatear_soles(saldo_vencido)}</div>
                    <div class="kpi-sub">Por completar del plan: {formatear_soles(saldo_pendiente)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with c4:
            clase_c4 = "red" if estado_fin == "ATRASADO" else "coral"
            st.markdown(
                f"""
                <div class="kpi-card {clase_c4}">
                    <div class="kpi-title">Estado Financiero</div>
                    <div class="kpi-value">{estado_fin}</div>
                    <div class="kpi-sub">{alumno_sel['PROGRAMA_NORM']} ({alumno_sel['SECCION_NORM']})</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.write("")
        monto_por_defecto = (
            min(cuota_pactada, saldo_pendiente)
            if saldo_pendiente > 0
            else cuota_pactada
        )

        with st.form("form_caja_abono", clear_on_submit=True):
            p1, p2, p3, p4 = st.columns([1.1, 1.4, 1.1, 1.0])
            fecha_abono = p1.date_input("Fecha del Pago", value=date.today())
            metodo_abono = p2.selectbox(
                "Método de Pago",
                [
                    "DIGITAL (YAPE/PLIN/TRANSF.)",
                    "EFECTIVO",
                    "TARJETA",
                    "DEPÓSITO BANCARIO",
                ],
            )
            monto_abono = p3.number_input(
                "Monto Efectivo Pagado (S/)",
                min_value=0.0,
                value=float(monto_por_defecto),
                step=10.0,
                format="%.2f",
            )
            descuento_abono = p4.number_input(
                "Descuento Otorgado (S/)",
                min_value=0.0,
                value=0.0,
                step=5.0,
                format="%.2f",
            )

            concepto_abono = st.text_input(
                "Concepto / Observación (ej. MATRÍCULA, MENSUALIDAD ENERO, ADELANTO)",
                placeholder="Ej. MENSUALIDAD DICIEMBRE",
            )

            confirmar_pago = st.form_submit_button(
                "💳 Registrar Pago en Caja", type="primary"
            )

            if confirmar_pago:
                if monto_abono <= 0 and descuento_abono <= 0:
                    st.warning("Ingresa un monto pagado mayor a S/ 0.00.")
                else:
                    nuevo_correlativo = len(df_pagos) + 1
                    id_pago_nuevo = f"PAG-{nuevo_correlativo:05d}"
                    concepto_final = (
                        concepto_abono.strip().upper() or "MENSUALIDAD"
                    )

                    registro_pago = {
                        "ID_PAGO": id_pago_nuevo,
                        "FECHA": fecha_abono.strftime("%d/%m/%Y"),
                        "ID_MATRICULA": alumno_sel["ID_MATRICULA"],
                        "DNI": alumno_sel["DNI"],
                        "ALUMNO": alumno_sel["APELLIDOS_NOMBRES"],
                        "PROGRAMA": alumno_sel["PROGRAMA_NORM"],
                        "CONCEPTO": concepto_final,
                        "MONTO": round(monto_abono, 2),
                        "DESCUENTO": round(descuento_abono, 2),
                        "METODO_PAGO": metodo_abono,
                        "OBSERVACION": concepto_final,
                    }
                    insertar_registro_en_sheets("PAGOS", registro_pago)

                    df_al_upd = df_alumnos.copy()
                    nuevo_acumulado = round(
                        total_pagado + monto_abono + descuento_abono, 2
                    )
                    df_al_upd.loc[idx_sel, "TOTAL_PAGADO"] = nuevo_acumulado
                    guardar_pestana_en_sheets("ALUMNOS", df_al_upd)

                    st.session_state["ultimo_recibo"] = {
                        "id_pago": id_pago_nuevo,
                        "fecha": fecha_abono.strftime("%d/%m/%Y"),
                        "alumno": alumno_sel["APELLIDOS_NOMBRES"],
                        "dni": alumno_sel["DNI"],
                        "apoderado": alumno_sel["APODERADO"],
                        "programa": f"{alumno_sel['PROGRAMA_NORM']} ({alumno_sel['SECCION_NORM']})",
                        "concepto": concepto_final,
                        "metodo": metodo_abono,
                        "monto": formatear_soles(monto_abono),
                        "descuento": formatear_soles(descuento_abono),
                        "saldo_restante": formatear_soles(
                            max(0.0, total_contrato - nuevo_acumulado)
                        ),
                    }
                    st.success(
                        f"✅ Pago **{id_pago_nuevo}** registrado correctamente por **{formatear_soles(monto_abono)}**."
                    )
                    st.rerun()

        if "ultimo_recibo" in st.session_state:
            rec = st.session_state["ultimo_recibo"]
            st.markdown(
                f"""
                <div class="receipt-box">
                    <b>🧾 COMPROBANTE DE INGRESO N° {rec['id_pago']}</b> &nbsp;|&nbsp; Fecha: {rec['fecha']}<br>
                    <b>Alumno(a):</b> {rec['alumno']} (DNI: {rec['dni'] or 'S/N'}) &nbsp;|&nbsp; <b>Programa:</b> {rec['programa']}<br>
                    <b>Apoderado:</b> {rec['apoderado']}<br>
                    <b>Concepto:</b> {rec['concepto']} &nbsp;|&nbsp; <b>Método:</b> {rec['metodo']}<br>
                    <b>Monto Pagado:</b> {rec['monto']} &nbsp;|&nbsp; <b>Descuento:</b> {rec['descuento']} &nbsp;|&nbsp; <b>Saldo Pendiente:</b> {rec['saldo_restante']}
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.divider()
        t_crono, t_hist_alumno, t_hist_general = st.tabs(
            [
                "📅 Cronograma de Cuotas del Menor",
                f"📌 Pagos de {alumno_sel['APELLIDOS_NOMBRES']}",
                "📚 Todos los Movimientos de Caja",
            ]
        )

        with t_crono:
            crono_caja = construir_cronograma_alumno(alumno_sel)
            st.dataframe(crono_caja, use_container_width=True, hide_index=True)

        with t_hist_alumno:
            if not df_pagos.empty:
                pagos_menor = df_pagos[
                    (df_pagos["ID_MATRICULA"] == alumno_sel["ID_MATRICULA"])
                    | (
                        (df_pagos["DNI"] != "")
                        & (df_pagos["DNI"] == alumno_sel["DNI"])
                    )
                ].copy()
                if not pagos_menor.empty:
                    pagos_menor["MONTO"] = pagos_menor["MONTO"].apply(formatear_soles)
                    pagos_menor["DESCUENTO"] = pagos_menor["DESCUENTO"].apply(
                        formatear_soles
                    )
                    st.dataframe(
                        pagos_menor[
                            [
                                "ID_PAGO",
                                "FECHA",
                                "CONCEPTO",
                                "MONTO",
                                "DESCUENTO",
                                "METODO_PAGO",
                            ]
                        ],
                        use_container_width=True,
                        hide_index=True,
                    )
                else:
                    st.info(
                        "Este menor aún no tiene pagos individuales detallados en la hoja PAGOS."
                    )
            else:
                st.info("Aún no hay movimientos registrados.")

        with t_hist_general:
            if not df_pagos.empty:
                caja_vista = df_pagos.iloc[::-1].copy()
                caja_vista["MONTO"] = caja_vista["MONTO"].apply(formatear_soles)
                caja_vista["DESCUENTO"] = caja_vista["DESCUENTO"].apply(formatear_soles)
                st.dataframe(
                    caja_vista[
                        [
                            "ID_PAGO",
                            "FECHA",
                            "DNI",
                            "ALUMNO",
                            "PROGRAMA",
                            "CONCEPTO",
                            "MONTO",
                            "METODO_PAGO",
                        ]
                    ],
                    use_container_width=True,
                    hide_index=True,
                )
                excel_caja = generar_excel_profesional({"CAJA_PAGOS": caja_vista})
                st.download_button(
                    "📥 Exportar Caja a Excel (.xlsx)",
                    data=excel_caja,
                    file_name=f"Reporte_Caja_Explora_{date.today().strftime('%Y%m%d')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )


# ==============================================================================
# MÓDULO 5: HISTORIAL Y PROGRESIÓN
# ==============================================================================
elif modulo_actual == "Historial y Progresión":
    st.markdown(
        """
        <div class="guide-box">
            <b>Trazabilidad Académica:</b> Consulta el recorrido histórico de cada menor por las etapas de Explora
            y registra promociones individuales o grupales de nivel.
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_tray, tab_prom_ind, tab_prom_mas = st.tabs(
        [
            "🗂️ Historial Educativo",
            "🎓 Promoción Individual",
            "🚀 Promoción Grupal por Sección",
        ]
    )

    with tab_tray:
        busq_hist = st.text_input(
            "Buscar en historial por DNI o apellidos del niño(a)",
            placeholder="Ej. Ayvar, Medina, 71394080...",
        )
        if not df_historial.empty:
            vista_h = df_historial.copy()
            if busq_hist.strip():
                q = limpiar_texto_plano(busq_hist)
                vista_h = vista_h[
                    vista_h["DNI"].astype(str).str.contains(q, na=False)
                    | vista_h["ALUMNO"]
                    .apply(limpiar_texto_plano)
                    .str.contains(q, na=False)
                ]
            st.dataframe(vista_h, use_container_width=True, hide_index=True)
        else:
            st.info(
                "No hay registros en HISTORIAL_EDUCATIVO todavía. Se generan automáticamente al matricular o promover alumnos."
            )

    with tab_prom_ind:
        st.subheader("Registrar Ascenso o Cambio de Programa")
        if df_alumnos.empty:
            st.info("No hay alumnos activos para promover.")
        else:
            activos_prom = df_alumnos[df_alumnos["ES_ACTIVO"]]
            if activos_prom.empty:
                st.info("No hay alumnos activos actualmente.")
            else:
                mapa_prom = {
                    f"{r['ID_MATRICULA']} — {r['APELLIDOS_NOMBRES']} (Actual: {r['PROGRAMA_NORM']} - {r['SECCION_NORM']})": idx
                    for idx, r in activos_prom.iterrows()
                }
                sel_prom = st.selectbox("Alumno a promover", list(mapa_prom.keys()))
                idx_p = mapa_prom[sel_prom]
                al_p = df_alumnos.loc[idx_p]

                with st.form("form_promocion_ind"):
                    pr1, pr2, pr3, pr4 = st.columns(4)
                    nuevo_prog = pr1.selectbox(
                        "Nuevo Programa", [p[0] for p in PROGRAMAS_ESTANDAR]
                    )
                    nueva_sec = pr2.text_input("Nueva Sección", value="A1")
                    nuevo_per = pr3.text_input(
                        "Periodo", value=date.today().strftime("%Y-%m")
                    )
                    nueva_cuota_p = pr4.number_input(
                        "Nueva Cuota Mensual (S/)",
                        min_value=0.0,
                        value=float(al_p["CUOTA_MENSUAL"]),
                        step=10.0,
                    )
                    obs_prom = st.text_input(
                        "Observación de progresión",
                        value="Promoción de etapa por edad y desarrollo",
                    )

                    if st.form_submit_button("🎓 Confirmar Progresión", type="primary"):
                        prog_dest = normalizar_nombre_programa(nuevo_prog)
                        sec_dest = nueva_sec.strip().upper() or "A1"

                        df_al_prom = df_alumnos.copy()
                        df_al_prom.loc[idx_p, "PROGRAMA"] = prog_dest
                        df_al_prom.loc[idx_p, "SECCION"] = sec_dest
                        df_al_prom.loc[idx_p, "CUOTA_MENSUAL"] = round(
                            nueva_cuota_p, 2
                        )
                        guardar_pestana_en_sheets("ALUMNOS", df_al_prom)

                        insertar_registro_en_sheets(
                            "HISTORIAL_EDUCATIVO",
                            {
                                "ID_HISTORIAL": f"HIS-{len(df_historial)+1:04d}",
                                "DNI": al_p["DNI"],
                                "ALUMNO": al_p["APELLIDOS_NOMBRES"],
                                "PROGRAMA": prog_dest,
                                "SECCION": sec_dest,
                                "PERIODO": nuevo_per.strip(),
                                "ESTADO": "PROMOVIDO",
                                "OBSERVACION": obs_prom.strip(),
                            },
                        )
                        st.success(
                            f"{al_p['APELLIDOS_NOMBRES']} promovido(a) a **{prog_dest} ({sec_dest})**."
                        )
                        st.rerun()

    with tab_prom_mas:
        st.subheader("Promover Grupo Completo de una Etapa a la Siguiente")
        if df_alumnos.empty:
            st.info("No hay alumnos registrados.")
        else:
            act_mas = df_alumnos[df_alumnos["ES_ACTIVO"]]
            if act_mas.empty:
                st.info("No hay alumnos activos.")
            else:
                pm1, pm2, pm3 = st.columns(3)
                prog_origen = pm1.selectbox(
                    "Programa Origen",
                    sorted(act_mas["PROGRAMA_NORM"].unique().tolist()),
                )
                prog_dest_mas = pm2.selectbox(
                    "Programa Destino",
                    [p[0] for p in PROGRAMAS_ESTANDAR],
                    index=4,
                )
                sec_dest_mas = pm3.text_input("Sección Destino", value="A1")

                grupo_afectado = act_mas[act_mas["PROGRAMA_NORM"] == prog_origen]
                st.write(
                    f"Niños activos en **{prog_origen}** que pasarán a **{prog_dest_mas} ({sec_dest_mas.upper()})**: **{len(grupo_afectado)}**"
                )
                if not grupo_afectado.empty:
                    st.dataframe(
                        grupo_afectado[
                            ["ID_MATRICULA", "DNI", "APELLIDOS_NOMBRES", "SECCION_NORM"]
                        ],
                        use_container_width=True,
                        hide_index=True,
                    )
                    if st.button("🚀 Ejecutar Promoción Grupal", type="primary"):
                        df_al_g = df_alumnos.copy()
                        df_hist_g = df_historial.copy()
                        nuevos_h = []
                        per_actual = date.today().strftime("%Y-%m")

                        for idx_g, rg in grupo_afectado.iterrows():
                            df_al_g.loc[idx_g, "PROGRAMA"] = normalizar_nombre_programa(
                                prog_dest_mas
                            )
                            df_al_g.loc[idx_g, "SECCION"] = (
                                sec_dest_mas.strip().upper() or "A1"
                            )
                            nuevos_h.append(
                                {
                                    "ID_HISTORIAL": f"HIS-{len(df_hist_g)+len(nuevos_h)+1:04d}",
                                    "DNI": rg["DNI"],
                                    "ALUMNO": rg["APELLIDOS_NOMBRES"],
                                    "PROGRAMA": normalizar_nombre_programa(
                                        prog_dest_mas
                                    ),
                                    "SECCION": sec_dest_mas.strip().upper() or "A1",
                                    "PERIODO": per_actual,
                                    "ESTADO": "PROMOVIDO EN GRUPO",
                                    "OBSERVACION": f"Ascenso desde {prog_origen}",
                                }
                            )

                        df_hist_final = pd.concat(
                            [df_hist_g, pd.DataFrame(nuevos_h)], ignore_index=True
                        )
                        guardar_pestana_en_sheets("ALUMNOS", df_al_g)
                        guardar_pestana_en_sheets("HISTORIAL_EDUCATIVO", df_hist_final)
                        st.success(
                            f"¡Promoción grupal completada para {len(grupo_afectado)} niño(s)!"
                        )
                        st.rerun()


# ==============================================================================
# MÓDULO 6: PROGRAMAS Y SECCIONES
# ==============================================================================
elif modulo_actual == "Programas y Secciones":
    st.markdown(
        """
        <div class="guide-box">
            <b>Catálogo Pedagógico:</b> Administra las aulas, turnos, horarios, docentes a cargo y descarga
            las listas de asistencia mensual por salón listas para imprimir.
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_sec_lista, tab_sec_nueva, tab_lista_asist = st.tabs(
        [
            "🏫 Secciones Abiertas",
            "➕ Crear Nueva Sección",
            "📝 Lista y Registro de Asistencia",
        ]
    )

    with tab_sec_lista:
        if not df_catalogo.empty:
            vista_cat = df_catalogo.copy()
            conteos_sec = []
            for _, rc in vista_cat.iterrows():
                if df_alumnos.empty:
                    conteos_sec.append(0)
                else:
                    n_ins = len(
                        df_alumnos[
                            (df_alumnos["ES_ACTIVO"])
                            & (df_alumnos["PROGRAMA_NORM"] == rc["PROGRAMA_NORM"])
                            & (df_alumnos["SECCION_NORM"] == rc["SECCION_NORM"])
                        ]
                    )
                    conteos_sec.append(n_ins)

            vista_cat["Inscritos"] = conteos_sec
            vista_cat["Ocupación"] = vista_cat.apply(
                lambda r: f"{r['Inscritos']} / {r['AFORO']}", axis=1
            )
            vista_cat["Mensualidad"] = vista_cat["MENSUALIDAD_BASE"].apply(
                formatear_soles
            )

            st.dataframe(
                vista_cat[
                    [
                        "CODIGO",
                        "PROGRAMA_NORM",
                        "RANGO_EDAD",
                        "SECCION_NORM",
                        "TURNO",
                        "HORARIO",
                        "DOCENTE",
                        "Ocupación",
                        "Mensualidad",
                        "ESTADO_SECCION",
                    ]
                ].rename(
                    columns={
                        "CODIGO": "Código",
                        "PROGRAMA_NORM": "Programa",
                        "RANGO_EDAD": "Edad",
                        "SECCION_NORM": "Sección",
                        "TURNO": "Turno",
                        "HORARIO": "Horario",
                        "DOCENTE": "Docente",
                        "ESTADO_SECCION": "Estado",
                    }
                ),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("Aún no hay secciones registradas en CATALOGO.")

    with tab_sec_nueva:
        with st.form("form_crear_seccion", clear_on_submit=True):
            s1, s2, s3 = st.columns(3)
            cod_sec = s1.text_input(
                "Código de Sección", value=f"SEC-{len(df_catalogo)+1:02d}"
            )
            prog_sec = s2.selectbox("Programa", [p[0] for p in PROGRAMAS_ESTANDAR])
            edad_sec = s3.text_input("Rango de Edad", value="3 A 4 AÑOS")

            s4, s5, s6 = st.columns(3)
            nom_sec = s4.text_input("Nombre de Sección / Grupo", value="A1")
            turno_sec = s5.selectbox("Turno", ["MAÑANA", "TARDE"])
            horario_sec = s6.text_input(
                "Horario", value="LUNES A VIERNES | 9:00 AM - 1:00 PM"
            )

            s7, s8, s9, s10 = st.columns(4)
            docente_sec = s7.text_input(
                "Docente a Cargo", placeholder="Ej. MISS DEYANIRA"
            )
            aforo_sec = s8.number_input(
                "Aforo Máximo", min_value=1, max_value=40, value=12
            )
            base_sec = s9.number_input(
                "Mensualidad Base (S/)", min_value=0.0, value=400.0, step=10.0
            )
            est_sec = s10.selectbox("Estado", ["EN CURSO", "PROGRAMADA"])

            if st.form_submit_button("💾 Guardar Sección", type="primary"):
                insertar_registro_en_sheets(
                    "CATALOGO",
                    {
                        "CODIGO": cod_sec.strip().upper(),
                        "PROGRAMA": normalizar_nombre_programa(prog_sec),
                        "RANGO_EDAD": edad_sec.strip().upper(),
                        "SECCION": nom_sec.strip().upper(),
                        "TURNO": turno_sec,
                        "HORARIO": horario_sec.strip().upper(),
                        "DOCENTE": docente_sec.strip().upper(),
                        "AFORO": int(aforo_sec),
                        "MENSUALIDAD_BASE": round(base_sec, 2),
                        "DURACION_MESES": 9,
                        "ESTADO_SECCION": est_sec,
                    },
                )
                st.success("Sección agregada al catálogo correctamente.")
                st.rerun()

    with tab_lista_asist:
        if df_alumnos.empty:
            st.info("No hay alumnos matriculados.")
        else:
            la1, la2, la3 = st.columns([2, 1, 1])
            p_asist = la1.selectbox(
                "Selecciona Programa",
                sorted(df_alumnos["PROGRAMA_NORM"].unique().tolist()),
            )
            mes_asist = la2.selectbox(
                "Mes del Registro",
                list(range(1, 13)),
                index=date.today().month - 1,
                format_func=lambda m: MESES_ES[m - 1],
            )
            anio_asist = la3.number_input(
                "Año", min_value=2025, max_value=2030, value=date.today().year
            )

            sub_asist = df_alumnos[
                (df_alumnos["ES_ACTIVO"])
                & (df_alumnos["PROGRAMA_NORM"] == p_asist)
            ].copy()
            if not sub_asist.empty:
                lista_export = pd.DataFrame(
                    {
                        "N°": range(1, len(sub_asist) + 1),
                        "DNI": sub_asist["DNI"],
                        "Apellidos y Nombres": sub_asist["APELLIDOS_NOMBRES"],
                        "Edad": sub_asist["EDAD_CALC"],
                        "Sección": sub_asist["SECCION_NORM"],
                        "Apoderado": sub_asist["APODERADO"],
                        "Celular": sub_asist["CELULAR"],
                        "Observación": sub_asist["OBSERVACION"],
                    }
                )
                st.dataframe(lista_export, use_container_width=True, hide_index=True)

                docente_ref = "POR ASIGNAR"
                turno_ref = "MAÑANA"
                horario_ref = "LUNES A VIERNES | 9:00 AM - 1:00 PM"
                if not df_catalogo.empty:
                    m_cat = df_catalogo[df_catalogo["PROGRAMA_NORM"] == p_asist]
                    if not m_cat.empty:
                        docente_ref = str(m_cat.iloc[0]["DOCENTE"] or docente_ref)
                        turno_ref = str(m_cat.iloc[0]["TURNO"] or turno_ref)
                        horario_ref = str(m_cat.iloc[0]["HORARIO"] or horario_ref)

                xls_asist = generar_excel_asistencia_salon(
                    programa=p_asist,
                    seccion=sub_asist.iloc[0]["SECCION_NORM"],
                    docente=docente_ref,
                    turno=turno_ref,
                    horario=horario_ref,
                    mes_num=int(mes_asist),
                    anio=int(anio_asist),
                    df_ninos=sub_asist,
                )
                st.download_button(
                    "📥 Descargar Hoja de Asistencia Mensual (.xlsx)",
                    data=xls_asist,
                    file_name=f"Asistencia_{p_asist.replace(' ', '_')}_{MESES_ES[int(mes_asist)-1]}_{anio_asist}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            else:
                st.info("No hay alumnos activos en ese programa.")


# ==============================================================================
# MÓDULO 7: PERSONAL Y PLANILLA (+ SANEAMIENTO DE BASE DE DATOS)
# ==============================================================================
elif modulo_actual == "Personal y Planilla":
    tab_pers, tab_contratos, tab_mant = st.tabs(
        [
            "👩‍🏫 Directorio de Personal",
            "💼 Contratos y Planilla",
            "🛠️ Ordenar y Limpiar Base de Datos",
        ]
    )

    with tab_pers:
        c_p1, c_p2 = st.columns([1.6, 1])
        with c_p1:
            st.subheader("Personal Registrado")
            if not df_trabajadores.empty:
                st.dataframe(df_trabajadores, use_container_width=True, hide_index=True)
            else:
                st.info("No hay trabajadores registrados.")

        with c_p2:
            st.subheader("Registrar Trabajador")
            with st.form("form_nuevo_trabajador", clear_on_submit=True):
                t_dni = st.text_input("DNI")
                t_nom = st.text_input("Apellidos y Nombres *")
                t_cargo = st.text_input(
                    "Cargo (ej. DOCENTE, AUXILIAR, COORDINACIÓN)"
                )
                t_cel = st.text_input("Celular")
                t_mail = st.text_input("Correo Electrónico")
                if st.form_submit_button("💾 Guardar Trabajador", type="primary"):
                    if not t_nom.strip():
                        st.warning("Ingresa el nombre del trabajador.")
                    else:
                        insertar_registro_en_sheets(
                            "TRABAJADORES",
                            {
                                "DNI": t_dni.strip(),
                                "APELLIDOS_NOMBRES": t_nom.strip().upper(),
                                "CARGO": t_cargo.strip().upper(),
                                "CELULAR": t_cel.strip(),
                                "CORREO": t_mail.strip().lower(),
                                "ESTADO": "ACTIVO",
                            },
                        )
                        st.success("Trabajador registrado correctamente.")
                        st.rerun()

    with tab_contratos:
        c_l1, c_l2 = st.columns([1.6, 1])
        with c_l1:
            st.subheader("Contratos y Remuneraciones")
            if not df_laboral.empty:
                lab_vista = df_laboral.copy()
                lab_vista["SUELDO_MENSUAL"] = lab_vista["SUELDO_MENSUAL"].apply(
                    formatear_soles
                )
                st.dataframe(
                    lab_vista[ESQUEMAS_OFICIALES["INFORMACION_LABORAL"]],
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.info("No hay contratos registrados.")

        with c_l2:
            st.subheader("Nuevo Contrato")
            with st.form("form_nuevo_contrato", clear_on_submit=True):
                l_dni = st.text_input("DNI del Trabajador")
                l_nom = st.text_input("Nombre Completo *")
                l_cargo = st.text_input("Cargo")
                l_tipo = st.selectbox(
                    "Tipo de Contrato",
                    ["PLANILLA", "RECIBO POR HONORARIOS", "PART-TIME"],
                )
                l_ini = st.date_input("Fecha Inicio", value=date.today())
                l_fin = st.date_input(
                    "Fecha Fin", value=date.today() + timedelta(days=180)
                )
                l_sueldo = st.number_input(
                    "Sueldo Mensual (S/)", min_value=0.0, value=1400.0, step=50.0
                )
                if st.form_submit_button("💾 Registrar Contrato", type="primary"):
                    if not l_nom.strip():
                        st.warning("Ingresa el nombre del trabajador.")
                    else:
                        insertar_registro_en_sheets(
                            "INFORMACION_LABORAL",
                            {
                                "ID_CONTRATO": f"CTR-{len(df_laboral)+1:03d}",
                                "DNI": l_dni.strip(),
                                "TRABAJADOR": l_nom.strip().upper(),
                                "CARGO": l_cargo.strip().upper(),
                                "TIPO_CONTRATO": l_tipo,
                                "FECHA_INICIO": l_ini.strftime("%d/%m/%Y"),
                                "FECHA_FIN": l_fin.strftime("%d/%m/%Y"),
                                "SUELDO_MENSUAL": round(l_sueldo, 2),
                                "ESTADO": "VIGENTE",
                            },
                        )
                        st.success("Contrato registrado correctamente.")
                        st.rerun()

    with tab_mant:
        st.subheader("🛠️ Estandarizar y Limpiar Base de Datos en Google Sheets")
        st.write(
            "Si en tu hoja de cálculo quedaron formatos mezclados (`S/. 400,00`, `EXONERADO`, "
            "`EXPLORA PRE-INCIAL` o cuotas invertidas), esta herramienta guarda los números limpios "
            "y estandariza las 6 pestañas sin borrar ningún alumno ni pago."
        )

        respaldo_bytes = generar_excel_profesional(
            {
                k: v[ESQUEMAS_OFICIALES[k]]
                for k, v in datos_sistema.items()
                if not v.empty
            }
        )
        st.download_button(
            "📦 1. Descargar Copia de Seguridad Completa (.xlsx)",
            data=respaldo_bytes,
            file_name=f"Respaldo_SIGAF_Explora_{date.today().strftime('%Y%m%d')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

        if st.button(
            "✨ 2. Aplicar Limpieza y Formato Único a Google Sheets",
            type="primary",
        ):
            for hoja_nom in ESQUEMAS_OFICIALES:
                df_h_clean = datos_sistema[hoja_nom].copy()
                if hoja_nom == "ALUMNOS" and not df_h_clean.empty:
                    df_h_clean["PROGRAMA"] = df_h_clean["PROGRAMA_NORM"]
                    df_h_clean["SECCION"] = df_h_clean["SECCION_NORM"]
                    df_h_clean["ESTADO"] = df_h_clean["ESTADO_NORM"]
                guardar_pestana_en_sheets(hoja_nom, df_h_clean)
            st.success(
                "¡Base de datos estandarizada con éxito! Todas las columnas y montos quedaron limpios."
            )
            st.rerun()
