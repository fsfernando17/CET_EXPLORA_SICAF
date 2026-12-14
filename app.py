import hmac
import streamlit as st

st.set_page_config(page_title="SICAF - Rosa & Estilismo", layout="wide")


def verificar_acceso():
  if st.session_state.get("autenticado", False):
    return True

  st.markdown("## Acceso al Sistema SICAF")
  st.caption("Instituto Rosa & Estilismo — Ingrese sus credenciales")

  with st.form("login_sicaf"):
    usuario = st.text_input("Usuario")
    contrasena = st.text_input("Contraseña", type="password")
    ingresar = st.form_submit_button("Ingresar")

  if ingresar:
    usuario_ok = hmac.compare_digest(
        usuario.strip(), st.secrets["auth"]["usuario"]
    )
    clave_ok = hmac.compare_digest(contrasena, st.secrets["auth"]["contrasena"])
    if usuario_ok and clave_ok:
      st.session_state["autenticado"] = True
      st.rerun()
    else:
      st.error("Usuario o contraseña incorrectos.")

  st.stop()


verificar_acceso()

# Opcional: botón para cerrar sesión al terminar el turno
with st.sidebar:
  if st.button("Cerrar sesión"):
    st.session_state["autenticado"] = False
    st.rerun()

# --- Debajo de esta línea continúa tu conexión a gsheets y el resto de tu código ---
import datetime
import unicodedata
import numpy as np
import pandas as pd
import streamlit as st
from streamlit_gsheets import GSheetsConnection

st.set_page_config(
    page_title="SICAF - Instituto Rosa & Estilismo",
    page_icon="🎓",
    layout="wide",
)

conn = st.connection("gsheets", type=GSheetsConnection)
_fragment = getattr(st, "fragment", None) or getattr(st, "experimental_fragment", lambda fn: fn)

MODULOS_CARRERA_BASE = [
    "PEINADO",
    "EXTENSIONES",
    "CEJAS Y PESTAÑAS",
    "MAQUILLAJE",
    "CARACTERIZACIÓN",
    "MANICURE",
    "CORTE",
    "COLORIMETRÍA",
    "ALISADO",
    "TRATAMIENTO CAPILAR",
    "TRATAMIENTO FACIAL",
    "MICROPIGMENTACIÓN",
    "BARBERÍA",
]

MALLA_CARRERAS_DEFAULT = pd.DataFrame(
    [
        ("COSMETOLOGIA", "PEINADO", 3, "Módulo obligatorio de carrera"),
        ("COSMETOLOGIA", "EXTENSIONES", 3, "Módulo obligatorio de carrera"),
        ("COSMETOLOGIA", "CEJAS Y PESTAÑAS", 3, "Módulo obligatorio de carrera"),
        ("COSMETOLOGIA", "MAQUILLAJE", 3, "Módulo obligatorio de carrera"),
        ("COSMETOLOGIA", "CARACTERIZACIÓN", 3, "Módulo obligatorio de carrera"),
        ("COSMETOLOGIA", "MANICURE", 3, "Módulo obligatorio de carrera"),
        ("COSMETOLOGIA", "CORTE", 3, "Módulo obligatorio de carrera"),
        ("COSMETOLOGIA", "COLORIMETRÍA", 3, "Módulo obligatorio de carrera"),
        ("COSMETOLOGIA", "ALISADO", 3, "Módulo obligatorio de carrera"),
        ("COSMETOLOGIA", "TRATAMIENTO CAPILAR", 3, "Módulo obligatorio de carrera"),
        ("COSMETOLOGIA", "TRATAMIENTO FACIAL", 3, "Módulo obligatorio de carrera"),
        ("COSMETOLOGIA", "MICROPIGMENTACIÓN", 3, "Módulo obligatorio de carrera"),
        ("COSMETOLOGIA", "BARBERÍA", 3, "Módulo obligatorio de carrera"),
        ("COSMETRIA", "TRATAMIENTO FACIAL", 3, "Módulo obligatorio de carrera"),
        ("COSMETRIA", "CEJAS Y PESTAÑAS", 3, "Módulo obligatorio de carrera"),
        ("COSMETRIA", "MICROPIGMENTACIÓN", 3, "Módulo obligatorio de carrera"),
        ("COSMETRIA", "MAQUILLAJE", 3, "Módulo obligatorio de carrera"),
        ("COSMETRIA", "CARACTERIZACIÓN", 3, "Módulo obligatorio de carrera"),
        ("COSMETRIA", "MANICURE", 3, "Módulo obligatorio de carrera"),
        ("COSMETRIA", "TRATAMIENTO CAPILAR", 3, "Módulo obligatorio de carrera"),
        ("BARBERIA", "BARBERÍA", 7, "Duración base 7 meses (ampliable +2 o +3 meses según avance)"),
    ],
    columns=["CARRERA", "MODULO_OBLIGATORIO", "DURACION_MESES_BASE", "OBSERVACION"],
)

_ESTILOS_ACADEMICO = {
    "CULMINADO": "background-color: #70AD47; color: #FFFFFF; font-weight: bold;",
    "EN CURSO": "background-color: #FFFF00; color: #000000; font-weight: bold;",
    "POR INICIAR": "background-color: #00B0F0; color: #FFFFFF; font-weight: bold;",
    "EN RESERVA": "background-color: #FFC000; color: #000000; font-weight: bold;",
    "RETIRADO": "background-color: #FF0000; color: #FFFFFF; font-weight: bold;",
}

_ESTILOS_FINANCIERO = {
    "AL DÍA": "background-color: #92D050; color: #FFFFFF; font-weight: bold;",
    "AL DIA": "background-color: #92D050; color: #FFFFFF; font-weight: bold;",
    "MATRICULADO": "background-color: #00B050; color: #FFFFFF; font-weight: bold;",
    "ADELANTADO": "background-color: #2F75B5; color: #FFFFFF; font-weight: bold;",
    "ATRASADO": "background-color: #FF0000; color: #FFFFFF; font-weight: bold;",
    "RETIRADO": "background-color: #7F7F7F; color: #FFFFFF; font-weight: bold;",
}

_ESTILOS_CATALOGO = {
    "ACTIVO": "background-color: #70AD47; color: #FFFFFF; font-weight: bold;",
    "PROGRAMADO": "background-color: #00B0F0; color: #FFFFFF; font-weight: bold;",
    "TERMINADO": "background-color: #7F7F7F; color: #FFFFFF; font-weight: bold;",
}


def normalizar_texto(texto):
    s = str(texto or "").strip().upper()
    return "".join(
        c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn"
    )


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


def aplicar_estilo_estados(df):
    df_vis = df.copy()
    if "CELULAR" in df_vis.columns:
        df_vis["CELULAR"] = (
            df_vis["CELULAR"]
            .fillna("")
            .astype(str)
            .str.replace(r"\.0$", "", regex=True)
            .str.strip()
        )
    styler = df_vis.style
    num_cols = df_vis.select_dtypes(include=["number"]).columns.tolist()
    if num_cols:
        styler = styler.format(formatear_numero_limpio, subset=num_cols)
    fn_map = getattr(styler, "map", None) or getattr(styler, "applymap")
    if "ESTADO_ACADEMICO" in df_vis.columns:
        styler = fn_map(estilizar_estado_academico, subset=["ESTADO_ACADEMICO"])
        fn_map = getattr(styler, "map", None) or getattr(styler, "applymap")
    if "ESTADO_FINANCIERO" in df_vis.columns:
        styler = fn_map(estilizar_estado_financiero, subset=["ESTADO_FINANCIERO"])
        fn_map = getattr(styler, "map", None) or getattr(styler, "applymap")
    if "ESTADO" in df_vis.columns:
        styler = fn_map(estilizar_estado_catalogo, subset=["ESTADO"])
    return styler


def parsear_fecha_segura(val):
    if pd.isna(val) or str(val).strip().upper() in ("", "NAN", "NAT", "NONE"):
        return None
    try:
        return pd.to_datetime(val).date()
    except Exception:
        return None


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


def obtener_siguiente_seccion(df_catalogo, curso, turno):
    prefijo_turno = {"MAÑANA": "A", "TARDE": "B", "NOCHE": "C"}
    letra = prefijo_turno.get(str(turno).strip().upper(), "A")
    curso_norm = normalizar_texto(curso)

    if df_catalogo.empty or not curso_norm:
        return f"{letra}1", []

    curso_series_norm = df_catalogo["CURSO"].map(normalizar_texto)
    sec_series = df_catalogo["SECCION"].astype(str).str.strip().str.upper()
    coincidencias = sec_series[(curso_series_norm == curso_norm) & (sec_series.str.startswith(letra))].dropna().unique()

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


def construir_record_academico(df_alumnos, df_modulos, df_malla):
    if df_alumnos.empty:
        return pd.DataFrame(
            columns=[
                "DNI", "APELLIDOS", "NOMBRES", "CARRERA", "CURSO_ACTUAL", "SECCION",
                "ESTADO_ACADEMICO", "MESES_PACTADOS", "MODULOS_CULMINADOS",
                "MODULOS_EN_CURSO", "CANT_CULMINADOS", "TOTAL_MODULOS_CARRERA",
                "CANT_FALTANTES", "AVANCE_NUM", "AVANCE_PORCENTAJE", "MODULOS_FALTANTES",
            ]
        )

    malla_dict = {}
    if not df_malla.empty:
        for car, grp in df_malla.groupby("CARRERA"):
            malla_dict[normalizar_texto(car)] = grp["MODULO_OBLIGATORIO"].dropna().tolist()

    culm_por_dni = {}
    ec_por_dni = {}
    if not df_modulos.empty:
        for dni_k, grp in df_modulos.groupby("DNI"):
            culm_por_dni[dni_k] = grp[grp["ESTADO_MODULO"] == "CULMINADO"]["MODULO_LLEVADO"].tolist()
            ec_por_dni[dni_k] = grp[grp["ESTADO_MODULO"] == "EN CURSO"]["MODULO_LLEVADO"].tolist()

    rows = []
    # Agrupamos por DNI para consolidar correctamente alumnas con módulos en paralelo
    for dni_raw, grp_alu in df_alumnos.groupby("DNI", sort=False):
        dni = str(dni_raw).strip().zfill(8)
        r_base = grp_alu.iloc[-1]

        # Priorizar carrera técnica si tiene una matrícula de carrera y otra libre
        carreras_alu = [str(c).strip().upper() for c in grp_alu["CARRERA"].tolist() if str(c).strip()]
        carreras_tecnicas = [c for c in carreras_alu if c != "LIBRE"]
        car = carreras_tecnicas[-1] if carreras_tecnicas else (carreras_alu[-1] if carreras_alu else "LIBRE")
        car_n = normalizar_texto(car)

        activos_grp = grp_alu[grp_alu["ESTADO_ACADEMICO"].isin(["EN CURSO", "POR INICIAR"])]
        ref_grp = activos_grp if not activos_grp.empty else grp_alu

        cursos_act_list = []
        secs_act_list = []
        for _, rr in ref_grp.iterrows():
            c_txt = str(rr["CURSO"]).strip().upper()
            s_txt = str(rr["SECCION"]).strip().upper()
            if c_txt and c_txt not in cursos_act_list:
                cursos_act_list.append(c_txt)
            if s_txt and s_txt not in secs_act_list:
                secs_act_list.append(s_txt)

        curso_act = " + ".join(cursos_act_list) if cursos_act_list else str(r_base["CURSO"]).strip().upper()
        seccion_act = " + ".join(secs_act_list) if secs_act_list else str(r_base["SECCION"]).strip().upper()

        estados_grp = [str(e).strip().upper() for e in grp_alu["ESTADO_ACADEMICO"].tolist()]
        if "EN CURSO" in estados_grp:
            est_acad = "EN CURSO"
        elif "POR INICIAR" in estados_grp:
            est_acad = "POR INICIAR"
        else:
            est_acad = estados_grp[-1]

        meses_pactados_tot = int(pd.to_numeric(grp_alu["CUOTAS_A_PAGAR"], errors="coerce").fillna(1).sum())

        culminados = list(culm_por_dni.get(dni, []))
        en_curso_mods = list(ec_por_dni.get(dni, []))

        for _, rr in grp_alu.iterrows():
            ea_row = str(rr["ESTADO_ACADEMICO"]).strip().upper()
            cu_row = str(rr["CURSO"]).strip().upper()
            if ea_row == "EN CURSO" and normalizar_texto(cu_row) not in {
                normalizar_texto(m) for m in culminados + en_curso_mods
            }:
                en_curso_mods.append(cu_row)

        seen_c = set()
        culminados_u = []
        for m in culminados:
            mn = normalizar_texto(m)
            if mn and mn not in seen_c:
                seen_c.add(mn)
                culminados_u.append(m)

        seen_ec = set()
        en_curso_u = []
        for m in en_curso_mods:
            mn = normalizar_texto(m)
            if mn and mn not in seen_ec and mn not in seen_c:
                seen_ec.add(mn)
                en_curso_u.append(m)

        obligatorios = malla_dict.get(car_n, [])
        if obligatorios:
            faltantes = [
                m for m in obligatorios
                if normalizar_texto(m) not in seen_c and normalizar_texto(m) not in seen_ec
            ]
            total_malla = len(obligatorios)
            pct = round((len(culminados_u) / total_malla) * 100)
            faltantes_txt = " / ".join(faltantes) if faltantes else "COMPLETADO (0 FALTANTES)"
            cant_falt = len(faltantes)
        else:
            total_malla = max(1, len(grp_alu))
            pct = 100 if len(culminados_u) >= total_malla else round((len(culminados_u) / total_malla) * 100)
            faltantes_txt = "CURSO LIBRE (NO APLICA MALLA)"
            cant_falt = 0

        rows.append({
            "DNI": dni,
            "APELLIDOS": r_base["APELLIDOS"],
            "NOMBRES": r_base["NOMBRES"],
            "CARRERA": car,
            "CURSO_ACTUAL": curso_act,
            "SECCION": seccion_act,
            "ESTADO_ACADEMICO": est_acad,
            "MESES_PACTADOS": meses_pactados_tot,
            "MODULOS_CULMINADOS": " / ".join(culminados_u) if culminados_u else "NINGUNO",
            "MODULOS_EN_CURSO": " / ".join(en_curso_u) if en_curso_u else "NINGUNO",
            "CANT_CULMINADOS": len(culminados_u),
            "TOTAL_MODULOS_CARRERA": total_malla,
            "CANT_FALTANTES": cant_falt,
            "AVANCE_NUM": pct,
            "AVANCE_PORCENTAJE": f"{pct}%",
            "MODULOS_FALTANTES": faltantes_txt,
        })

    return pd.DataFrame(rows)


def calcular_cuotas_vencidas_vectorizado(df, hoy):
    primer_pago_dt = pd.to_datetime(df["FECHA_PRIMER_PAGO"], errors="coerce")
    valid = primer_pago_dt.notna()

    inicio_dt = primer_pago_dt - pd.DateOffset(months=1)
    meses_ser = (hoy.year - inicio_dt.dt.year) * 12 + (hoy.month - inicio_dt.dt.month)
    meses_ser = meses_ser.fillna(0)
    meses = np.where(valid & (hoy.day < inicio_dt.dt.day), meses_ser - 1, meses_ser)
    meses = np.maximum(0, meses.astype(int))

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

    vencidas = meses // paso
    no_iniciado = (~valid.to_numpy()) | (pd.Timestamp(hoy) < primer_pago_dt.to_numpy())
    vencidas = np.where(no_iniciado, 0, vencidas)
    cuotas_pagar = pd.to_numeric(df["CUOTAS_A_PAGAR"], errors="coerce").fillna(0).astype(int).to_numpy()
    return np.minimum(cuotas_pagar, vencidas).astype(int)


def procesar_estado_financiero(df_alumnos, df_pagos, df_catalogo):
    if df_alumnos.empty:
        return df_alumnos.copy()

    hoy = datetime.date.today()
    hoy_ts = pd.Timestamp(hoy)

    df = df_alumnos.copy()
    df["_CURSO_NORM"] = df["CURSO"].map(normalizar_texto)

    if df_pagos.empty:
        df["TOTAL_PAGADO"] = 0.0
        df["TOTAL_DESCUENTOS"] = 0.0
    else:
        # Separamos pagos con curso identificado en CONCEPTO vs pagos generales por DNI
        # para evitar duplicar montos cuando una alumna lleva 2 módulos en paralelo
        cursos_por_dni = (
            df.groupby("DNI")["_CURSO_NORM"]
            .apply(lambda s: list(dict.fromkeys([x for x in s if x])))
            .to_dict()
        )

        pagos_tmp = df_pagos.copy()
        pagos_tmp["_CONCEPTO_NORM"] = pagos_tmp["CONCEPTO"].fillna("").astype(str).map(normalizar_texto)

        def _asignar_curso_pago(row):
            dni_p = row["DNI"]
            lista_c = cursos_por_dni.get(dni_p, [])
            if len(lista_c) == 1:
                return lista_c[0]
            conc = row["_CONCEPTO_NORM"]
            # Ordenamos por longitud descendente para que coincidencias más específicas ganen
            for c_norm in sorted(lista_c, key=len, reverse=True):
                if c_norm and c_norm in conc:
                    return c_norm
            return "__GENERAL__"

        pagos_tmp["_CURSO_ASIG"] = pagos_tmp.apply(_asignar_curso_pago, axis=1)

        pagos_esp = (
            pagos_tmp[pagos_tmp["_CURSO_ASIG"] != "__GENERAL__"]
            .groupby(["DNI", "_CURSO_ASIG"], as_index=False)
            .agg(
                PAGADO_ESP=("MONTO_PAGADO", "sum"),
                DESC_ESP=("DESCUENTO", "sum"),
            )
            .rename(columns={"_CURSO_ASIG": "_CURSO_NORM"})
        )

        pagos_gen = (
            pagos_tmp[pagos_tmp["_CURSO_ASIG"] == "__GENERAL__"]
            .groupby("DNI", as_index=False)
            .agg(
                PAGADO_GEN=("MONTO_PAGADO", "sum"),
                DESC_GEN=("DESCUENTO", "sum"),
            )
        )

        df = df.merge(pagos_esp, on=["DNI", "_CURSO_NORM"], how="left")
        df = df.merge(pagos_gen, on="DNI", how="left")

        es_primer_reg_dni = ~df.duplicated(subset=["DNI"], keep="first")
        df["TOTAL_PAGADO"] = df["PAGADO_ESP"].fillna(0.0) + df["PAGADO_GEN"].fillna(0.0).where(es_primer_reg_dni, 0.0)
        df["TOTAL_DESCUENTOS"] = df["DESC_ESP"].fillna(0.0) + df["DESC_GEN"].fillna(0.0).where(es_primer_reg_dni, 0.0)
        df = df.drop(columns=["PAGADO_ESP", "DESC_ESP", "PAGADO_GEN", "DESC_GEN"], errors="ignore")

    df = df.drop(columns=["_CURSO_NORM"], errors="ignore")

    if not df_catalogo.empty:
        cols_cat_merge = ["CURSO", "SECCION", "DOCENTE"]
        if "FECHA_INICIO" in df_catalogo.columns:
            cols_cat_merge.append("FECHA_INICIO")
        cat_info = df_catalogo[cols_cat_merge].drop_duplicates(subset=["CURSO", "SECCION"])
        df = df.merge(cat_info, on=["CURSO", "SECCION"], how="left")
        df["DOCENTE"] = df["DOCENTE"].replace("", np.nan).fillna("SIN ASIGNAR")
    else:
        df["DOCENTE"] = "SIN ASIGNAR"
        df["FECHA_INICIO"] = pd.NaT

    f_cat_dt = pd.to_datetime(df.get("FECHA_INICIO"), errors="coerce")
    f_pp_dt = pd.to_datetime(df.get("FECHA_PRIMER_PAGO"), errors="coerce")
    f_ini_dt = f_cat_dt.fillna(f_pp_dt)
    df["_FECHA_INICIO_CURSO"] = f_ini_dt.dt.date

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

    # Solo se contabilizan cuotas completas (protegido contra CUOTA_PACTADA = 0 o NaN)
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
    df["CUOTAS_PENDIENTES"] = (df["CUOTAS_A_PAGAR"] - df["CUOTAS_PAGADAS"]).clip(lower=0).astype(int)

    df["DEUDA_EXIGIBLE"] = df["CUOTAS_VENCIDAS"] * df["CUOTA_PACTADA"]
    df["MONTO_TOTAL_CONTRATO"] = df["CUOTAS_A_PAGAR"] * df["CUOTA_PACTADA"]
    df["SALDO_VENCIDO"] = (df["DEUDA_EXIGIBLE"] - df["TOTAL_CUBIERTO"]).clip(lower=0.0)
    df["SALDO_RESTANTE_TOTAL"] = (df["MONTO_TOTAL_CONTRATO"] - df["TOTAL_CUBIERTO"]).clip(lower=0.0)

    es_retirado = df["ESTADO_ACADEMICO"] == "RETIRADO"
    es_previo_inicio = f_ini_dt.notna() & (hoy_ts < f_ini_dt)
    es_adelanto_parcial = (df["TOTAL_CUBIERTO"] + 0.01) < df["CUOTA_PACTADA"]

    df["ESTADO_FINANCIERO"] = np.where(
        es_retirado,
        "RETIRADO",
        np.where(
            es_previo_inicio,
            np.where(es_adelanto_parcial, "ADELANTADO", "MATRICULADO"),
            np.where(df["SALDO_VENCIDO"] <= 0.01, "AL DÍA", "ATRASADO"),
        ),
    )
    return df


@st.cache_data(ttl=300, show_spinner=False)
def obtener_datos_sistema():
    df_alumnos = conn.read(worksheet="ALUMNOS", ttl=0).dropna(how="all").copy()
    df_pagos = conn.read(worksheet="PAGOS", ttl=0).dropna(how="all").copy()
    df_modulos = conn.read(worksheet="MODULOS_LLEVADOS", ttl=0).dropna(how="all").copy()
    df_catalogo = conn.read(worksheet="CATALOGO", ttl=0).dropna(how="all").copy()

    df_pagos = df_pagos.drop(columns=["ID_PAGO"], errors="ignore")
    df_modulos = df_modulos.drop(columns=["ID_MODULO"], errors="ignore")

    tiene_hoja_malla = False
    try:
        df_malla = conn.read(worksheet="MALLA_CARRERAS", ttl=0).dropna(how="all").copy()
        if not df_malla.empty and {"CARRERA", "MODULO_OBLIGATORIO"}.issubset(df_malla.columns):
            tiene_hoja_malla = True
            df_malla["CARRERA"] = df_malla["CARRERA"].astype(str).str.strip().str.upper()
            df_malla["MODULO_OBLIGATORIO"] = df_malla["MODULO_OBLIGATORIO"].astype(str).str.strip().str.upper()
            if "DURACION_MESES_BASE" not in df_malla.columns:
                df_malla["DURACION_MESES_BASE"] = 3
            if "OBSERVACION" not in df_malla.columns:
                df_malla["OBSERVACION"] = "Módulo obligatorio de carrera"
        else:
            df_malla = MALLA_CARRERAS_DEFAULT.copy()
    except Exception:
        df_malla = MALLA_CARRERAS_DEFAULT.copy()

    for df in (df_alumnos, df_pagos, df_modulos):
        if not df.empty and "DNI" in df.columns:
            df["DNI"] = (
                df["DNI"]
                .astype(str)
                .str.replace(r"\.0$", "", regex=True)
                .str.strip()
                .str.zfill(8)
            )

    if not df_alumnos.empty:
        df_alumnos["CUOTA_PACTADA"] = limpiar_moneda_serie(df_alumnos["CUOTA_PACTADA"])
        df_alumnos["CUOTAS_A_PAGAR"] = pd.to_numeric(df_alumnos["CUOTAS_A_PAGAR"], errors="coerce").fillna(0).astype(int)
        for col in ["CURSO", "SECCION", "CARRERA", "ESTADO_ACADEMICO"]:
            if col in df_alumnos.columns:
                df_alumnos[col] = df_alumnos[col].astype(str).str.strip().str.upper()

    if not df_pagos.empty:
        df_pagos["MONTO_PAGADO"] = limpiar_moneda_serie(df_pagos["MONTO_PAGADO"])
        df_pagos["DESCUENTO"] = limpiar_moneda_serie(df_pagos["DESCUENTO"])
        df_pagos["_BUSQ_INDEX"] = construir_indice_busqueda(df_pagos, ["DNI", "APELLIDOS", "NOMBRES", "CONCEPTO"])

    if not df_modulos.empty:
        for col in ["CARRERA", "MODULO_LLEVADO", "ESTADO_MODULO"]:
            if col in df_modulos.columns:
                df_modulos[col] = df_modulos[col].astype(str).str.strip().str.upper()

    if not df_catalogo.empty:
        for col in ["CURSO", "SECCION", "TURNO", "DIAS", "HORARIO", "DOCENTE", "AMBIENTE", "ESTADO"]:
            if col in df_catalogo.columns:
                df_catalogo[col] = (
                    df_catalogo[col]
                    .fillna("")
                    .astype(str)
                    .replace({"NAN": "", "nan": "", "None": ""})
                    .str.strip()
                    .str.upper()
                )
        for col_f in ["FECHA_INICIO", "FECHA_TERMINO"]:
            if col_f in df_catalogo.columns:
                dt_ser = pd.to_datetime(df_catalogo[col_f], errors="coerce")
                df_catalogo[col_f] = dt_ser.dt.strftime("%Y-%m-%d").fillna("")
            else:
                df_catalogo[col_f] = ""

        if "ESTADO" not in df_catalogo.columns:
            df_catalogo["ESTADO"] = ""

        hoy = datetime.date.today()
        df_catalogo["ESTADO"] = [
            determinar_estado_catalogo(fi, ft, est, hoy)
            for fi, ft, est in zip(
                df_catalogo["FECHA_INICIO"], df_catalogo["FECHA_TERMINO"], df_catalogo["ESTADO"]
            )
        ]

    df_maestro = procesar_estado_financiero(df_alumnos, df_pagos, df_catalogo)
    if not df_maestro.empty:
        df_maestro["_BUSQ_INDEX"] = construir_indice_busqueda(df_maestro, ["DNI", "APELLIDOS", "NOMBRES"])

    df_record = construir_record_academico(df_alumnos, df_modulos, df_malla)
    if not df_record.empty:
        df_record["_BUSQ_INDEX"] = construir_indice_busqueda(df_record, ["DNI", "APELLIDOS", "NOMBRES"])

    return df_alumnos, df_pagos, df_modulos, df_catalogo, df_malla, tiene_hoja_malla, df_maestro, df_record


def sincronizar_record_en_sheets(df_record):
    try:
        cols_export = [c for c in df_record.columns if c not in ("AVANCE_NUM", "_BUSQ_INDEX")]
        conn.update(worksheet="RECORD_ACADEMICO", data=df_record[cols_export])
    except Exception:
        pass


head_left, head_right = st.columns([5, 1.3])
head_left.title("🎓SICAF - Instituto Rosa & Estilismo")
with head_right:
    st.write("")
    if st.button("🔄 Sincronizar Datos", use_container_width=True, help="Recarga los últimos cambios desde Google Sheets"):
        st.cache_data.clear()
        st.rerun()

(
    df_alumnos,
    df_pagos,
    df_modulos,
    df_catalogo,
    df_malla,
    tiene_hoja_malla,
    df_maestro,
    df_record,
) = obtener_datos_sistema()

cat_activos = (
    df_catalogo[df_catalogo["ESTADO"].isin(["ACTIVO", "PROGRAMADO"])]
    if not df_catalogo.empty
    else df_catalogo
)
lista_cursos_catalogo = sorted(
    set(cat_activos["CURSO"].dropna().tolist()) | set(df_maestro["CURSO"].dropna().tolist())
)

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📋 Vista General y Matrícula",
    "💰 Estado Financiero",
    "🧾 Registrar Pagos",
    "📚 Récord Académico y Módulos",
    "🏫 Cursos Disponibles y Carreras",
])


# ==============================================================================
# PESTAÑA 1: VISTA GENERAL + MATRÍCULA (NUEVO / PASA DE MÓDULO / PARALELO) + PRÓRROGAS
# ==============================================================================
@_fragment
def render_tab1():
    activos = df_maestro[df_maestro["ESTADO_ACADEMICO"] == "EN CURSO"]
    al_dia = activos[activos["ESTADO_FINANCIERO"] == "AL DÍA"]
    atrasados = activos[activos["ESTADO_FINANCIERO"] == "ATRASADO"]
    por_iniciar = df_maestro[df_maestro["ESTADO_ACADEMICO"] == "POR INICIAR"]
    retirados = df_maestro[df_maestro["ESTADO_ACADEMICO"] == "RETIRADO"]

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Alumnos En Curso", len(activos))
    c2.metric("Activos Al Día", len(al_dia))
    c3.metric("Activos Atrasados", len(atrasados))
    c4.metric("Por Iniciar", len(por_iniciar))
    c5.metric("Retirados", len(retirados))

    st.divider()

    f1, f2, f3, f4, f5 = st.columns(5)
    carreras_disp = ["TODAS"] + sorted(df_maestro["CARRERA"].dropna().unique().tolist())
    sel_carrera = f1.selectbox("Carrera / Modalidad", carreras_disp, key="t1_car")

    sel_curso = f2.selectbox("Curso / Módulo", ["TODOS"] + lista_cursos_catalogo, key="t1_cur")

    if sel_curso != "TODOS":
        secs_cat = cat_activos[cat_activos["CURSO"] == sel_curso]["SECCION"].tolist()
        secs_alu = df_maestro[df_maestro["CURSO"] == sel_curso]["SECCION"].tolist()
        secciones_disp = ["TODAS"] + sorted(set(secs_cat + secs_alu))
    else:
        secciones_disp = ["TODAS"] + sorted(
            set(cat_activos["SECCION"].tolist() + df_maestro["SECCION"].tolist())
        )

    sel_seccion = f3.selectbox("Sección (A1, B1, C1...)", secciones_disp, key="t1_sec")

    estados_acad = ["TODOS"] + sorted(df_maestro["ESTADO_ACADEMICO"].dropna().unique().tolist())
    sel_est_acad = f4.selectbox("Estado Académico", estados_acad, key="t1_est")

    busqueda = normalizar_texto(f5.text_input("Buscar Apellido, Nombre o DNI", key="t1_busq"))

    if sel_curso != "TODOS" and sel_seccion != "TODAS" and not cat_activos.empty:
        info_sec = cat_activos[
            (cat_activos["CURSO"] == sel_curso) & (cat_activos["SECCION"] == sel_seccion)
        ]
        if not info_sec.empty:
            s_row = info_sec.iloc[0]
            f_ini_txt = str(s_row.get("FECHA_INICIO", "")).strip()
            extra_ini = f" | **Inicio:** {f_ini_txt}" if f_ini_txt and f_ini_txt != "NAN" else ""
            st.info(
                f"📌 **{sel_curso} — Sección {sel_seccion} ({s_row['ESTADO']})** | "
                f"**Turno:** {s_row['TURNO']} | **Días:** {s_row['DIAS']} | "
                f"**Horario:** {s_row['HORARIO']} | **Docente:** {s_row['DOCENTE'] or 'POR ASIGNAR'}{extra_ini}"
            )

    df_filtrado = df_maestro
    if sel_carrera != "TODAS":
        df_filtrado = df_filtrado[df_filtrado["CARRERA"] == sel_carrera]
    if sel_curso != "TODOS":
        df_filtrado = df_filtrado[df_filtrado["CURSO"] == sel_curso]
    if sel_seccion != "TODAS":
        df_filtrado = df_filtrado[df_filtrado["SECCION"] == sel_seccion]
    if sel_est_acad != "TODOS":
        df_filtrado = df_filtrado[df_filtrado["ESTADO_ACADEMICO"] == sel_est_acad]
    if busqueda:
        df_filtrado = df_filtrado[df_filtrado["_BUSQ_INDEX"].str.contains(busqueda, regex=False, na=False)]

    cols_vista = [
        "DNI", "APELLIDOS", "NOMBRES", "CELULAR", "CARRERA",
        "CURSO", "SECCION", "TURNO", "DOCENTE", "FECHA_INGRESO",
        "ESTADO_ACADEMICO", "ESTADO_FINANCIERO",
    ]
    st.dataframe(
        aplicar_estilo_estados(df_filtrado[cols_vista]),
        use_container_width=True,
        hide_index=True,
    )

    col_add, col_edit = st.columns(2)

    with col_add:
        with st.expander("➕ Matricular Alumno (Nuevo / Pasa de Módulo / Paralelo)", expanded=False):
            tipo_matricula = st.radio(
                "Tipo de Matrícula",
                [
                    "🆕 Alumno Nuevo",
                    "🎓 Alumno Antiguo (Pasa de Módulo)",
                    "🔀 Alumno Antiguo (Módulo en Paralelo)",
                ],
                horizontal=True,
                key="tipo_mat_radio",
            )

            if tipo_matricula == "🆕 Alumno Nuevo":
                m_curso = st.selectbox("1. Selecciona el Curso", lista_cursos_catalogo, key="mat_curso")
                secs_disponibles = cat_activos[cat_activos["CURSO"] == m_curso]

                fecha_inicio_sec = None
                if not secs_disponibles.empty:
                    opciones_sec = {
                        f"{r['SECCION']} [{r['ESTADO']}] — {r['TURNO']} ({r['DIAS']} | {r['HORARIO']}) - Prof. {r['DOCENTE'] or 'Por asignar'}": r
                        for _, r in secs_disponibles.iterrows()
                    }
                    sel_sec_label = st.selectbox("2. Selecciona la Sección", list(opciones_sec.keys()), key="mat_sec")
                    datos_sec = opciones_sec[sel_sec_label]
                    m_seccion = datos_sec["SECCION"]
                    m_turno_completo = f"{datos_sec['TURNO']} ({datos_sec['DIAS']} | {datos_sec['HORARIO']})"
                    fecha_inicio_sec = parsear_fecha_segura(datos_sec.get("FECHA_INICIO"))
                else:
                    m_seccion = st.text_input("2. Sección (ej. A1, B1, C1)").strip().upper()
                    m_turno_completo = st.text_input("Turno y Horario").strip().upper()

                with st.form("form_nuevo_alumno", clear_on_submit=True):
                    d1, d2 = st.columns(2)
                    n_dni = d1.text_input("N° de DNI (8 dígitos)").strip()
                    n_celular = d2.text_input("Celular").strip()

                    n1, n2 = st.columns(2)
                    n_apellidos = n1.text_input("Apellidos").strip().upper()
                    n_nombres = n2.text_input("Nombres").strip().upper()

                    c_car, c_ing = st.columns(2)
                    default_car_idx = 2 if "BARBER" in normalizar_texto(m_curso) else 0
                    n_carrera = c_car.selectbox(
                        "Carrera o Modalidad",
                        ["COSMETOLOGIA", "COSMETRIA", "BARBERIA", "LIBRE"],
                        index=default_car_idx,
                    )
                    n_fecha_ing = c_ing.date_input("Fecha de Ingreso (Registro / Adelanto)", value=datetime.date.today())

                    f_1, f_2, f_3 = st.columns(3)
                    n_frecuencia = f_1.selectbox("Frecuencia de Pago", ["MENSUAL", "TRIMESTRAL", "SEMESTRAL"])
                    n_cuota = f_2.number_input("Cuota Pactada (S/)", min_value=0.0, value=250.0, step=10.0)
                    default_meses = 7 if "BARBER" in normalizar_texto(m_curso) else 4
                    n_cuotas_pagar = f_3.number_input("Cuotas / Meses Base", min_value=1, value=default_meses, step=1)

                    default_primer_pago = fecha_inicio_sec if fecha_inicio_sec is not None else datetime.date.today()
                    n_primer_pago = st.date_input("Fecha de Primer Pago / Inicio", value=default_primer_pago)

                    n_modulos_previos = st.multiselect(
                        "Si es Carrera: Módulos ya llevados previamente (opcional)",
                        MODULOS_CARRERA_BASE,
                    )

                    if st.form_submit_button("✅ Guardar Matrícula"):
                        if not n_dni or not n_apellidos or not n_nombres or not m_seccion:
                            st.error("Completa DNI, Apellidos, Nombres y Sección.")
                        elif n_dni.zfill(8) in df_alumnos["DNI"].values:
                            st.warning(
                                "Ese DNI ya existe en la base de datos. Selecciona arriba "
                                "'🎓 Alumno Antiguo (Pasa de Módulo)' o '🔀 Alumno Antiguo (Módulo en Paralelo)'."
                            )
                        else:
                            dni_fmt = n_dni.zfill(8)
                            f_ref_inicio = fecha_inicio_sec if fecha_inicio_sec is not None else n_primer_pago
                            est_acad_inicial = "POR INICIAR" if datetime.date.today() < f_ref_inicio else "EN CURSO"
                            nuevo_reg = pd.DataFrame([{
                                "DNI": dni_fmt,
                                "APELLIDOS": n_apellidos,
                                "NOMBRES": n_nombres,
                                "CELULAR": n_celular,
                                "CARRERA": n_carrera,
                                "CURSO": m_curso,
                                "SECCION": m_seccion,
                                "TURNO": m_turno_completo,
                                "FECHA_INGRESO": n_fecha_ing.strftime("%Y-%m-%d"),
                                "ESTADO_ACADEMICO": est_acad_inicial,
                                "FRECUENCIA_PAGO": n_frecuencia,
                                "CUOTA_PACTADA": float(n_cuota),
                                "CUOTAS_A_PAGAR": int(n_cuotas_pagar),
                                "FECHA_PRIMER_PAGO": n_primer_pago.strftime("%Y-%m-%d"),
                            }])
                            df_actualizado = pd.concat([df_alumnos, nuevo_reg], ignore_index=True)
                            conn.update(worksheet="ALUMNOS", data=df_actualizado)

                            df_mod_upd = df_modulos.copy()
                            if n_modulos_previos:
                                nuevos_mods = [
                                    {
                                        "DNI": dni_fmt,
                                        "APELLIDOS": n_apellidos,
                                        "NOMBRES": n_nombres,
                                        "CARRERA": n_carrera,
                                        "MODULO_LLEVADO": mod,
                                        "ESTADO_MODULO": "CULMINADO",
                                        "FECHA_REGISTRO": datetime.date.today().strftime("%Y-%m-%d"),
                                    }
                                    for mod in n_modulos_previos
                                ]
                                df_mod_upd = pd.concat([df_mod_upd, pd.DataFrame(nuevos_mods)], ignore_index=True)
                                conn.update(worksheet="MODULOS_LLEVADOS", data=df_mod_upd)

                            sincronizar_record_en_sheets(
                                construir_record_academico(df_actualizado, df_mod_upd, df_malla)
                            )
                            st.cache_data.clear()
                            st.success(f"Matriculado: {n_apellidos}, {n_nombres} en {m_curso} ({m_seccion}).")
                            st.rerun()

            elif tipo_matricula == "🎓 Alumno Antiguo (Pasa de Módulo)":
                if df_alumnos.empty:
                    st.warning("No hay alumnos registrados todavía.")
                else:
                    opciones_ant = {
                        f"{r['DNI']} - {r['APELLIDOS']}, {r['NOMBRES']} | Actual: {r['CURSO']} ({r['SECCION']}) [{r['ESTADO_ACADEMICO']}]": idx
                        for idx, r in df_alumnos.sort_values(["APELLIDOS", "NOMBRES"]).iterrows()
                    }
                    sel_ant_lbl = st.selectbox(
                        "🔍 Busca por DNI, Apellidos o Nombres (elige el módulo que avanza)",
                        list(opciones_ant.keys()),
                        key="ant_buscar_alu",
                    )
                    idx_ant = opciones_ant[sel_ant_lbl]
                    row_ant = df_alumnos.loc[idx_ant]
                    dni_ant = row_ant["DNI"]

                    cel_clean = str(row_ant.get("CELULAR", "")).replace(".0", "").strip()
                    st.info(
                        f"👤 **{row_ant['APELLIDOS']}, {row_ant['NOMBRES']}** (DNI: `{dni_ant}` | Cel: `{cel_clean or 'S/N'}`)\n\n"
                        f"**Carrera:** {row_ant['CARRERA']} | **Módulo que avanza:** {row_ant['CURSO']} ({row_ant['SECCION']}) — "
                        f"**Estado:** {row_ant['ESTADO_ACADEMICO']} | **Meses acumulados:** {int(row_ant['CUOTAS_A_PAGAR'])}"
                    )

                    ant_curso = st.selectbox("1. Nuevo Módulo / Curso a llevar", lista_cursos_catalogo, key="ant_curso")
                    secs_ant = cat_activos[cat_activos["CURSO"] == ant_curso]
                    if not secs_ant.empty:
                        op_sec_ant = {
                            f"{r['SECCION']} [{r['ESTADO']}] — {r['TURNO']} ({r['DIAS']} | {r['HORARIO']}) - Prof. {r['DOCENTE'] or 'Por asignar'}": r
                            for _, r in secs_ant.iterrows()
                        }
                        sel_s_ant = st.selectbox("2. Selecciona la Sección", list(op_sec_ant.keys()), key="ant_sec")
                        d_s_ant = op_sec_ant[sel_s_ant]
                        ant_seccion = d_s_ant["SECCION"]
                        ant_turno = f"{d_s_ant['TURNO']} ({d_s_ant['DIAS']} | {d_s_ant['HORARIO']})"
                        ant_f_ini = parsear_fecha_segura(d_s_ant.get("FECHA_INICIO")) or datetime.date.today()
                    else:
                        ant_seccion = st.text_input("2. Sección (ej. A1, B1, C1)", key="ant_sec_txt").strip().upper()
                        ant_turno = st.text_input("Turno y Horario", key="ant_turno_txt").strip().upper()
                        ant_f_ini = datetime.date.today()

                    with st.form("form_alumno_antiguo", clear_on_submit=False):
                        ac1, ac2 = st.columns(2)
                        carreras_lista = ["COSMETOLOGIA", "COSMETRIA", "BARBERIA", "LIBRE"]
                        car_act_str = str(row_ant["CARRERA"]).strip().upper()
                        idx_car_ant = carreras_lista.index(car_act_str) if car_act_str in carreras_lista else 0
                        ant_carrera = ac1.selectbox("Carrera / Modalidad", carreras_lista, index=idx_car_ant)

                        frec_lista = ["MENSUAL", "TRIMESTRAL", "SEMESTRAL"]
                        frec_act_str = str(row_ant.get("FRECUENCIA_PAGO", "MENSUAL")).strip().upper()
                        idx_frec_ant = frec_lista.index(frec_act_str) if frec_act_str in frec_lista else 0
                        ant_frecuencia = ac2.selectbox("Frecuencia de Pago", frec_lista, index=idx_frec_ant)

                        ac3, ac4 = st.columns(2)
                        cuota_default_ant = float(row_ant["CUOTA_PACTADA"]) if float(row_ant["CUOTA_PACTADA"]) > 0 else 250.0
                        ant_cuota = ac3.number_input("Cuota del Nuevo Módulo (S/)", min_value=0.0, value=cuota_default_ant, step=10.0)
                        default_meses_ant = 7 if "BARBER" in normalizar_texto(ant_curso) else 4
                        ant_meses = ac4.number_input("Meses del Nuevo Módulo", min_value=1, value=default_meses_ant, step=1)

                        ant_fecha_inicio = st.date_input("Fecha de Inicio del Nuevo Módulo", value=ant_f_ini)

                        cerrar_mod_previo = st.checkbox(
                            f"Marcar '{row_ant['CURSO']}' como CULMINADO en su Récord Académico",
                            value=(str(row_ant["ESTADO_ACADEMICO"]).strip().upper() in ("EN CURSO", "CULMINADO")),
                        )

                        if st.form_submit_button("✅ Matricular en Nuevo Módulo"):
                            if not ant_seccion:
                                st.error("Indica la sección del nuevo módulo.")
                            else:
                                df_mod_upd = df_modulos.copy()
                                curso_prev_upper = str(row_ant["CURSO"]).strip().upper()
                                if cerrar_mod_previo and curso_prev_upper and curso_prev_upper != ant_curso:
                                    ya_culm = (
                                        not df_mod_upd.empty
                                        and (
                                            (df_mod_upd["DNI"] == dni_ant)
                                            & (df_mod_upd["MODULO_LLEVADO"] == curso_prev_upper)
                                            & (df_mod_upd["ESTADO_MODULO"] == "CULMINADO")
                                        ).any()
                                    )
                                    if not ya_culm:
                                        fila_culm = pd.DataFrame([{
                                            "DNI": dni_ant,
                                            "APELLIDOS": row_ant["APELLIDOS"],
                                            "NOMBRES": row_ant["NOMBRES"],
                                            "CARRERA": ant_carrera,
                                            "MODULO_LLEVADO": curso_prev_upper,
                                            "ESTADO_MODULO": "CULMINADO",
                                            "FECHA_REGISTRO": datetime.date.today().strftime("%Y-%m-%d"),
                                        }])
                                        df_mod_upd = pd.concat([df_mod_upd, fila_culm], ignore_index=True)
                                        conn.update(worksheet="MODULOS_LLEVADOS", data=df_mod_upd)

                                df_alu_upd = df_alumnos.copy()
                                est_nuevo = "POR INICIAR" if datetime.date.today() < ant_fecha_inicio else "EN CURSO"
                                df_alu_upd.at[idx_ant, "CARRERA"] = ant_carrera
                                df_alu_upd.at[idx_ant, "CURSO"] = ant_curso
                                df_alu_upd.at[idx_ant, "SECCION"] = ant_seccion
                                df_alu_upd.at[idx_ant, "TURNO"] = ant_turno
                                df_alu_upd.at[idx_ant, "ESTADO_ACADEMICO"] = est_nuevo
                                df_alu_upd.at[idx_ant, "FRECUENCIA_PAGO"] = ant_frecuencia
                                df_alu_upd.at[idx_ant, "CUOTA_PACTADA"] = float(ant_cuota)
                                df_alu_upd.at[idx_ant, "CUOTAS_A_PAGAR"] = int(row_ant["CUOTAS_A_PAGAR"]) + int(ant_meses)
                                conn.update(worksheet="ALUMNOS", data=df_alu_upd)

                                sincronizar_record_en_sheets(
                                    construir_record_academico(df_alu_upd, df_mod_upd, df_malla)
                                )
                                st.cache_data.clear()
                                st.success(
                                    f"Alumno antiguo {row_ant['APELLIDOS']}, {row_ant['NOMBRES']} "
                                    f"avanzó a {ant_curso} ({ant_seccion}) — Estado: {est_nuevo}."
                                )
                                st.rerun()

            else:
                # 🔀 ALUMNO ANTIGUO (MÓDULO EN PARALELO: MANTIENE SU MÓDULO ACTUAL ACTIVO)
                if df_alumnos.empty:
                    st.warning("No hay alumnos registrados todavía.")
                else:
                    # Lista única de alumnos por DNI para evitar duplicar en el buscador
                    df_unicos_par = (
                        df_alumnos.sort_values(["APELLIDOS", "NOMBRES"])
                        .drop_duplicates(subset=["DNI"], keep="last")
                    )
                    opciones_par = {
                        f"{r['DNI']} - {r['APELLIDOS']}, {r['NOMBRES']}": r["DNI"]
                        for _, r in df_unicos_par.iterrows()
                    }
                    sel_par_lbl = st.selectbox(
                        "🔍 Busca por DNI, Apellidos o Nombres",
                        list(opciones_par.keys()),
                        key="par_buscar_alu",
                    )
                    dni_par = opciones_par[sel_par_lbl]
                    regs_alumna_par = df_alumnos[df_alumnos["DNI"] == dni_par]
                    row_par = regs_alumna_par.iloc[-1]

                    modulos_activos_par = regs_alumna_par[
                        regs_alumna_par["ESTADO_ACADEMICO"].isin(["EN CURSO", "POR INICIAR"])
                    ]
                    detalle_activos = [
                        f"{r['CURSO']} ({r['SECCION']} - {r['ESTADO_ACADEMICO']})"
                        for _, r in modulos_activos_par.iterrows()
                    ]
                    cel_par = str(row_par.get("CELULAR", "")).replace(".0", "").strip()

                    st.info(
                        f"👤 **{row_par['APELLIDOS']}, {row_par['NOMBRES']}** (DNI: `{dni_par}` | Cel: `{cel_par or 'S/N'}`)\n\n"
                        f"**Módulos actuales activos (se mantendrán activos):** "
                        f"{', '.join(detalle_activos) if detalle_activos else 'Ninguno activo'}"
                    )

                    par_curso = st.selectbox("1. Segundo Módulo / Curso en Paralelo", lista_cursos_catalogo, key="par_curso")
                    secs_par = cat_activos[cat_activos["CURSO"] == par_curso]
                    if not secs_par.empty:
                        op_sec_par = {
                            f"{r['SECCION']} [{r['ESTADO']}] — {r['TURNO']} ({r['DIAS']} | {r['HORARIO']}) - Prof. {r['DOCENTE'] or 'Por asignar'}": r
                            for _, r in secs_par.iterrows()
                        }
                        sel_s_par = st.selectbox("2. Selecciona la Sección del Módulo Paralelo", list(op_sec_par.keys()), key="par_sec")
                        d_s_par = op_sec_par[sel_s_par]
                        par_seccion = d_s_par["SECCION"]
                        par_turno = f"{d_s_par['TURNO']} ({d_s_par['DIAS']} | {d_s_par['HORARIO']})"
                        par_f_ini = parsear_fecha_segura(d_s_par.get("FECHA_INICIO")) or datetime.date.today()
                    else:
                        par_seccion = st.text_input("2. Sección (ej. A1, B1, C1)", key="par_sec_txt").strip().upper()
                        par_turno = st.text_input("Turno y Horario", key="par_turno_txt").strip().upper()
                        par_f_ini = datetime.date.today()

                    with st.form("form_modulo_paralelo", clear_on_submit=False):
                        pc1, pc2 = st.columns(2)
                        carreras_lista = ["COSMETOLOGIA", "COSMETRIA", "BARBERIA", "LIBRE"]
                        car_par_str = str(row_par["CARRERA"]).strip().upper()
                        idx_car_par = carreras_lista.index(car_par_str) if car_par_str in carreras_lista else 0
                        par_carrera = pc1.selectbox("Carrera / Modalidad de este Módulo", carreras_lista, index=idx_car_par)

                        frec_lista = ["MENSUAL", "TRIMESTRAL", "SEMESTRAL"]
                        frec_par_str = str(row_par.get("FRECUENCIA_PAGO", "MENSUAL")).strip().upper()
                        idx_frec_par = frec_lista.index(frec_par_str) if frec_par_str in frec_lista else 0
                        par_frecuencia = pc2.selectbox("Frecuencia de Pago", frec_lista, index=idx_frec_par)

                        pc3, pc4, pc5 = st.columns(3)
                        par_cuota = pc3.number_input("Cuota Pactada Módulo Paralelo (S/)", min_value=0.0, value=250.0, step=10.0)
                        default_meses_par = 7 if "BARBER" in normalizar_texto(par_curso) else 4
                        par_meses = pc4.number_input("Cuotas / Meses Base", min_value=1, value=default_meses_par, step=1)
                        par_fecha_inicio = pc5.date_input("Fecha Primer Pago / Inicio", value=par_f_ini)

                        if st.form_submit_button("✅ Registrar Módulo en Paralelo"):
                            if not par_seccion:
                                st.error("Indica la sección para el módulo en paralelo.")
                            else:
                                ya_lleva_activo = (
                                    (regs_alumna_par["CURSO"].map(normalizar_texto) == normalizar_texto(par_curso))
                                    & (regs_alumna_par["ESTADO_ACADEMICO"].isin(["EN CURSO", "POR INICIAR"]))
                                ).any()
                                if ya_lleva_activo:
                                    st.error(
                                        f"{row_par['APELLIDOS']}, {row_par['NOMBRES']} ya tiene activo el curso "
                                        f"**{par_curso}**. Si deseas cambiarle de módulo, usa '🎓 Alumno Antiguo (Pasa de Módulo)'."
                                    )
                                else:
                                    est_par_inicial = "POR INICIAR" if datetime.date.today() < par_fecha_inicio else "EN CURSO"
                                    nueva_fila_par = pd.DataFrame([{
                                        "DNI": dni_par,
                                        "APELLIDOS": row_par["APELLIDOS"],
                                        "NOMBRES": row_par["NOMBRES"],
                                        "CELULAR": cel_par,
                                        "CARRERA": par_carrera,
                                        "CURSO": par_curso,
                                        "SECCION": par_seccion,
                                        "TURNO": par_turno,
                                        "FECHA_INGRESO": datetime.date.today().strftime("%Y-%m-%d"),
                                        "ESTADO_ACADEMICO": est_par_inicial,
                                        "FRECUENCIA_PAGO": par_frecuencia,
                                        "CUOTA_PACTADA": float(par_cuota),
                                        "CUOTAS_A_PAGAR": int(par_meses),
                                        "FECHA_PRIMER_PAGO": par_fecha_inicio.strftime("%Y-%m-%d"),
                                    }])
                                    df_alu_upd = pd.concat([df_alumnos, nueva_fila_par], ignore_index=True)
                                    conn.update(worksheet="ALUMNOS", data=df_alu_upd)

                                    df_mod_upd = df_modulos.copy()
                                    if est_par_inicial == "EN CURSO":
                                        ya_en_mod = (
                                            not df_mod_upd.empty
                                            and (
                                                (df_mod_upd["DNI"] == dni_par)
                                                & (df_mod_upd["MODULO_LLEVADO"] == par_curso)
                                                & (df_mod_upd["ESTADO_MODULO"] == "EN CURSO")
                                            ).any()
                                        )
                                        if not ya_en_mod:
                                            fila_mod_par = pd.DataFrame([{
                                                "DNI": dni_par,
                                                "APELLIDOS": row_par["APELLIDOS"],
                                                "NOMBRES": row_par["NOMBRES"],
                                                "CARRERA": par_carrera,
                                                "MODULO_LLEVADO": par_curso,
                                                "ESTADO_MODULO": "EN CURSO",
                                                "FECHA_REGISTRO": datetime.date.today().strftime("%Y-%m-%d"),
                                            }])
                                            df_mod_upd = pd.concat([df_mod_upd, fila_mod_par], ignore_index=True)
                                            conn.update(worksheet="MODULOS_LLEVADOS", data=df_mod_upd)

                                    sincronizar_record_en_sheets(
                                        construir_record_academico(df_alu_upd, df_mod_upd, df_malla)
                                    )
                                    st.cache_data.clear()
                                    st.success(
                                        f"Módulo en paralelo registrado: {row_par['APELLIDOS']}, {row_par['NOMBRES']} "
                                        f"ahora lleva **{par_curso} ({par_seccion})** manteniendo su módulo anterior activo."
                                    )
                                    st.rerun()

        with st.expander("⏳ Ampliar Meses / Prórroga de Módulo Actual", expanded=False):
            if not df_alumnos.empty:
                opciones_ext = {
                    f"{r['DNI']} - {r['APELLIDOS']}, {r['NOMBRES']} | {r['CURSO']} ({r['SECCION']}) - {int(r['CUOTAS_A_PAGAR'])} meses": idx
                    for idx, r in df_alumnos.sort_values(["APELLIDOS", "NOMBRES"]).iterrows()
                }
                sel_ext_label = st.selectbox("Selecciona Alumno", list(opciones_ext.keys()), key="ext_alu")
                idx_ext = opciones_ext[sel_ext_label]
                row_ext = df_alumnos.loc[idx_ext]

                meses_act = int(row_ext["CUOTAS_A_PAGAR"])
                st.caption(f"Duración pactada actual en **{row_ext['CURSO']}**: **{meses_act} meses**.")
                meses_extra = st.number_input("Meses adicionales a sumar (+1, +2, +3...)", min_value=1, max_value=12, value=2, step=1)
                if st.button("✅ Aplicar Ampliación de Meses", key="btn_ext_meses"):
                    df_alu_upd = df_alumnos.copy()
                    nuevo_total = meses_act + int(meses_extra)
                    df_alu_upd.at[idx_ext, "CUOTAS_A_PAGAR"] = nuevo_total
                    conn.update(worksheet="ALUMNOS", data=df_alu_upd)
                    sincronizar_record_en_sheets(
                        construir_record_academico(df_alu_upd, df_modulos, df_malla)
                    )
                    st.cache_data.clear()
                    st.success(f"Duración actualizada de {meses_act} a {nuevo_total} meses para {row_ext['APELLIDOS']}, {row_ext['NOMBRES']}.")
                    st.rerun()

    with col_edit:
        with st.expander("✏️ Cambiar Estado Académico (Retiro / Culminado)"):
            if not df_alumnos.empty:
                opciones_alum = {
                    f"{r['DNI']} - {r['APELLIDOS']}, {r['NOMBRES']} ({r['CURSO']} - {r['SECCION']})": idx
                    for idx, r in df_alumnos.sort_values(["APELLIDOS", "NOMBRES"]).iterrows()
                }
                sel_edit = st.selectbox("Seleccionar Alumno", list(opciones_alum.keys()), key="edit_est_sel")
                nuevo_estado = st.selectbox("Nuevo Estado Académico", ["EN CURSO", "POR INICIAR", "RETIRADO", "CULMINADO", "EN RESERVA"], key="edit_est_val")
                if st.button("Actualizar Estado", key="btn_upd_est"):
                    df_alu_upd = df_alumnos.copy()
                    idx = opciones_alum[sel_edit]
                    df_alu_upd.at[idx, "ESTADO_ACADEMICO"] = nuevo_estado
                    conn.update(worksheet="ALUMNOS", data=df_alu_upd)
                    sincronizar_record_en_sheets(
                        construir_record_academico(df_alu_upd, df_modulos, df_malla)
                    )
                    st.cache_data.clear()
                    st.success("Estado académico actualizado.")
                    st.rerun()

        with st.expander("📚 Agregar Nueva Sección al Catálogo (LEY)"):
            cat_top1, cat_top2 = st.columns(2)
            opciones_cursos_cat = lista_cursos_catalogo + ["➕ NUEVO CURSO..."]
            sel_curso_cat = cat_top1.selectbox(
                "1. Curso",
                opciones_cursos_cat,
                key="cat_curso_sel",
            )
            c_turno = cat_top2.selectbox(
                "2. Turno (A=Mañana, B=Tarde, C=Noche)",
                ["MAÑANA", "TARDE", "NOCHE"],
                key="cat_turno_sel",
            )

            if sel_curso_cat == "➕ NUEVO CURSO...":
                c_curso_input = st.text_input(
                    "Escribe el nombre del nuevo curso",
                    key="cat_curso_nuevo_txt",
                ).strip().upper()
                mapa_norm = {normalizar_texto(c): c for c in lista_cursos_catalogo}
                c_curso = mapa_norm.get(normalizar_texto(c_curso_input), c_curso_input)
            else:
                c_curso = sel_curso_cat

            c_seccion, secs_ya_registradas = obtener_siguiente_seccion(df_catalogo, c_curso, c_turno)

            if c_curso:
                if secs_ya_registradas:
                    st.caption(
                        f"🔒 Secciones ya registradas en **{c_curso} ({c_turno})**: "
                        f"**{', '.join(secs_ya_registradas)}** → Siguiente correlativo bloqueado: **{c_seccion}**"
                    )
                else:
                    st.caption(
                        f"🆕 Sin secciones previas en **{c_curso} ({c_turno})** → Se asignará automáticamente: **{c_seccion}**"
                    )

            with st.form("form_nuevo_catalogo", clear_on_submit=True):
                cat_c1, cat_c2 = st.columns(2)
                cat_c1.text_input(
                    "Curso seleccionado",
                    value=c_curso if c_curso else "(Escribe el nombre del curso arriba)",
                    disabled=True,
                )
                cat_c2.text_input(
                    "Sección asignada (Automática y secuencial)",
                    value=c_seccion,
                    disabled=True,
                )

                cat_c3, cat_c4 = st.columns(2)
                c_dias = cat_c3.text_input("Días (ej. L - M - V, S - D)").strip().upper()
                c_horario = cat_c4.text_input("Horario (ej. 9 AM - 1:30 PM)").strip().upper()

                cat_c5, cat_c6 = st.columns(2)
                c_docente = cat_c5.text_input("Docente").strip().upper()
                c_ambiente = cat_c6.text_input("Ambiente / Piso (ej. 2PISO)").strip().upper()

                cat_f1, cat_f2 = st.columns(2)
                c_fecha_inicio = cat_f1.date_input("Fecha de Inicio del Curso", value=datetime.date.today())
                c_fecha_termino = cat_f2.date_input("Fecha de Término (opcional)", value=None)

                if st.form_submit_button(f"✅ Guardar Sección ({c_seccion})"):
                    if not c_curso:
                        st.error("Selecciona o escribe el nombre del Curso.")
                    else:
                        c_seccion_final, secs_actuales = obtener_siguiente_seccion(df_catalogo, c_curso, c_turno)
                        if c_seccion_final in secs_actuales:
                            st.error(f"La sección {c_seccion_final} ya existe para {c_curso}.")
                        else:
                            hoy_reg = datetime.date.today()
                            f_ini_str = c_fecha_inicio.strftime("%Y-%m-%d") if c_fecha_inicio else ""
                            f_fin_str = c_fecha_termino.strftime("%Y-%m-%d") if c_fecha_termino else ""
                            estado_inicial_sec = determinar_estado_catalogo(f_ini_str, f_fin_str, "", hoy_reg)
                            nueva_sec = pd.DataFrame([{
                                "CURSO": c_curso,
                                "SECCION": c_seccion_final,
                                "TURNO": c_turno,
                                "DIAS": c_dias,
                                "HORARIO": c_horario,
                                "DOCENTE": c_docente,
                                "AMBIENTE": c_ambiente,
                                "FECHA_INICIO": f_ini_str,
                                "FECHA_TERMINO": f_fin_str,
                                "ESTADO": estado_inicial_sec,
                            }])
                            df_cat_upd = pd.concat([df_catalogo, nueva_sec], ignore_index=True)
                            conn.update(worksheet="CATALOGO", data=df_cat_upd)
                            st.cache_data.clear()
                            st.success(f"Sección {c_curso} - {c_seccion_final} ({c_turno}) agregada como {estado_inicial_sec}.")
                            st.rerun()


with tab1:
    render_tab1()


# ==============================================================================
# PESTAÑA 2: ESTADO FINANCIERO (CON BUSCADOR POR DNI O APELLIDO)
# ==============================================================================
@_fragment
def render_tab2():
    recaudado_total = df_maestro["TOTAL_PAGADO"].sum()
    descuentos_total = df_maestro["TOTAL_DESCUENTOS"].sum()
    deuda_vencida_activos = df_maestro[df_maestro["ESTADO_ACADEMICO"] == "EN CURSO"]["SALDO_VENCIDO"].sum()
    saldo_futuro_activos = df_maestro[df_maestro["ESTADO_ACADEMICO"].isin(["EN CURSO", "POR INICIAR"])]["SALDO_RESTANTE_TOTAL"].sum()

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Recaudado", f"S/ {recaudado_total:,.2f}")
    k2.metric("Descuentos Aplicados", f"S/ {descuentos_total:,.2f}")
    k3.metric("Deuda Vencida (En Curso)", f"S/ {deuda_vencida_activos:,.2f}")
    k4.metric("Saldo Total por Cobrar", f"S/ {saldo_futuro_activos:,.2f}")

    st.divider()

    ff1, ff2, ff3, ff4 = st.columns([1.3, 1, 1, 0.9])
    busq_fin = normalizar_texto(
        ff1.text_input(
            "🔍 Buscar por DNI, Apellido o Nombre",
            placeholder="Ej: 62704126 o Ccasa...",
            key="fin_busq",
        )
    )
    sel_fin = ff2.selectbox(
        "Estado Financiero",
        ["TODOS", "AL DÍA", "ATRASADO", "ADELANTADO", "MATRICULADO", "RETIRADO"],
        key="fin_estado",
    )
    sel_curso_fin = ff3.selectbox("Curso", ["TODOS"] + lista_cursos_catalogo, key="fin_curso")

    if sel_curso_fin != "TODOS":
        secs_fin = ["TODAS"] + sorted(
            set(
                cat_activos[cat_activos["CURSO"] == sel_curso_fin]["SECCION"].tolist()
                + df_maestro[df_maestro["CURSO"] == sel_curso_fin]["SECCION"].tolist()
            )
        )
    else:
        secs_fin = ["TODAS"] + sorted(
            set(cat_activos["SECCION"].tolist() + df_maestro["SECCION"].tolist())
        )
    sel_sec_fin = ff4.selectbox("Sección", secs_fin, key="fin_sec")

    df_fin_view = df_maestro
    if busq_fin:
        df_fin_view = df_fin_view[df_fin_view["_BUSQ_INDEX"].str.contains(busq_fin, regex=False, na=False)]
    if sel_fin != "TODOS":
        df_fin_view = df_fin_view[df_fin_view["ESTADO_FINANCIERO"] == sel_fin]
    if sel_curso_fin != "TODOS":
        df_fin_view = df_fin_view[df_fin_view["CURSO"] == sel_curso_fin]
    if sel_sec_fin != "TODAS":
        df_fin_view = df_fin_view[df_fin_view["SECCION"] == sel_sec_fin]

    cols_fin = [
        "DNI", "APELLIDOS", "NOMBRES", "CARRERA", "CURSO", "SECCION",
        "CUOTA_PACTADA", "CUOTAS_A_PAGAR", "CUOTAS_VENCIDAS",
        "CUOTAS_PAGADAS", "CUOTAS_PENDIENTES", "DEUDA_EXIGIBLE",
        "TOTAL_PAGADO", "TOTAL_DESCUENTOS", "SALDO_VENCIDO",
        "SALDO_RESTANTE_TOTAL", "ESTADO_FINANCIERO",
    ]
    st.dataframe(
        aplicar_estilo_estados(df_fin_view[cols_fin]),
        use_container_width=True,
        hide_index=True,
    )


with tab2:
    render_tab2()


# ==============================================================================
# PESTAÑA 3: REGISTRAR PAGOS (CON BUSCADOR POR DNI O APELLIDO EN HISTORIAL)
# ==============================================================================
@_fragment
def render_tab3():
    st.subheader("Nuevo Registro de Pago o Abono")

    if df_maestro.empty:
        st.warning("No hay alumnos registrados todavía.")
    else:
        opciones_pago = {
            f"{r['DNI']} - {r['APELLIDOS']}, {r['NOMBRES']} | {r['CURSO']} ({r['SECCION']})": idx
            for idx, r in df_maestro.sort_values(["APELLIDOS", "NOMBRES"]).iterrows()
        }
        sel_alum_pago = st.selectbox("Selecciona el Alumno (DNI - Apellidos y Nombres)", list(opciones_pago.keys()), key="pago_sel_alu")
        idx_sel_pago = opciones_pago[sel_alum_pago]
        info_alum = df_maestro.loc[idx_sel_pago]
        dni_sel = info_alum["DNI"]

        i1, i2, i3, i4 = st.columns(4)
        i1.info(f"**Cuota Pactada:** S/ {float(info_alum['CUOTA_PACTADA']):.2f}")
        i2.info(f"**Cuotas Completadas:** {int(info_alum['CUOTAS_PAGADAS'])} / {int(info_alum['CUOTAS_A_PAGAR'])}")
        i3.info(f"**Saldo Vencido:** S/ {float(info_alum['SALDO_VENCIDO']):.2f}")
        i4.info(f"**Estado Actual:** {info_alum['ESTADO_FINANCIERO']}")

        with st.form("form_registrar_pago", clear_on_submit=True):
            p1, p2, p3, p4 = st.columns(4)
            p_fecha = p1.date_input("Fecha del Pago", value=datetime.date.today())
            p_metodo = p2.selectbox("Método de Pago", ["DIGITAL", "EFECTIVO"])
            p_monto = p3.number_input("Monto Efectivo Pagado (S/)", min_value=0.0, value=float(info_alum["CUOTA_PACTADA"]), step=10.0)
            p_descuento = p4.number_input("Descuento Otorgado (S/)", min_value=0.0, value=0.0, step=10.0)
            p_concepto = st.text_input("Concepto / Observación (ej. ADELANTO, CUOTA 2, PAGO CON DESCUENTO)").strip().upper()

            if st.form_submit_button("✅ Registrar Pago"):
                if p_monto <= 0 and p_descuento <= 0:
                    st.error("Ingresa un monto pagado o un descuento mayor a S/ 0.00.")
                else:
                    es_previo_inicio = (
                        info_alum["_FECHA_INICIO_CURSO"] is not None
                        and p_fecha < info_alum["_FECHA_INICIO_CURSO"]
                    )
                    curso_label = str(info_alum["CURSO"]).strip().upper()
                    concepto_default = (
                        f"ADELANTO {curso_label} - SEPARACION DE VACANTE"
                        if es_previo_inicio
                        else f"CUOTA {curso_label}"
                    )
                    # Si la alumna tiene más de 1 módulo y el concepto no menciona el curso, lo etiquetamos
                    cant_mod_alumna = (df_maestro["DNI"] == dni_sel).sum()
                    if p_concepto:
                        if cant_mod_alumna > 1 and normalizar_texto(curso_label) not in normalizar_texto(p_concepto):
                            concepto_final = f"{p_concepto} ({curso_label})"
                        else:
                            concepto_final = p_concepto
                    else:
                        concepto_final = concepto_default

                    nueva_fila = pd.DataFrame([{
                        "FECHA": p_fecha.strftime("%Y-%m-%d"),
                        "DNI": dni_sel,
                        "APELLIDOS": info_alum["APELLIDOS"],
                        "NOMBRES": info_alum["NOMBRES"],
                        "METODO": p_metodo,
                        "MONTO_PAGADO": float(p_monto),
                        "DESCUENTO": float(p_descuento),
                        "CONCEPTO": concepto_final,
                    }])
                    cols_pagos_save = [c for c in df_pagos.columns if c != "_BUSQ_INDEX"]
                    df_pagos_upd = pd.concat([df_pagos[cols_pagos_save], nueva_fila], ignore_index=True)
                    conn.update(worksheet="PAGOS", data=df_pagos_upd)
                    st.cache_data.clear()
                    st.success(
                        f"Pago registrado para {info_alum['APELLIDOS']}, {info_alum['NOMBRES']} "
                        f"(Pagado: S/ {p_monto:.2f} | Descuento: S/ {p_descuento:.2f})."
                    )
                    st.rerun()

    st.divider()
    st.subheader("Historial de Movimientos Recientes")

    if not df_pagos.empty:
        bp1, bp2 = st.columns([1.4, 2.6])
        busq_pagos = normalizar_texto(
            bp1.text_input(
                "🔍 Buscar pagos por DNI, Apellido o Nombre",
                placeholder="Ej: 72422582 o Marin...",
                key="pagos_hist_busq",
            )
        )

        df_pagos_vis = df_pagos
        if busq_pagos:
            df_pagos_vis = df_pagos_vis[df_pagos_vis["_BUSQ_INDEX"].str.contains(busq_pagos, regex=False, na=False)]
            total_p_busq = df_pagos_vis["MONTO_PAGADO"].sum()
            total_d_busq = df_pagos_vis["DESCUENTO"].sum()
            bp2.info(
                f"📊 **Resultados encontrados:** {len(df_pagos_vis)} pago(s) | "
                f"**Total Pagado:** S/ {total_p_busq:,.2f} | "
                f"**Descuentos:** S/ {total_d_busq:,.2f} | "
                f"**Total Cubierto:** S/ {(total_p_busq + total_d_busq):,.2f}"
            )

        cols_pagos_vis = [
            c for c in ["FECHA", "DNI", "APELLIDOS", "NOMBRES", "METODO", "MONTO_PAGADO", "DESCUENTO", "CONCEPTO"]
            if c in df_pagos_vis.columns
        ]
        st.dataframe(df_pagos_vis[cols_pagos_vis].iloc[::-1], use_container_width=True, hide_index=True)


with tab3:
    render_tab3()


# ==============================================================================
# PESTAÑA 4: RÉCORD ACADÉMICO Y MÓDULOS LLEVADOS / FALTANTES
# ==============================================================================
@_fragment
def render_tab4():
    st.subheader("Récord Académico por Alumno (Módulos Llevados y Faltantes)")

    df_rec_carreras = df_record[df_record["CARRERA"] != "LIBRE"]
    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Alumnos de Carrera", len(df_rec_carreras))
    r2.metric("Módulos Culminados (Total)", int(df_record["CANT_CULMINADOS"].sum()))
    prom_av = int(round(df_rec_carreras["AVANCE_NUM"].mean())) if not df_rec_carreras.empty else 0
    r3.metric("Avance Promedio Carreras", f"{prom_av}%")
    prox_egreso = len(df_rec_carreras[df_rec_carreras["AVANCE_NUM"] >= 75])
    r4.metric("Próximos a Egresar (≥75%)", prox_egreso)

    st.divider()

    m1, m2, m3 = st.columns(3)
    carreras_mod = ["TODAS", "COSMETOLOGIA", "COSMETRIA", "BARBERIA", "LIBRE"]
    sel_car_mod = m1.selectbox("Filtrar por Carrera", carreras_mod, key="mod_car")
    busq_mod = normalizar_texto(m2.text_input("Buscar Alumno por Apellidos, Nombres o DNI", key="mod_busq"))
    solo_con_faltantes = m3.selectbox(
        "Filtro de Avance",
        ["TODOS", "CON MÓDULOS FALTANTES", "COMPLETADOS (100%)"],
        key="mod_est",
    )

    df_rec_view = df_record
    if sel_car_mod != "TODAS":
        df_rec_view = df_rec_view[df_rec_view["CARRERA"] == sel_car_mod]
    if busq_mod:
        df_rec_view = df_rec_view[df_rec_view["_BUSQ_INDEX"].str.contains(busq_mod, regex=False, na=False)]
    if solo_con_faltantes == "CON MÓDULOS FALTANTES":
        df_rec_view = df_rec_view[df_rec_view["CANT_FALTANTES"] > 0]
    elif solo_con_faltantes == "COMPLETADOS (100%)":
        df_rec_view = df_rec_view[df_rec_view["AVANCE_NUM"] >= 100]

    cols_rec_vista = [
        "DNI", "APELLIDOS", "NOMBRES", "CARRERA", "CURSO_ACTUAL", "SECCION",
        "ESTADO_ACADEMICO", "MESES_PACTADOS", "CANT_CULMINADOS",
        "TOTAL_MODULOS_CARRERA", "CANT_FALTANTES", "AVANCE_PORCENTAJE",
        "MODULOS_CULMINADOS", "MODULOS_FALTANTES",
    ]
    st.dataframe(
        aplicar_estilo_estados(df_rec_view[cols_rec_vista]),
        use_container_width=True,
        hide_index=True,
    )

    st.divider()

    col_ficha, col_reg_mod = st.columns([1.3, 1])

    with col_ficha:
        st.markdown("**🔍 Ficha Individual de Récord Académico**")
        if not df_record.empty:
            opciones_ficha = {
                f"{r['DNI']} - {r['APELLIDOS']}, {r['NOMBRES']} ({r['CARRERA']})": r["DNI"]
                for _, r in df_record.sort_values(["APELLIDOS", "NOMBRES"]).iterrows()
            }
            sel_ficha_lbl = st.selectbox("Consultar Récord Detallado de:", list(opciones_ficha.keys()), key="ficha_alu")
            dni_ficha = opciones_ficha[sel_ficha_lbl]
            rec_alu = df_record[df_record["DNI"] == dni_ficha].iloc[0]

            fc1, fc2, fc3 = st.columns(3)
            fc1.info(f"**Carrera:** {rec_alu['CARRERA']}")
            fc2.info(f"**Avance:** {rec_alu['CANT_CULMINADOS']} / {rec_alu['TOTAL_MODULOS_CARRERA']} ({rec_alu['AVANCE_PORCENTAJE']})")
            fc3.info(f"**Meses Pactados:** {rec_alu['MESES_PACTADOS']} meses")

            car_ficha_n = normalizar_texto(rec_alu["CARRERA"])
            malla_alu = df_malla[df_malla["CARRERA"].map(normalizar_texto) == car_ficha_n]["MODULO_OBLIGATORIO"].tolist()

            culm_set = {normalizar_texto(x) for x in rec_alu["MODULOS_CULMINADOS"].split(" / ") if x != "NINGUNO"}
            ec_set = {normalizar_texto(x) for x in rec_alu["MODULOS_EN_CURSO"].split(" / ") if x != "NINGUNO"}

            if malla_alu:
                detalle_malla = []
                for idx_m, mod_name in enumerate(malla_alu, start=1):
                    mn = normalizar_texto(mod_name)
                    if mn in culm_set:
                        sit = "✅ CULMINADO"
                    elif mn in ec_set:
                        sit = "🟡 EN CURSO"
                    else:
                        sit = "⬜ FALTA POR LLEVAR"
                    detalle_malla.append({
                        "N°": idx_m,
                        "MÓDULO OBLIGATORIO": mod_name,
                        "SITUACIÓN": sit,
                    })
                st.dataframe(pd.DataFrame(detalle_malla), use_container_width=True, hide_index=True)
            else:
                st.info(
                    f"Modalidad **CURSO LIBRE**: curso actual **{rec_alu['CURSO_ACTUAL']}** "
                    f"({rec_alu['ESTADO_ACADEMICO']}) — {rec_alu['MESES_PACTADOS']} meses pactados."
                )

    with col_reg_mod:
        st.markdown("**➕ Registrar Módulo Llevado / Culminado**")
        if not df_record.empty:
            opciones_mod_alu = {
                f"{r['DNI']} - {r['APELLIDOS']}, {r['NOMBRES']} ({r['CARRERA']})": r
                for _, r in df_record.sort_values(["APELLIDOS", "NOMBRES"]).iterrows()
            }
            sel_alu_mod = st.selectbox("Alumno", list(opciones_mod_alu.keys()), key="sel_alu_mod")
            row_alu_mod = opciones_mod_alu[sel_alu_mod]

            with st.form("form_agregar_modulo", clear_on_submit=True):
                mod_elegido = st.selectbox("Módulo Llevado", MODULOS_CARRERA_BASE)
                mod_otro = st.text_input("O escribe otro nombre de módulo (si no está en la lista)").strip().upper()
                mod_estado = st.selectbox("Estado del Módulo", ["CULMINADO", "EN CURSO"])
                mod_fecha = st.date_input("Fecha de Registro / Culminación", value=datetime.date.today())

                if st.form_submit_button("✅ Guardar en Récord"):
                    nombre_final_mod = mod_otro if mod_otro else mod_elegido
                    ya_existe = False
                    if not df_modulos.empty:
                        ya_existe = (
                            (df_modulos["DNI"] == row_alu_mod["DNI"])
                            & (df_modulos["MODULO_LLEVADO"] == nombre_final_mod)
                            & (df_modulos["ESTADO_MODULO"] == mod_estado)
                        ).any()

                    if ya_existe:
                        st.warning(f"El módulo {nombre_final_mod} ({mod_estado}) ya está registrado para este alumno.")
                    else:
                        nueva_fila_mod = pd.DataFrame([{
                            "DNI": row_alu_mod["DNI"],
                            "APELLIDOS": row_alu_mod["APELLIDOS"],
                            "NOMBRES": row_alu_mod["NOMBRES"],
                            "CARRERA": row_alu_mod["CARRERA"],
                            "MODULO_LLEVADO": nombre_final_mod,
                            "ESTADO_MODULO": mod_estado,
                            "FECHA_REGISTRO": mod_fecha.strftime("%Y-%m-%d"),
                        }])
                        df_mod_upd = pd.concat([df_modulos, nueva_fila_mod], ignore_index=True)
                        conn.update(worksheet="MODULOS_LLEVADOS", data=df_mod_upd)
                        sincronizar_record_en_sheets(
                            construir_record_academico(df_alumnos, df_mod_upd, df_malla)
                        )
                        st.cache_data.clear()
                        st.success(f"Módulo {nombre_final_mod} ({mod_estado}) agregado a {row_alu_mod['APELLIDOS']}, {row_alu_mod['NOMBRES']}.")
                        st.rerun()


with tab4:
    render_tab4()


# ==============================================================================
# PESTAÑA 5: CURSOS DISPONIBLES Y MALLAS DE CARRERAS
# ==============================================================================
@_fragment
def render_tab5():
    st.subheader("Oferta de Cursos y Secciones Disponibles")

    if not df_catalogo.empty:
        alu_vigentes = df_maestro[df_maestro["ESTADO_ACADEMICO"].isin(["EN CURSO", "POR INICIAR"])]
        conteo_sec = (
            alu_vigentes.groupby(["CURSO", "SECCION"], as_index=False)
            .agg(ALUMNOS_INSCRITOS=("DNI", "count"))
        )
        df_oferta = df_catalogo.merge(conteo_sec, on=["CURSO", "SECCION"], how="left")
        df_oferta["ALUMNOS_INSCRITOS"] = df_oferta["ALUMNOS_INSCRITOS"].fillna(0).astype(int)

        o1, o2, o3 = st.columns(3)
        filtro_est_cat = o1.selectbox(
            "Estado de Sección",
            ["DISPONIBLES (ACTIVO + PROGRAMADO)", "TODOS", "ACTIVO", "PROGRAMADO", "TERMINADO"],
            key="oferta_est",
        )
        filtro_turno_cat = o2.selectbox(
            "Turno",
            ["TODOS", "MAÑANA", "TARDE", "NOCHE"],
            key="oferta_turno",
        )
        busq_curso_cat = normalizar_texto(o3.text_input("Buscar Curso o Docente", key="oferta_busq"))

        if filtro_est_cat == "DISPONIBLES (ACTIVO + PROGRAMADO)":
            df_oferta = df_oferta[df_oferta["ESTADO"].isin(["ACTIVO", "PROGRAMADO"])]
        elif filtro_est_cat != "TODOS":
            df_oferta = df_oferta[df_oferta["ESTADO"] == filtro_est_cat]

        if filtro_turno_cat != "TODOS":
            df_oferta = df_oferta[df_oferta["TURNO"] == filtro_turno_cat]

        if busq_curso_cat:
            idx_cat_busq = construir_indice_busqueda(df_oferta, ["CURSO", "DOCENTE"])
            df_oferta = df_oferta[idx_cat_busq.str.contains(busq_curso_cat, regex=False, na=False)]

        cols_oferta = [
            "CURSO", "SECCION", "TURNO", "DIAS", "HORARIO", "DOCENTE",
            "AMBIENTE", "FECHA_INICIO", "FECHA_TERMINO", "ALUMNOS_INSCRITOS", "ESTADO",
        ]
        st.dataframe(
            aplicar_estilo_estados(df_oferta[cols_oferta]),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No hay cursos registrados en CATALOGO todavía.")

    st.divider()
    st.subheader("Carreras Técnicas y Módulos Obligatorios")

    mc1, mc2, mc3, mc4 = st.columns(4)
    n_cosmeto = len(df_malla[df_malla["CARRERA"] == "COSMETOLOGIA"])
    n_cosmetria = len(df_malla[df_malla["CARRERA"] == "COSMETRIA"])
    mc1.info(f"**COSMETOLOGÍA**\n\n{n_cosmeto} módulos obligatorios")
    mc2.info(f"**COSMETRÍA**\n\n{n_cosmetria} módulos obligatorios")
    mc3.info("**BARBERÍA**\n\n7 meses base (+2 o +3 meses prórroga)")
    mc4.info("**CURSO LIBRE**\n\nMódulo independiente (sin malla)")

    sel_malla_car = st.selectbox(
        "Ver Malla Curricular de:",
        ["TODAS", "COSMETOLOGIA", "COSMETRIA", "BARBERIA"],
        key="malla_ver_car",
    )
    df_malla_vis = df_malla if sel_malla_car == "TODAS" else df_malla[df_malla["CARRERA"] == sel_malla_car]
    st.dataframe(aplicar_estilo_estados(df_malla_vis), use_container_width=True, hide_index=True)

    if tiene_hoja_malla:
        with st.expander("➕ Agregar Módulo Obligatorio a una Carrera"):
            with st.form("form_agregar_malla", clear_on_submit=True):
                mm1, mm2, mm3 = st.columns(3)
                m_car_nueva = mm1.selectbox("Carrera", ["COSMETOLOGIA", "COSMETRIA", "BARBERIA"])
                m_mod_nuevo = mm2.text_input("Nombre del Módulo Obligatorio").strip().upper()
                m_dur_nueva = mm3.number_input("Duración Base (meses)", min_value=1, max_value=24, value=3)
                m_obs_nueva = st.text_input("Observación", value="Módulo obligatorio de carrera").strip()

                if st.form_submit_button("✅ Guardar en Malla Curricular"):
                    if not m_mod_nuevo:
                        st.error("Escribe el nombre del módulo.")
                    else:
                        nueva_malla_row = pd.DataFrame([{
                            "CARRERA": m_car_nueva,
                            "MODULO_OBLIGATORIO": m_mod_nuevo,
                            "DURACION_MESES_BASE": int(m_dur_nueva),
                            "OBSERVACION": m_obs_nueva,
                        }])
                        df_malla_upd = pd.concat([df_malla, nueva_malla_row], ignore_index=True)
                        conn.update(worksheet="MALLA_CARRERAS", data=df_malla_upd)
                        sincronizar_record_en_sheets(
                            construir_record_academico(df_alumnos, df_modulos, df_malla_upd)
                        )
                        st.cache_data.clear()
                        st.success(f"Módulo {m_mod_nuevo} agregado a {m_car_nueva}.")
                        st.rerun()


with tab5:
    render_tab5()
