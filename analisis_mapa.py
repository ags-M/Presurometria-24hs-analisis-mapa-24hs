"""Núcleo de análisis de MAPA 24hs.

Toda la lógica clínica vive acá y es utilizada por ``interfaz_mapa.py``.
"""

from __future__ import annotations

import json
import os

import pandas as pd
from matplotlib.figure import Figure

RAIZ_PROYECTO = os.path.dirname(os.path.abspath(__file__))
CARPETA_INFORMES = os.path.join(RAIZ_PROYECTO, "informes")

CAMPOS_PACIENTE = [
    "Nombre",
    "Apellido",
    "Edad",
    "Sexo",
    "Fecha estudio",
    "Medico",
    "Condiciones",
    "Medicacion",
    "Hora inicio sueño",
    "Hora fin sueño",
]

# Campos que muestra el formulario de "Nuevo estudio" (equivalen al paciente.json)
CAMPOS_FORM = [
    "nombre",
    "apellido",
    "edad",
    "sexo",
    "fecha_estudio",
    "medico_solicitante",
    "condiciones",
    "medicacion_actual",
    "motivo_estudio",
    "observaciones",
    "intervalo_medicion_min",
    "hora_inicio_sueno",
    "hora_fin_sueno",
]

VALORES_PREDETERMINADOS = {
    "Nombre": "",
    "Apellido": "",
    "Edad": "",
    "Sexo": "",
    "Fecha estudio": "",
    "Medico": "",
    "Condiciones": "",
    "Medicacion": "",
    "Hora inicio sueño": "22:00",
    "Hora fin sueño": "06:00",
}


def _texto(valor, defecto="") -> str:
    """Convierte un valor de CSV/JSON a texto, tratando NaN como vacío."""
    if valor is None:
        return defecto
    try:
        if pd.isna(valor):
            return defecto
    except (TypeError, ValueError):
        pass
    return str(valor)


def datos_paciente_vacios() -> dict:
    """Devuelve un diccionario de paciente con los campos conocidos."""
    return dict(VALORES_PREDETERMINADOS)


def leer_planilla(ruta: str) -> tuple[dict, pd.DataFrame]:
    """Lee ``planilla_paciente.csv`` (metadatos + bloque MEDICIONES)."""
    planilla = pd.read_csv(ruta, header=None)
    if "MEDICIONES" not in set(planilla[0].dropna()):
        raise ValueError("El CSV no contiene la fila separadora 'MEDICIONES'.")

    fila_mediciones = planilla[planilla[0] == "MEDICIONES"].index[0]
    crudos = planilla.iloc[:fila_mediciones]
    datos = datos_paciente_vacios()
    for clave, valor in zip(crudos[0], crudos[1]):
        clave = _texto(clave)
        if clave in datos:
            datos[clave] = _texto(valor)

    mediciones = planilla.iloc[fila_mediciones + 1 :].copy()
    mediciones.columns = mediciones.iloc[0]
    mediciones = mediciones.iloc[1:].reset_index(drop=True)
    return datos, normalizar_mediciones(mediciones)


def leer_mediciones_csv(ruta: str) -> pd.DataFrame:
    """Lee un CSV de solo mediciones (Hora, Sistolica, Diastolica, Glucemia)."""
    return normalizar_mediciones(pd.read_csv(ruta))


def normalizar_mediciones(df: pd.DataFrame) -> pd.DataFrame:
    """Garantiza las columnas que usa el análisis y limpia los valores."""
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    for columna in ["Sistolica", "Diastolica", "Glucemia"]:
        if columna not in df.columns:
            df[columna] = pd.NA
        df[columna] = pd.to_numeric(df[columna], errors="coerce")
    if "Hora" not in df.columns:
        raise ValueError("Falta la columna 'Hora' en las mediciones.")
    df["Hora"] = df["Hora"].astype(str).str.strip()
    return df


def aplicar_json(datos: dict, ruta_json: str) -> dict:
    """Superpone los datos de ``paciente.json`` sobre un dict de paciente."""
    with open(ruta_json, "r", encoding="utf-8") as archivo:
        contenido = json.load(archivo)

    resultado = dict(datos)
    paciente = contenido.get("paciente", {})
    clinica = contenido.get("clinica", {})
    configuracion = contenido.get("configuracion", {})

    mapeo = {
        "nombre": "Nombre",
        "apellido": "Apellido",
        "edad": "Edad",
        "sexo": "Sexo",
        "fecha_estudio": "Fecha estudio",
        "medico_solicitante": "Medico",
    }
    for clave_json, clave in mapeo.items():
        if clave_json in paciente:
            resultado[clave] = _texto(paciente[clave_json])

    if "condiciones" in clinica:
        condiciones = clinica["condiciones"]
        resultado["Condiciones"] = (
            "; ".join(str(c) for c in condiciones)
            if isinstance(condiciones, list)
            else _texto(condiciones)
        )
    if "medicacion_actual" in clinica:
        resultado["Medicacion"] = _texto(clinica["medicacion_actual"])
    if "medicacion" in clinica:
        resultado["Medicacion"] = _texto(clinica["medicacion"])
    if "hora_inicio_sueno" in configuracion:
        resultado["Hora inicio sueño"] = _texto(configuracion["hora_inicio_sueno"])
    if "hora_fin_sueno" in configuracion:
        resultado["Hora fin sueño"] = _texto(configuracion["hora_fin_sueno"])
    return resultado


def form_vacio() -> dict:
    """Formulario vacío con los valores iniciales del paciente.json."""
    return {
        "nombre": "",
        "apellido": "",
        "edad": "",
        "sexo": "",
        "fecha_estudio": "",
        "medico_solicitante": "",
        "condiciones": "",
        "medicacion_actual": "",
        "motivo_estudio": "",
        "observaciones": "",
        "intervalo_medicion_min": "30",
        "hora_inicio_sueno": "22:00",
        "hora_fin_sueno": "06:00",
    }


def a_datos_analisis(form: dict) -> dict:
    """Convierte los campos del formulario al dict que usa el análisis."""
    return {
        "Nombre": _texto(form.get("nombre")),
        "Apellido": _texto(form.get("apellido")),
        "Edad": _texto(form.get("edad")),
        "Sexo": _texto(form.get("sexo")),
        "Fecha estudio": _texto(form.get("fecha_estudio")),
        "Medico": _texto(form.get("medico_solicitante")),
        "Condiciones": _texto(form.get("condiciones")),
        "Medicacion": _texto(form.get("medicacion_actual")),
        "Motivo": _texto(form.get("motivo_estudio")),
        "Observaciones": _texto(form.get("observaciones")),
        "Hora inicio sueño": _texto(form.get("hora_inicio_sueno"), "22:00"),
        "Hora fin sueño": _texto(form.get("hora_fin_sueno"), "06:00"),
    }


def datos_a_form(datos: dict) -> dict:
    """Convierte un dict interno (o el de una planilla) a campos del formulario."""
    condiciones = _texto(datos.get("Condiciones", datos.get("condiciones")))
    partes = [p.strip() for p in condiciones.replace("\n", ";").split(";") if p.strip()]
    return {
        "nombre": _texto(datos.get("Nombre", datos.get("nombre"))),
        "apellido": _texto(datos.get("Apellido", datos.get("apellido"))),
        "edad": _texto(datos.get("Edad", datos.get("edad"))),
        "sexo": _texto(datos.get("Sexo", datos.get("sexo"))),
        "fecha_estudio": _texto(datos.get("Fecha estudio", datos.get("fecha_estudio"))),
        "medico_solicitante": _texto(datos.get("Medico", datos.get("medico_solicitante"))),
        "condiciones": "; ".join(partes),
        "medicacion_actual": _texto(
            datos.get("Medicacion", datos.get("medicacion_actual"))
        ),
        "motivo_estudio": _texto(datos.get("Motivo", datos.get("motivo_estudio"))),
        "observaciones": _texto(datos.get("Observaciones", datos.get("observaciones"))),
        "intervalo_medicion_min": _texto(
            datos.get("intervalo_medicion_min"), "30"
        ),
        "hora_inicio_sueno": _texto(
            datos.get("Hora inicio sueño", datos.get("hora_inicio_sueno")), "22:00"
        ),
        "hora_fin_sueno": _texto(
            datos.get("Hora fin sueño", datos.get("hora_fin_sueno")), "06:00"
        ),
    }


def leer_json_form(ruta: str) -> dict:
    """Lee un paciente.json (el de plantilla o el de un estudio) y lo devuelve
    como campos planos para cargar en el formulario."""
    with open(ruta, "r", encoding="utf-8") as archivo:
        contenido = json.load(archivo)
    if "paciente" in contenido:
        plano = {}
        for clave, valor in contenido.items():
            if isinstance(valor, dict):
                plano.update(valor)
            else:
                plano[clave] = valor
        for clave, valor in plano.items():
            if isinstance(valor, list):
                plano[clave] = "; ".join(str(item) for item in valor)
        return datos_a_form(plano)
    return datos_a_form(contenido)


def nombre_archivo_estudio(datos: dict) -> tuple[str, str]:
    """Devuelve (nombre sin espacios, fecha sin guiones) para los archivos."""
    nombre = f"{_texto(datos.get('Nombre'))} {_texto(datos.get('Apellido'))}".strip()
    fecha = _texto(datos.get("Fecha estudio")).replace("-", "")
    return nombre.replace(" ", ""), fecha


def guardar_snapshot(form: dict, df: pd.DataFrame, carpeta: str = CARPETA_INFORMES) -> dict:
    """Guarda una copia del formulario y de las mediciones junto al estudio."""
    os.makedirs(carpeta, exist_ok=True)
    nombre, fecha = nombre_archivo_estudio(a_datos_analisis(form))
    sufijo = f"{nombre}_{fecha}" if nombre or fecha else "estudio"

    condiciones = [
        parte.strip()
        for parte in _texto(form.get("condiciones")).replace("\n", ";").split(";")
        if parte.strip()
    ]
    try:
        intervalo = int(_texto(form.get("intervalo_medicion_min"), "30"))
    except ValueError:
        intervalo = 30

    instantanea = {
        "paciente": {
            "nombre": _texto(form.get("nombre")),
            "apellido": _texto(form.get("apellido")),
            "edad": _texto(form.get("edad")),
            "sexo": _texto(form.get("sexo")),
            "fecha_estudio": _texto(form.get("fecha_estudio")),
            "medico_solicitante": _texto(form.get("medico_solicitante")),
        },
        "clinica": {
            "condiciones": condiciones,
            "medicacion_actual": _texto(form.get("medicacion_actual")),
            "motivo_estudio": _texto(form.get("motivo_estudio")),
            "observaciones": _texto(form.get("observaciones")),
        },
        "configuracion": {
            "intervalo_medicion_min": intervalo,
            "hora_inicio_sueno": _texto(form.get("hora_inicio_sueno"), "22:00"),
            "hora_fin_sueno": _texto(form.get("hora_fin_sueno"), "06:00"),
        },
    }

    ruta_json = os.path.join(carpeta, f"paciente_{sufijo}.json")
    ruta_csv = os.path.join(carpeta, f"mediciones_{sufijo}.csv")
    with open(ruta_json, "w", encoding="utf-8") as archivo:
        json.dump(instantanea, archivo, ensure_ascii=False, indent=2)
    df.to_csv(ruta_csv, index=False)
    return {"ruta_json": ruta_json, "ruta_csv": ruta_csv}


def calcular_metricas(df: pd.DataFrame, inicio_sueno: str, fin_sueno: str) -> dict:
    """Calcula medianas, patrón de dipping, carga hipertensiva y variabilidad."""
    horas = pd.to_datetime(df["Hora"], format="%H:%M", errors="coerce")
    h_ini = pd.to_datetime(inicio_sueno, format="%H:%M").time()
    h_fin = pd.to_datetime(fin_sueno, format="%H:%M").time()

    es_noche = horas.dt.time.apply(lambda t: (t >= h_ini) or (t < h_fin))
    noche = df[es_noche]
    dia = df[~es_noche]

    mediana_sys_24h = df["Sistolica"].median()
    mediana_dia_24h = df["Diastolica"].median()
    media_sys_dia = dia["Sistolica"].mean()
    media_dia_dia = dia["Diastolica"].mean()
    media_sys_noche = noche["Sistolica"].mean()
    media_dia_noche = noche["Diastolica"].mean()

    dip_sys = ((media_sys_dia - media_sys_noche) / media_sys_dia) * 100
    if 10 <= dip_sys <= 20:
        patron = "Dipper (Descenso normal)"
    elif dip_sys < 10:
        patron = "Non-Dipper (Descenso insuficiente - Riesgo CV aumentado)"
    elif dip_sys > 20:
        patron = "Extreme Dipper (Descenso excesivo)"
    else:
        patron = "Riser (Ascenso nocturno - Riesgo CV muy alto)"

    metricas = {
        "mediana_sys_24h": mediana_sys_24h,
        "mediana_dia_24h": mediana_dia_24h,
        "media_sys_dia": media_sys_dia,
        "media_dia_dia": media_dia_dia,
        "media_sys_noche": media_sys_noche,
        "media_dia_noche": media_dia_noche,
        "dip_sys": dip_sys,
        "patron": patron,
        "carga_sys_dia": (dia["Sistolica"] > 140).mean() * 100,
        "carga_dia_dia": (dia["Diastolica"] > 90).mean() * 100,
        "carga_sys_noche": (noche["Sistolica"] > 120).mean() * 100,
        "carga_dia_noche": (noche["Diastolica"] > 70).mean() * 100,
        "sd_sys_24h": df["Sistolica"].std(),
        "presion_pulso": mediana_sys_24h - mediana_dia_24h,
        "max_sys": df["Sistolica"].max(),
        "cantidad": len(df),
        "cantidad_dia": len(dia),
        "cantidad_noche": len(noche),
    }
    return metricas


def generar_informe(datos: dict, metricas: dict) -> str:
    """Arma el texto del informe clínico."""
    nombre_completo = f"{_texto(datos.get('Nombre'))} {_texto(datos.get('Apellido'))}".strip()
    m = metricas
    lineas = [
        "=" * 65,
        "🩺 INFORME CLÍNICO DE MAPA 24hs",
        "=" * 65,
        f"Paciente: {nombre_completo}, {_texto(datos.get('Edad'))} años, sexo {_texto(datos.get('Sexo'))}",
        f"Fecha estudio: {_texto(datos.get('Fecha estudio'))} | Médico: {_texto(datos.get('Medico'))}",
        f"Condiciones: {_texto(datos.get('Condiciones'))}",
        f"Medicación: {_texto(datos.get('Medicacion'))}",
    ]
    if _texto(datos.get("Motivo")):
        lineas.append(f"Motivo del estudio: {_texto(datos.get('Motivo'))}")
    if _texto(datos.get("Observaciones")):
        lineas.append(f"Observaciones: {_texto(datos.get('Observaciones'))}")
    lineas += [
        "-" * 65,
        "\n📊 1. RESUMEN DE PRESIONES:",
        f"   24hs: {m['mediana_sys_24h']:.0f}/{m['mediana_dia_24h']:.0f} mmHg (Mediana)",
        f"   Día:  {m['media_sys_dia']:.0f}/{m['media_dia_dia']:.0f} mmHg (Media)",
        f"   Noche:{m['media_sys_noche']:.0f}/{m['media_dia_noche']:.0f} mmHg (Media)",
        "\n🌙 2. PATRÓN CIRCADIANO (DIPPING):",
        f"   Descenso sistólico nocturno: {m['dip_sys']:.1f}%",
        f"   Clasificación: {m['patron']}",
        "\n⚠️ 3. CARGA HIPERTENSIVA:",
        f"   Día (>140/90):    Sistólica {m['carga_sys_dia']:.1f}% | Diastólica {m['carga_dia_dia']:.1f}%",
        f"   Noche (>120/70):  Sistólica {m['carga_sys_noche']:.1f}% | Diastólica {m['carga_dia_noche']:.1f}%",
        "\n📈 4. VARIABILIDAD Y RIGIDEZ ARTERIAL:",
        f"   Desvío Estándar Sistólico (24hs): {m['sd_sys_24h']:.1f} mmHg",
        f"   Presión de Pulso (Mediana): {m['presion_pulso']:.0f} mmHg",
        "=" * 65,
    ]

    if m["carga_dia_noche"] > 25:
        lineas.append("   • ⚠️ ALERTA: Carga diastólica nocturna elevada (>25%). Evaluar cronoterapia.")
    if m["max_sys"] > 150:
        lineas.append(f"   • ⚠️ ALERTA: Picos sistólicos elevados (Máx: {m['max_sys']:.1f} mmHg).")
    if m["presion_pulso"] > 60:
        lineas.append("   • ⚠️ ALERTA: Presión de pulso elevada, sugestiva de rigidez arterial.")

    return "\n".join(lineas)


def generar_grafico(df: pd.DataFrame, datos: dict, metricas: dict) -> Figure:
    """Construye la figura PA / Glucemia con doble eje."""
    nombre_completo = f"{_texto(datos.get('Nombre'))} {_texto(datos.get('Apellido'))}".strip()
    condiciones = _texto(datos.get("Condiciones"))

    fig = Figure(figsize=(15, 6))
    ax1 = fig.subplots()
    ax1.plot(df.index, df["Sistolica"], label="Sistólica", color="#d62728", marker=".", linewidth=1.5)
    ax1.plot(df.index, df["Diastolica"], label="Diastólica", color="#1f77b4", marker=".", linewidth=1.5)
    ax1.axhline(120, color="#d62728", linestyle="--", alpha=0.4)
    ax1.axhline(80, color="#1f77b4", linestyle="--", alpha=0.4)

    info_text = (
        f"Patrón: {metricas['patron'].split('(')[0]}\n"
        f"Carga Diastólica Nocturna: {metricas['carga_dia_noche']:.0f}%"
    )
    fig.text(
        0.02, 0.02, info_text, fontsize=10, weight="bold",
        bbox=dict(facecolor="white", alpha=0.9, edgecolor="red", boxstyle="round,pad=0.5"),
    )

    ax1.set_ylabel("Presión Arterial (mmHg)", fontsize=12, fontweight="bold")
    ax1.set_title(
        f"MAPA 24hs: {nombre_completo}\n({_texto(datos.get('Edad'))} años, {condiciones})",
        fontsize=13, fontweight="bold",
    )
    ax1.set_xticks(df.index)
    ax1.set_xticklabels(df["Hora"], rotation=45, fontsize=9)
    ax1.set_ylim(60, 180)

    ax2 = ax1.twinx()
    df_glucemia = df.dropna(subset=["Glucemia"])
    ax2.scatter(
        df_glucemia.index, df_glucemia["Glucemia"], color="#2ca02c", s=150,
        label="Glucemia", zorder=5, edgecolor="black", marker="D",
    )
    ax2.set_ylabel("Glucemia (mg/dL)", color="#2ca02c", fontsize=12, fontweight="bold")
    ax2.tick_params(axis="y", labelcolor="#2ca02c")
    ax2.set_ylim(0, 160)

    lineas1, etiquetas1 = ax1.get_legend_handles_labels()
    lineas2, etiquetas2 = ax2.get_legend_handles_labels()
    ax1.legend(
        lineas1 + lineas2, etiquetas1 + etiquetas2,
        loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=3,
    )
    fig.tight_layout()
    return fig


def analizar(
    df: pd.DataFrame,
    datos: dict,
    carpeta_informes: str = CARPETA_INFORMES,
    guardar: bool = True,
) -> dict:
    """Ejecuta el análisis completo y, si se pide, guarda informe y gráfico."""
    metricas = calcular_metricas(
        df,
        _texto(datos.get("Hora inicio sueño"), "22:00"),
        _texto(datos.get("Hora fin sueño"), "06:00"),
    )
    informe = generar_informe(datos, metricas)
    figura = generar_grafico(df, datos, metricas)

    resultado = {"informe": informe, "figura": figura, "metricas": metricas}
    if not guardar:
        return resultado

    os.makedirs(carpeta_informes, exist_ok=True)
    nombre_archivo, fecha_archivo = nombre_archivo_estudio(datos)

    ruta_informe = os.path.join(
        carpeta_informes, f"informe_{nombre_archivo}_{fecha_archivo}.txt"
    )
    ruta_grafico = os.path.join(
        carpeta_informes, f"grafico_{nombre_archivo}_{fecha_archivo}.png"
    )
    with open(ruta_informe, "w", encoding="utf-8") as archivo:
        archivo.write(informe)
    figura.savefig(ruta_grafico, dpi=300, bbox_inches="tight")

    # Copia general en la raíz: el gráfico histórico del proyecto sigue disponible.
    ruta_grafico_general = os.path.join(RAIZ_PROYECTO, "resultado_mapa.png")
    figura.savefig(ruta_grafico_general, dpi=300, bbox_inches="tight")

    resultado.update({
        "ruta_informe": ruta_informe,
        "ruta_grafico": ruta_grafico,
        "ruta_grafico_general": ruta_grafico_general,
    })
    return resultado
