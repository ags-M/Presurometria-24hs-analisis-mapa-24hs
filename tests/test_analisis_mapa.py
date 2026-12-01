"""Tests mínimos de la lógica clínica y de validación del núcleo."""

import json
import os
import tempfile
import unittest

import pandas as pd

from analisis_mapa import (
    analizar,
    aplicar_json,
    calcular_metricas,
    guardar_snapshot,
    nombre_archivo_estudio,
    sufijo_unico,
    validar_mediciones,
)


def mediciones(sistolica_dia=120.0, sistolica_noche=102.0, cantidad=24):
    """24 tomas: mitad de día y mitad de noche."""
    horas = [f"{8 + i // 2:02d}:{30 * (i % 2):02d}" for i in range(12)]
    horas += [f"{(22 + i // 2) % 24:02d}:{30 * (i % 2):02d}" for i in range(12)]
    return pd.DataFrame({
        "Hora": horas,
        "Sistolica": [sistolica_dia] * 12 + [sistolica_noche] * 12,
        "Diastolica": [80.0] * 24,
        "Glucemia": [None] * 24,
    })


class ClasificacionDippingTest(unittest.TestCase):
    def test_riser(self):
        metricas = calcular_metricas(mediciones(120, 140), "22:00", "06:00")
        self.assertLess(metricas["dip_sys"], 0)
        self.assertTrue(metricas["patron"].startswith("Riser"))

    def test_non_dipper(self):
        metricas = calcular_metricas(mediciones(120, 114), "22:00", "06:00")
        self.assertTrue(metricas["patron"].startswith("Non-Dipper"))

    def test_dipper(self):
        metricas = calcular_metricas(mediciones(120, 102), "22:00", "06:00")
        self.assertTrue(metricas["patron"].startswith("Dipper"))

    def test_extreme_dipper(self):
        metricas = calcular_metricas(mediciones(120, 90), "22:00", "06:00")
        self.assertTrue(metricas["patron"].startswith("Extreme Dipper"))


class ValidacionTest(unittest.TestCase):
    def test_rechaza_pocas_tomas(self):
        df = mediciones().head(2)
        errores = validar_mediciones(df)
        self.assertTrue(any("al menos 24" in error for error in errores))

    def test_rechaza_valor_fuera_de_rango(self):
        df = mediciones()
        df.loc[0, "Sistolica"] = 900
        errores = validar_mediciones(df)
        self.assertTrue(any("fuera de rango" in error for error in errores))

    def test_rechaza_sin_mediciones_nocturnas(self):
        df = mediciones()
        df["Hora"] = ["08:00"] * 24
        errores = validar_mediciones(df)
        self.assertTrue(any("nocturnas" in error for error in errores))

    def test_analizar_no_emite_informe_invalido(self):
        with self.assertRaises(ValueError):
            analizar(mediciones().head(2), {}, guardar=False)


class ArchivosTest(unittest.TestCase):
    def test_slug_y_sufijo_unico(self):
        datos = {"Nombre": "José María", "Apellido": "Pérez", "Fecha estudio": "2026-12-01"}
        nombre, fecha = nombre_archivo_estudio(datos)
        self.assertEqual((nombre, fecha), ("Jose_Maria_Perez", "20261201"))
        with tempfile.TemporaryDirectory() as carpeta:
            with open(os.path.join(carpeta, "informe_Jose_Maria_Perez_20261201.txt"), "w") as f:
                f.write("existente")
            self.assertEqual(
                sufijo_unico(carpeta, nombre, fecha), "Jose_Maria_Perez_20261201_2"
            )

    def test_snapshot_guarda_edad_como_numero(self):
        with tempfile.TemporaryDirectory() as carpeta:
            guardar_snapshot(
                {"nombre": "Ana", "apellido": "Lopez", "edad": "50",
                 "fecha_estudio": "2026-12-02"},
                mediciones(),
                carpeta,
            )
            with open(os.path.join(carpeta, "paciente_Ana_Lopez_20261202.json")) as f:
                contenido = json.load(f)
            self.assertEqual(contenido["paciente"]["edad"], 50)

    def test_json_no_pisa_datos_de_la_planilla(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = os.path.join(carpeta, "paciente.json")
            with open(ruta, "w", encoding="utf-8") as f:
                json.dump({"paciente": {"nombre": "Juan"}}, f)
            datos = {"Nombre": "Ana"}
            self.assertEqual(aplicar_json(datos, ruta, solo_completar=True)["Nombre"], "Ana")
            self.assertEqual(aplicar_json(datos, ruta)["Nombre"], "Juan")


if __name__ == "__main__":
    unittest.main()
