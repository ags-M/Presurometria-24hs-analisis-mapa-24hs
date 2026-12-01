# 🩺 Análisis de MAPA 24hs y Correlación con Glucemia

> 💻 **Este proyecto incluye una interfaz gráfica** para que el personal cargue los
> estudios de presurometría sin usar comandos: presione **NUEVO ESTUDIO**, complete
> los formularios con los datos del paciente y obtenga el informe y el gráfico con
> un clic. Ver la sección **🖥️ Interfaz gráfica** más abajo.

## 🚀 Uso rápido

```bash
pip install -r requirements.txt   # una sola vez
python3 interfaz_mapa.py          # abre la aplicación
```

La alternativa por terminal (`python3 analizar_mapa.py`) está documentada más abajo.

## 💼 Caso de portfolio: problema → solución → decisiones

**Problema.** El análisis del MAPA 24hs dependía de editar CSV y JSON a mano y de ejecutar
scripts desde la terminal. Eso dejaba tres riesgos concretos: mezclar los datos de un
paciente con los de otro, emitir informes con valores incompletos (`nan`) y sobrescribir
el gráfico anterior al repetir un estudio.

**Solución.** Una aplicación de escritorio con un asistente de 5 pasos que cualquier
persona del equipo puede usar: carga las mediciones desde el CSV del monitor o las ingresa en una tabla,
valida los datos antes de calcular y guarda informe, gráfico y copias de lo cargado en
`informes/`. La misma lógica se expone por terminal para integrarla con otros scripts.

**Decisiones técnicas.**

| Decisión | Por qué |
| --- | --- |
| Núcleo único (`analisis_mapa.py`) usado por la GUI y la CLI | Un solo cálculo: el informe de pantalla y el de terminal no pueden divergir. |
| Validación antes de analizar (≥ 24 tomas, día y noche, rangos) | Evita informes clínicos inválidos en lugar de detectarlos después. |
| CSV del estudio prevalece sobre `paciente.json` | El JSON es plantilla; no debe pisar los datos reales cargados. |
| Nombres normalizados y sufijo `_2`, `_3`… | Acentos y espacios no rompen archivos; un repetido no borra el estudio anterior. |
| Resultados generados fuera de git | El historial del repo queda limpio; cada estudio vive en la carpeta local. |
| 11 tests automáticos | Las reglas clínicas quedan verificadas, no solo escritas en el README. |

![Paso 5 del asistente: gráfico de matplotlib e informe clínico](docs/captura_resultados.png)

*Paso 5 del asistente: el gráfico generado con matplotlib y el informe clínico, en la misma pantalla.*
El recorrido completo para el operador está en el [manual de usuario](docs/MANUAL_USUARIO.md)
([versión PDF](docs/MANUAL_USUARIO.pdf)).

## 📋 Contexto Clínico
Paciente de 50 años con **DBT tipo 2 sin tratamiento**. Se realiza Monitoreo Ambulatorio de Presión Arterial (MAPA) por telemetría.

## 🎯 Objetivo del Análisis
Identificar patrones de variabilidad de la presión arterial y su correlación temporal con picos de glucemia, utilizando estadística robusta (medianas) y cálculo de carga hipertensiva.

## 📊 Metodología de Datos
- **Total de registros:** 48 tomas de presión arterial (cada 30 minutos).
- **Segmentación:** 3 grupos de 8 horas (16 tomas c/u):
  - Mañana (06:00-13:30)
  - Tarde (14:00-21:30)
  - Noche (22:00-05:30)
- **Eventos clínicos:** Automedición de glucemia a las 06:00 y 18:00 hs.

## 🔬 Hallazgos del análisis
1. ✅ Carga de mediciones reales o ingresadas manualmente, con detección de día y noche (dipping).
2. ✅ Identificación automática de picos hipertensivos.
3. ✅ Cálculo de **medianas** globales (24 hs) y **medias** por período (día/noche), según se indica en el informe.
4. ✅ Cálculo de **Carga Hipertensiva** (% de tomas sobre límites clínicos).
5. ✅ Visualización de doble eje para correlación temporal PA-Glucemia.

## 🛠️ Tecnologías Utilizadas
- **Python 3** 
- **Pandas** (manejo y análisis de datos clínicos)
- **Matplotlib** (visualización médica profesional)

## 📁 Estructura del Repositorio

```
Presurometria-24hs-analisis-mapa-24hs/
├── interfaz_mapa.py       ← 🖥️ Aplicación gráfica (la usa el personal)
├── analizar_mapa.py       ← ⌨️ Script de consola (lee el CSV y da el informe)
├── analisis_mapa.py       ← Núcleo compartido por ambas formas de uso
├── generar_datos_mapa.py  ← Genera datos_mapa_24hs.csv de ejemplo
├── datos_mapa_24hs.csv    ← Mediciones de ejemplo (48 tomas)
├── planilla_paciente.csv  ← Ejemplo con datos del paciente + mediciones
├── paciente.json          ← Plantilla de datos clínicos
├── informes/              ← Resultados (generados, ignorados por git)
├── resultado_mapa.png     ← Gráfico general (generado, ignorado por git)
├── tests/                 ← Pruebas automáticas del núcleo
├── docs/                  ← Captura del paso 5 y manual de usuario
├── requirements.txt
└── README.md
```

Flujo: **CSV + paciente.json → `analisis_mapa.py` → informe y gráfico**, invocado desde
`interfaz_mapa.py` (botón *Guardar estudio*) o desde `analizar_mapa.py` (terminal).

Los archivos generados (`informes/*` y `resultado_mapa.png`) **no se versionan**: se crean
localmente en cada estudio y `.gitignore` los excluye del repositorio.

## 🖥️ Interfaz gráfica (para personal no técnico)

Desde la raíz del proyecto:

```bash
python3 interfaz_mapa.py
```

La pantalla de inicio muestra un único botón grande: **➕ NUEVO ESTUDIO**, y la lista de estudios guardados.

El asistente guía al operador en 5 pasos:

1. **Datos del paciente**: nombre, apellido, edad, sexo, fecha del estudio y médico solicitante (los mismos campos de `paciente.json`).
2. **Información clínica**: condiciones (casillas para las más comunes + campo libre), medicación, motivo y observaciones.
3. **Configuración**: intervalo de medición y horarios de sueño.
4. **Mediciones**: cargar el CSV del monitor o la `planilla_paciente.csv`, o ingresar cada toma manualmente en una tabla.
5. **Resultados**: gráfico generado con **matplotlib** (con zoom y barras de herramientas), informe clínico y resumen; desde ahí se guarda el estudio.

Al guardar se crean en `informes/`:

- `informe_<Paciente>_<Fecha>.txt` y `grafico_<Paciente>_<Fecha>.png` (como antes),
- `paciente_<Paciente>_<Fecha>.json` y `mediciones_<Paciente>_<Fecha>.csv` (copia de lo cargado en el formulario).

La lógica clínica está en `analisis_mapa.py`; tanto la interfaz como el script de consola la usan, así que los resultados son idénticos.

**¿Qué archivo se ejecuta?**

| Archivo | Para qué sirve |
| --- | --- |
| `interfaz_mapa.py` | 💻 El que usa el personal: abra esta interfaz. |
| `analizar_mapa.py` | ⌨️ Análisis por terminal a partir de un CSV. |
| `analisis_mapa.py` | Núcleo del análisis: **no se ejecuta**, lo usan los dos anteriores. |
| `generar_datos_mapa.py` | Crea el CSV de ejemplo `datos_mapa_24hs.csv`. |

**¿Dónde está el gráfico?**

- En pantalla: paso 5 **Resultados** del asistente (con zoom y herramientas de matplotlib).
- Guardado: `informes/grafico_<Paciente>_<Fecha>.png` para cada estudio.
- General: `resultado_mapa.png` en la raíz se actualiza con el último análisis.
- Se puede volver a abrir desde la pantalla de inicio con **Ver estudio (informe y gráfico)**.

## ⌨️ Análisis por terminal

> Para el uso diario se recomienda la **interfaz gráfica**. Esta opción es para ejecutar el análisis desde una terminal o integrarlo con otros scripts.

```bash
python3 analizar_mapa.py                        # usa datos_mapa_24hs.csv (o planilla_paciente.csv)
python3 analizar_mapa.py planilla_paciente.csv  # elige otro CSV
python3 analizar_mapa.py --solo-imprimir        # imprime el informe sin guardar
```

Imprime el informe en pantalla y guarda el informe y el gráfico en `informes/`, además de actualizar `resultado_mapa.png`. Si el CSV es una planilla con datos del paciente, **esos datos prevalecen**; `paciente.json` solo completa los campos que falten.

> En Linux, si falta Tkinter, instalar el paquete del sistema `python3-tk`.

## ✅ Validación de datos y pruebas

Antes de emitir un informe se verifican las mediciones (tanto en la interfaz como por terminal):

- Mínimo **24 tomas** (un MAPA de 24 hs).
- Horas en formato `HH:MM` y presencia de mediciones **diurnas y nocturnas**.
- Rangos: sistólica 60-250 mmHg, diastólica 30-150 mmHg, glucemia 20-600 mg/dL.

Si algo falla, se muestra el detalle y no se guarda un informe con valores `nan`.

Para correr las pruebas automáticas:

```bash
python3 -m unittest discover -s tests -v
```

🔄 Cómo cargar un estudio nuevo:

1. Abrir la interfaz: `python3 interfaz_mapa.py`.
2. Presionar **NUEVO ESTUDIO**.
3. Completar los datos en el asistente y cargar el CSV de mediciones (o ingresarlas a mano).
4. Revisar el gráfico y el informe.
5. Presionar **Guardar estudio**.

Los archivos se crean automáticamente en `informes/`, por ejemplo:
`informe_Maria_Gomez_20261201.txt`, `grafico_Maria_Gomez_20261201.png`,
`paciente_Maria_Gomez_20261201.json` y `mediciones_Maria_Gomez_20261201.csv`.

Si ya existe un estudio con el mismo paciente y fecha, se agrega un sufijo (`_2`, `_3`, …)
para no sobrescribirlo.

📋 **Paso automatico: Crear paciente.json (plantilla)**

```json
{
  "paciente": {
    "nombre": "Juan",
    "apellido": "Perez",
    "edad": 50,
    "sexo": "M",
    "fecha_estudio": "2026-12-01",
    "medico_solicitante": "Dr. García"
  },
  "clinica": {
    "condiciones": [
      "DBT tipo 2",
      "Sobrepeso"
    ],
    "medicacion_actual": "Sin tratamiento antihipertensivo",
    "motivo_estudio": "Evaluación diagnóstica inicial",
    "observaciones": "Glucemia en ayunas 130 mg/dL"
  },
  "configuracion": {
    "intervalo_medicion_min": 30,
    "hora_inicio_sueno": "22:00",
    "hora_fin_sueno": "06:00"
  }
}










