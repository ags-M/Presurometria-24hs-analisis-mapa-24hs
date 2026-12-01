import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import json
import os
from datetime import datetime

# 1. Cargar datos del paciente (JSON) y del MAPA (CSV)
with open('paciente.json', 'r', encoding='utf-8') as f:
    paciente = json.load(f)

df = pd.read_csv('datos_mapa_24hs.csv')

# ... etc

# 2. Segmentación correcta de períodos
dia = df[df['Periodo'].str.contains('Mañana|Tarde')]
noche = df[df['Periodo'].str.contains('Noche')]

# 3. Métricas Centrales (Mediana para robustez, Media para dipping)
mediana_sys_24h = df['Sistolica'].median()
mediana_dia_24h = df['Diastolica'].median()

media_sys_dia = dia['Sistolica'].mean()
media_dia_dia = dia['Diastolica'].mean()
media_sys_noche = noche['Sistolica'].mean()
media_dia_noche = noche['Diastolica'].mean()

# 4. Patrón Circadiano (Dipping) - Estándar clínico
dip_sys = ((media_sys_dia - media_sys_noche) / media_sys_dia) * 100

if 10 <= dip_sys <= 20:
    patron = "Dipper (Descenso normal)"
elif dip_sys < 10:
    patron = "Non-Dipper (Descenso insuficiente - Riesgo CV aumentado)"
elif dip_sys > 20:
    patron = "Extreme Dipper (Descenso excesivo)"
else:
    patron = "Riser (Ascenso nocturno - Riesgo CV muy alto)"

# 5. Carga Hipertensiva (Corregida: calculada sobre el total del período)
carga_sys_dia = (dia['Sistolica'] > 140).mean() * 100
carga_dia_dia = (dia['Diastolica'] > 90).mean() * 100
carga_sys_noche = (noche['Sistolica'] > 120).mean() * 100
carga_dia_noche = (noche['Diastolica'] > 70).mean() * 100

# 6. Variabilidad y Presión de Pulso
sd_sys_24h = df['Sistolica'].std()
presion_pulso = mediana_sys_24h - mediana_dia_24h

# 7. 🩺 INFORME CLÍNICO AUTOMÁTICO (Valor real agregado)
print("=" * 65)
print("🩺 INFORME CLÍNICO DE MAPA 24hs")
print("=" * 65)
print("Paciente: 50 años, DBT tipo 2 sin tratamiento")
print(f"\n📊 1. RESUMEN DE PRESIONES:")
print(f"   24hs: {mediana_sys_24h:.0f}/{mediana_dia_24h:.0f} mmHg (Mediana)")
print(f"   Día:  {media_sys_dia:.0f}/{media_dia_dia:.0f} mmHg (Media)")
print(f"   Noche:{media_sys_noche:.0f}/{media_dia_noche:.0f} mmHg (Media)")

print(f"\n🌙 2. PATRÓN CIRCADIANO (DIPPING):")
print(f"   Descenso sistólico nocturno: {dip_sys:.1f}%")
print(f"   Clasificación: {patron}")

print(f"\n⚠️ 3. CARGA HIPERTENSIVA (% de tomas por encima del límite):")
print(f"   Día (>140/90):    Sistólica {carga_sys_dia:.1f}% | Diastólica {carga_dia_dia:.1f}%")
print(f"   Noche (>120/70):  Sistólica {carga_sys_noche:.1f}% | Diastólica {carga_dia_noche:.1f}%")
print("   (Nota clínica: >25% se considera anormal y de mayor riesgo)")

print(f"\n📈 4. VARIABILIDAD Y RIGIDEZ ARTERIAL:")
print(f"   Desvío Estándar Sistólico (24hs): {sd_sys_24h:.1f} mmHg")
print(f"   Presión de Pulso (Mediana): {presion_pulso:.0f} mmHg")

print(f"\n💡 5. CONCLUSIÓN CLÍNICA SUGERIDA:")
print("   • Los hallazgos de este MAPA deben ser correlacionados con la clínica del paciente.")
print("   • Se sugiere derivación al especialista para evaluación integral y posible ajuste terapéutico.")

# Alertas específicas basadas en los datos
if carga_dia_noche > 25:
    print("   • ⚠️ ALERTA: La carga diastólica nocturna está elevada (>25%). Evaluar cronoterapia.")
if df['Sistolica'].max() > 150:
    print(f"   • ⚠️ ALERTA: Se registraron picos sistólicos elevados (Máx: {df['Sistolica'].max():.1f} mmHg).")
if presion_pulso > 60:
    print("   • ⚠️ ALERTA: Presión de pulso elevada, sugestiva de rigidez arterial.")
print("=" * 65)

# 8. Visualización profesional
fig, ax1 = plt.subplots(figsize=(15, 6))

ax1.plot(df.index, df['Sistolica'], label='Sistólica', color='#d62728', marker='.', linewidth=1.5, markersize=6)
ax1.plot(df.index, df['Diastolica'], label='Diastólica', color='#1f77b4', marker='.', linewidth=1.5, markersize=6)

ax1.axhline(120, color='#d62728', linestyle='--', alpha=0.4)
ax1.axhline(80, color='#1f77b4', linestyle='--', alpha=0.4)

# Cajas de texto clínicos en el gráfico
info_text = f"Patrón: {patron.split('(')[0]}\nCarga Diastólica Nocturna: {carga_dia_noche:.0f}%"
plt.figtext(0.02, 0.02, info_text, fontsize=10, weight='bold',
            bbox=dict(facecolor='white', alpha=0.9, edgecolor='red', boxstyle='round,pad=0.5'))

ax1.set_ylabel('Presión Arterial (mmHg)', fontsize=12, fontweight='bold')
ax1.set_title('MAPA 24hs: Análisis Clínico Avanzado\n(Paciente 50 años, DBT tipo 2)', fontsize=13, fontweight='bold')
ax1.set_xticks(df.index)
ax1.set_xticklabels(df['Hora'], rotation=45, fontsize=9)
ax1.set_ylim(60, 180)

ax2 = ax1.twinx()
df_glucemia = df.dropna(subset=['Glucemia'])
ax2.scatter(df_glucemia.index, df_glucemia['Glucemia'], color='#2ca02c', s=150, label='Glucemia', zorder=5, edgecolor='black', marker='D')
ax2.set_ylabel('Glucemia (mg/dL)', color='#2ca02c', fontsize=12, fontweight='bold')
ax2.tick_params(axis='y', labelcolor='#2ca02c')
ax2.set_ylim(0, 160)

lineas1, etiquetas1 = ax1.get_legend_handles_labels()
lineas2, etiquetas2 = ax2.get_legend_handles_labels()
ax1.legend(lineas1 + lineas2, etiquetas1 + etiquetas2, loc='upper center', bbox_to_anchor=(0.5, -0.15), ncol=3)

plt.tight_layout()
plt.savefig('resultado_mapa.png', dpi=300, bbox_inches='tight')
print("\n✅ Gráfico clínico actualizado guardado como 'resultado_mapa.png'")