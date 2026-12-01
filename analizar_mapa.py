"""Analizar un MAPA de 24hs desde la terminal (usa los mismos cálculos que la GUI).

Ejemplos:
    python3 analizar_mapa.py                         # usa datos_mapa_24hs.csv o planilla_paciente.csv
    python3 analizar_mapa.py planilla_paciente.csv   # elige un CSV concreto
    python3 analizar_mapa.py --solo-imprimir         # muestra el informe sin guardar archivos

Genera el informe y el gráfico en informes/ y actualiza resultado_mapa.png.
"""

from __future__ import annotations

import argparse
import os

from analisis_mapa import (
    RAIZ_PROYECTO,
    analizar,
    aplicar_json,
    datos_paciente_vacios,
    leer_mediciones_csv,
    leer_planilla,
)

RUTA_JSON = os.path.join(RAIZ_PROYECTO, "paciente.json")
RUTA_MEDICIONES = os.path.join(RAIZ_PROYECTO, "datos_mapa_24hs.csv")
RUTA_PLANILLA = os.path.join(RAIZ_PROYECTO, "planilla_paciente.csv")


def leer_csv(ruta: str):
    """Devuelve (datos_del_paciente_si_los_tiene, mediciones)."""
    try:
        return leer_planilla(ruta)
    except Exception:
        return None, leer_mediciones_csv(ruta)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Análisis clínico de MAPA 24hs")
    parser.add_argument(
        "csv", nargs="?",
        help="CSV de mediciones (por defecto datos_mapa_24hs.csv o planilla_paciente.csv)",
    )
    parser.add_argument("--json", dest="ruta_json", default=RUTA_JSON,
                        help="Archivo con los datos del paciente")
    parser.add_argument("--solo-imprimir", action="store_true",
                        help="Muestra el informe sin guardar archivos")
    args = parser.parse_args(argv)

    ruta_csv = args.csv or (
        RUTA_MEDICIONES if os.path.exists(RUTA_MEDICIONES) else RUTA_PLANILLA
    )
    if not os.path.exists(ruta_csv):
        parser.error(f"No se encontró el CSV: {ruta_csv}")

    try:
        datos_csv, df = leer_csv(ruta_csv)
    except Exception as error:
        parser.error(f"No se pudo leer el CSV: {error}")

    datos = datos_paciente_vacios()
    if datos_csv:
        datos.update(datos_csv)
    if os.path.exists(args.ruta_json):
        try:
            datos = aplicar_json(
                datos, args.ruta_json, solo_completar=bool(datos_csv)
            )
        except Exception as error:
            parser.error(f"No se pudo leer el JSON del paciente: {error}")

    try:
        resultado = analizar(df, datos, guardar=not args.solo_imprimir)
    except Exception as error:
        parser.error(f"No se pudo analizar el estudio: {error}")

    print(resultado["informe"])
    if not args.solo_imprimir:
        print(f"\n✅ Informe: {resultado['ruta_informe']}")
        print(f"✅ Gráfico: {resultado['ruta_grafico']}")
        print(f"✅ Gráfico general: {resultado['ruta_grafico_general']}")


if __name__ == "__main__":
    main()
