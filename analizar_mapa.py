import pandas as pd
import matplotlib.pyplot as plt

# 1. Cargar las 48 tomas
df = pd.read_csv('datos_mapa_24hs.csv')

# 2. Análisis con MEDIANAS (más robustas ante picos)
mediana_global_sys = df['Sistolica'].median()
mediana_global_dia = df['Diastolica'].median()
print(f"📊 MEDIANA GLOBAL (48 tomas): {mediana_global_sys:.1f} / {mediana_global_dia:.1f} mmHg")

mediana_por_periodo = df.groupby('Periodo')[['Sistolica', 'Diastolica']].median().round(1)
print("\n📊 MEDIANA POR PERÍODO (16 tomas c/u):")
print(mediana_por_periodo)

# 3. Cálculo de la CARGA HIPERTENSIVA (El verdadero indicador de realidad clínica)
# Día (Mañana + Tarde): Límite > 140/90 mmHg
df_dia = df[df['Periodo'].str.contains('Mañana|Tarde')]
carga_dia_sys = (df_dia['Sistolica'] > 140).mean() * 100
carga_dia_dia = (df_dia['Diastolica'] > 90).mean() * 100

# Noche: Límite > 120/70 mmHg
df_noche = df[df['Periodo'].str.contains('Noche')]
carga_noche_sys = (df_noche['Sistolica'] > 120).mean() * 100
carga_noche_dia = (df_noche['Diastolica'] > 70).mean() * 100

print("\n⚠️ CARGA HIPERTENSIVA (% de tomas por encima del límite):")
print(f"   - Diurna (Límite 140/90): Sistólica {carga_dia_sys:.1f}% | Diastólica {carga_dia_dia:.1f}%")
print(f"   - Nocturna (Límite 120/70): Sistólica {carga_noche_sys:.1f}% | Diastólica {carga_noche_dia:.1f}%")
print("   (Nota: Una carga > 25% se considera clínicamente significativa)")

# 4. Visualización profesional de doble eje
fig, ax1 = plt.subplots(figsize=(15, 6))

# Eje 1: Presión Arterial
ax1.plot(df.index, df['Sistolica'], label='Sistólica', color='#d62728', marker='.', linewidth=1.5, markersize=6)
ax1.plot(df.index, df['Diastolica'], label='Diastólica', color='#1f77b4', marker='.', linewidth=1.5, markersize=6)

# Líneas de referencia clínica
ax1.axhline(120, color='#d62728', linestyle='--', alpha=0.6, label='Ref. Sistólica (120)')
ax1.axhline(80, color='#1f77b4', linestyle='--', alpha=0.6, label='Ref. Diastólica (80)')

ax1.set_ylabel('Presión Arterial (mmHg)', fontsize=12, fontweight='bold')
ax1.set_title('MAPA 24hs: 48 Tomas + Correlación con Glucemia\n(Paciente 50 años, DBT tipo 2 sin tratamiento)', fontsize=13, fontweight='bold')
ax1.set_xticks(df.index)
ax1.set_xticklabels(df['Hora'], rotation=45, fontsize=9)
ax1.set_ylim(60, 180)

# Eje 2: Glucemia
ax2 = ax1.twinx()
df_glucemia = df.dropna(subset=['Glucemia'])
ax2.scatter(df_glucemia.index, df_glucemia['Glucemia'], color='#2ca02c', s=200, label='Glucemia (130 mg/dL)', zorder=5, edgecolor='black', marker='D')
ax2.set_ylabel('Glucemia (mg/dL)', color='#2ca02c', fontsize=12, fontweight='bold')
ax2.tick_params(axis='y', labelcolor='#2ca02c')
ax2.set_ylim(0, 160)

# Leyendas
lineas1, etiquetas1 = ax1.get_legend_handles_labels()
lineas2, etiquetas2 = ax2.get_legend_handles_labels()
ax1.legend(lineas1 + lineas2, etiquetas1 + etiquetas2, loc='upper center', bbox_to_anchor=(0.5, -0.15), ncol=3)

plt.tight_layout()
plt.savefig('resultado_mapa.png', dpi=300, bbox_inches='tight')
print("\n✅ Gráfico clínico actualizado guardado como 'resultado_mapa.png'")
