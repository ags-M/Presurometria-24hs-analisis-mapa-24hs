# 🩺 Análisis de MAPA 24hs y Correlación con Glucemia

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

## 🔬 Hallazgos del Script
1. ✅ Simulación fisiológica realista (pico matutino y descenso nocturno/dipping).
2. ✅ Identificación automática de picos hipertensivos (hasta 160/100 mmHg).
3. ✅ Cálculo de **medianas** (robustas ante valores extremos) globales y por período.
4. ✅ Cálculo de **Carga Hipertensiva** (% de tomas sobre límites clínicos).
5. ✅ Visualización de doble eje para correlación temporal PA-Glucemia.

## 🛠️ Tecnologías Utilizadas
- **Python 3** 
- **Pandas** (manejo y análisis de datos clínicos)
- **Matplotlib** (visualización médica profesional)

## 📁 Estructura del Repositorio

```
Presurometria-24hs-analisis-mapa-24hs/
├── paciente.json          ← 🆕 Datos clínicos del paciente (plantilla reutilizable)
├── datos_mapa_24hs.csv    ← Solo las mediciones de 24hs
├── analizar_mapa.py       ← Script universal de análisis clínico
├── informes/              ← 🆕 Carpeta para guardar resultados
│   ├── informe_JuanPerez_20261201.txt
│   └── grafico_JuanPerez_20261201.png
└── resultado_mapa.png     ← Gráfico clínico general
```
🔄 Paso 3: Cómo usarlo con otro paciente:

Para analizar a otro paciente, solo necesitas:

Editar paciente.json con los nuevos datos clínicos.
Reemplazar datos_mapa_24hs.csv con las nuevas mediciones.
Ejecutar: python3 analizar_mapa.py

El script creará automáticamente: ejemplos
informes/informe_MariaGomez_20261201.txt
informes/grafico_MariaGomez_20261201.png

📋 **Paso: Crear paciente.json (plantilla)**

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

## 📋 Pendiente
- [ ] Planilla para personal no técnico para nuevos pacientes ver(`planilla_paciente.csv`)








