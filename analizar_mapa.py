import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import json
import os
from datetime import datetime

# ============================================================
# 1. CARGAR DATOS: JSON (metadatos) + CSV (mediciones)
# ============================================================
with open('paciente.json', 'r', encoding='utf-8') as f:
    paciente = json.load(f)

df = pd.read_csv('datos_mapa_24hs.csv')

# --- Extraer datos del JSON para usarlos en todo el script ---
p = paciente['paciente']
c = paciente['clinica']
cfg = paciente['configuracion']

nombre_completo = f"{p['nombre']} {p['apellido']}"
fecha_estudio = p['fecha_estudio']
fecha_archivo = fecha_estudio.replace('-', '')       # 20261201
nombre_archivo = nombre_completo.replace(' ', '')    # JuanPerez

# ============================================================
# 2. SEGMENTACIÓN DÍA / NOCHE
#    Usa las horas de sueño del JSON (no la columna Periodo)
# ============================================================
df['Hora_dt'] = pd.to_datetime(df['Hora'], format='%H:%M')
h_ini = pd.to_datetime(cfg['hora_inicio_sueno'], format='%H:%M').time()
h_fin = pd.to_datetime(cfg['hora_fin_sueno'], format='%H:%M').time()

es_noche = df['Hora_dt'].dt.time.apply(lambda t: (t >= h_ini) or (t < h_fin))
noche = df[es_noche]
dia = df[~es_noche]

# ============================================================
# 3. MÉTRICAS CENTRALES
# ============================================================
mediana_sys_24h = df['Sistolica'].median()
mediana_dia_24h = df['Diastolica'].median()

media_sys_dia = dia['Sistolica'].mean()
media_dia_dia = dia['Diastolica'].mean()
media_sys_noche = noche['Sistolica'].mean()
media_dia_noche = noche['Diastolica'].mean()

# ============================================================
# 4. PATRÓN CIRCADIANO (DIPPING)
# ============================================================
dip_sys = ((media_sys_dia - media_sys_noche) / media_sys_dia) * 100

if 10 <= dip_sys <= 20:
    patron = "Dipper (Descenso normal)"
elif dip_sys < 10:
    patron = "Non-Dipper (Descenso insuficiente - Riesgo CV aumentado)"
elif dip_sys > 20:
    patron = "Extreme Dipper (Descenso excesivo)"
else:
    patron = "Riser (Ascenso nocturno - Riesgo CV muy alto)"

# ============================================================
# 5. CARGA HIPERTENSIVA
# ============================================================
carga_sys_dia = (dia['Sistolica'] > 140).mean() * 100
carga_dia_dia = (dia['Diastolica'] > 90).mean() * 100
carga_sys_noche = (noche['Sistolica'] > 120).mean() * 100
carga_dia_noche = (noche['Diastolica'] > 70).mean() * 100

# ============================================================
# 6. VARIABILIDAD Y PRESIÓN DE PULSO
# ============================================================
sd_sys_24h = df['Sistolica'].std()
presion_pulso = mediana_sys_24h - mediana_dia_24h

# ============================================================
# 7. INFORME CLÍNICO (ahora SÍ usa datos del JSON)
# ============================================================
lineas = []
lineas.append("=" * 65)
lineas.append("🩺 INFORME CLÍNICO DE MAPA 24hs")
lineas.append("=" * 65)
lineas.append(f"Paciente: {nombre_completo}, {p['edad']} años, sexo {p['sexo']}")
lineas.append(f"Fecha estudio: {fecha_estudio} | Médico: {p['medico_solicitante']}")
lineas.append(f"Condiciones: {', '.join(c['condiciones'])}")
lineas.append(f"Medicación: {c['medicacion_actual']}")
lineas.append(f"Motivo: {c['motivo_estudio']}")
lineas.append(f"Observaciones: {c['observaciones']}")
lineas.append("-" * 65)
lineas.append(f"\n📊 1. RESUMEN DE PRESIONES:")
lineas.append(f"   24hs: {mediana_sys_24h:.0f}/{mediana_dia_24h:.0f} mmHg (Mediana)")
lineas.append(f"   Día:  {media_sys_dia:.0f}/{media_dia_dia:.0f} mmHg (Media)")
lineas.append(f"   Noche:{media_sys_noche:.0f}/{media_dia_noche:.0f} mmHg (Media)")
lineas.append(f"\n🌙 2. PATRÓN CIRCADIANO (DIPPING):")
lineas.append(f"   Descenso sistólico nocturno: {dip_sys:.1f}%")
lineas.append(f"   Clasificación: {patron}")
lineas.append(f"\n⚠️ 3. CARGA HIPERTENSIVA (% de tomas por encima del límite):")
lineas.append(f"   Día (>140/90):    Sistólica {carga_sys_dia:.1f}% | Diastólica {carga_dia_dia:.1f}%")
lineas.append(f"   Noche (>120/70):  Sistólica {carga_sys_noche:.1f}% | Diastólica {carga_dia_noche:.1f}%")
lineas.append("   (Nota clínica: >25% se considera anormal y de mayor riesgo)")
lineas.append(f"\n📈 4. VARIABILIDAD Y RIGIDEZ ARTERIAL:")
lineas.append(f"   Desvío Estándar Sistólico (24hs): {sd_sys_24h:.1f} mmHg")
lineas.append(f"   Presión de Pulso (Mediana): {presion_pulso:.0f} mmHg")
lineas.append(f"\n💡 5. CONCLUSIÓN CLÍNICA SUGERIDA:")
lineas.append("   • Los hallazgos de este MAPA deben ser correlacionados con la clínica del paciente.")
lineas.append("   • Se sugiere derivación al especialista para evaluación integral y posible ajuste terapéutico.")

if carga_dia_noche > 25:
    lineas.append("   • ⚠️ ALERTA: La carga diastólica nocturna está elevada (>25%). Evaluar cronoterapia.")
if df['Sistolica'].max() > 150:
    lineas.append(f"   • ⚠️ ALERTA: Se registraron picos sistólicos elevados (Máx: {df['Sistolica'].max():.1f} mmHg).")
if presion_pulso > 60:
    lineas.append("   • ⚠️ ALERTA: Presión de pulso elevada, sugestiva de rigidez arterial.")
lineas.append("=" * 65)

texto_informe = "\n".join(lineas)
print(texto_informe)

# --- Guardar informe en informes/ con nombre del paciente ---
os.makedirs('informes', exist_ok=True)
archivo_informe = f"informes/informe_{nombre_archivo}_{fecha_archivo}.txt"
with open(archivo_informe, 'w', encoding='utf-8') as f:
    f.write(texto_informe)

# ============================================================
# 8. VISUALIZACIÓN (título y guardado usan el JSON)
# ============================================================
fig, ax1 = plt.subplots(figsize=(15, 6))

ax1.plot(df.index, df['Sistolica'], label='Sistólica', color='#d62728', marker='.', linewidth=1.5, markersize=6)
ax1.plot(df.index, df['Diastolica'], label='Diastólica', color='#1f77b4', marker='.', linewidth=1.5, markersize=6)
ax1.axhline(120, color='#d62728', linestyle='--', alpha=0.4)
ax1.axhline(80, color='#1f77b4', linestyle='--', alpha=0.4)

info_text = f"Patrón: {patron.split('(')[0]}\nCarga Diastólica Nocturna: {carga_dia_noche:.0f}%"
plt.figtext(0.02, 0.02, info_text, fontsize=10, weight='bold',
            bbox=dict(facecolor='white', alpha=0.9, edgecolor='red', boxstyle='round,pad=0.5'))

ax1.set_ylabel('Presión Arterial (mmHg)', fontsize=12, fontweight='bold')
ax1.set_title(
    f'MAPA 24hs: {nombre_completo}\n({p["edad"]} años, {", ".join(c["condiciones"])})',
    fontsize=13, fontweight='bold'
)
ax1.set_xticks(df.index)
ax1.set_xticklabels(df['Hora'], rotation=45, fontsize=9)
ax1.set_ylim(60, 180)

ax2 = ax1.twinx()
df_glucemia = df.dropna(subset=['Glucemia'])
ax2.scatter(df_glucemia.index, df_glucemia['Glucemia'], color='#2ca02c', s=150,
            label='Glucemia', zorder=5, edgecolor='black', marker='D')
ax2.set_ylabel('Glucemia (mg/dL)', color='#2ca02c', fontsize=12, fontweight='bold')
ax2.tick_params(axis='y', labelcolor='#2ca02c')
ax2.set_ylim(0, 160)

lineas1, etiquetas1 = ax1.get_legend_handles_labels()
lineas2, etiquetas2 = ax2.get_legend_handles_labels()
ax1.legend(lineas1 + lineas2, etiquetas1 + etiquetas2,
           loc='upper center', bbox_to_anchor=(0.5, -0.15), ncol=3)

plt.tight_layout()
archivo_grafico = f"informes/grafico_{nombre_archivo}_{fecha_archivo}.png"
plt.savefig(archivo_grafico, dpi=300, bbox_inches='tight')

print(f"\n✅ Informe guardado en: {archivo_informe}")
print(f"✅ Gráfico guardado en: {archivo_grafico}")