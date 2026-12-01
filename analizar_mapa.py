import pandas as pd
import matplotlib.pyplot as plt

# 1. Cargar las 48 tomas
df = pd.read_csv('datos_mapa_24hs.csv')

# 2. Análisis con MEDIANAS
mediana_global_sys = df['Sistolica'].median()
mediana_global_dia = df['Diastolica'].median()
print(f"📊 MEDIANA GLOBAL (48 tomas): {mediana_global_sys:.1f} / {mediana_global_dia:.1f} mmHg")

# Calcular medianas por período para usarlas en el gráfico
manana = df[df['Periodo'].str.contains('Mañana')]
tarde = df[df['Periodo'].str.contains('Tarde')]
noche = df[df['Periodo'].str.contains('Noche')]

med_sys_manana, med_dia_manana = manana['Sistolica'].median(), manana['Diastolica'].median()
med_sys_tarde, med_dia_tarde = tarde['Sistolica'].median(), tarde['Diastolica'].median()
med_sys_noche, med_dia_noche = noche['Sistolica'].median(), noche['Diastolica'].median()

print("\n📊 MEDIANA POR PERÍODO:")
print(f"   Mañana: {med_sys_manana:.1f} / {med_dia_manana:.1f} mmHg")
print(f"   Tarde:  {med_sys_tarde:.1f} / {med_dia_tarde:.1f} mmHg")
print(f"   Noche:  {med_sys_noche:.1f} / {med_dia_noche:.1f} mmHg")

# 3. Cálculo de la CARGA HIPERTENSIVA
carga_dia_sys = (manana['Sistolica'].tolist() + tarde['Sistolica'].tolist()).count(lambda x: x > 140) # Simplificado abajo
carga_dia_sys = ((df['Periodo'].str.contains('Mañana|Tarde')) & (df['Sistolica'] > 140)).mean() * 100
carga_dia_dia = ((df['Periodo'].str.contains('Mañana|Tarde')) & (df['Diastolica'] > 90)).mean() * 100
carga_noche_sys = ((df['Periodo'].str.contains('Noche')) & (df['Sistolica'] > 120)).mean() * 100
carga_noche_dia = ((df['Periodo'].str.contains('Noche')) & (df['Diastolica'] > 70)).mean() * 100

print("\n⚠️ CARGA HIPERTENSIVA (% de tomas por encima del límite):")
print(f"   - Diurna (Límite 140/90): Sistólica {carga_dia_sys:.1f}% | Diastólica {carga_dia_dia:.1f}%")
print(f"   - Nocturna (Límite 120/70): Sistólica {carga_noche_sys:.1f}% | Diastólica {carga_noche_dia:.1f}%")

# 4. Visualización profesional de doble eje
fig, ax1 = plt.subplots(figsize=(15, 6))

# Eje 1: Presión Arterial (48 puntos)
ax1.plot(df.index, df['Sistolica'], label='Sistólica', color='#d62728', marker='.', linewidth=1.5, markersize=6)
ax1.plot(df.index, df['Diastolica'], label='Diastólica', color='#1f77b4', marker='.', linewidth=1.5, markersize=6)

# Líneas de referencia clínica globales
ax1.axhline(120, color='#d62728', linestyle='--', alpha=0.4, label='Ref. Sistólica (120)')
ax1.axhline(80, color='#1f77b4', linestyle='--', alpha=0.4, label='Ref. Diastólica (80)')

# 🌟 NUEVO: Líneas de MEDIANA por período (segmentadas)
# Mañana (índices 0 a 15)
ax1.hlines(y=med_sys_manana, xmin=0, xmax=15, color='darkred', linestyle='-.', linewidth=2.5, alpha=0.8)
ax1.hlines(y=med_dia_manana, xmin=0, xmax=15, color='darkblue', linestyle='-.', linewidth=2.5, alpha=0.8)
# Tarde (índices 16 a 31)
ax1.hlines(y=med_sys_tarde, xmin=16, xmax=31, color='darkred', linestyle='-.', linewidth=2.5, alpha=0.8)
ax1.hlines(y=med_dia_tarde, xmin=16, xmax=31, color='darkblue', linestyle='-.', linewidth=2.5, alpha=0.8)
# Noche (índices 32 a 47)
ax1.hlines(y=med_sys_noche, xmin=32, xmax=47, color='darkred', linestyle='-.', linewidth=2.5, alpha=0.8)
ax1.hlines(y=med_dia_noche, xmin=32, xmax=47, color='darkblue', linestyle='-.', linewidth=2.5, alpha=0.8)

# 🌟 NUEVO: Etiquetas de texto para las medianas (para lectura rápida)
ax1.text(7, med_sys_manana + 3, f'Med: {med_sys_manana:.0f}', color='darkred', fontsize=9, fontweight='bold', ha='center')
ax1.text(23, med_sys_tarde + 3, f'Med: {med_sys_tarde:.0f}', color='darkred', fontsize=9, fontweight='bold', ha='center')
ax1.text(39, med_sys_noche + 3, f'Med: {med_sys_noche:.0f}', color='darkred', fontsize=9, fontweight='bold', ha='center')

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
# Agregamos un "proxy" para explicar la línea de mediana en la leyenda
from matplotlib.lines import Line2D
mediana_line = Line2D([0], [0], color='darkred', linestyle='-.', linewidth=2.5, label='Mediana por período')
ax1.legend(lineas1 + lineas2 + [mediana_line], etiquetas1 + etiquetas2 + ['Mediana por período'], loc='upper center', bbox_to_anchor=(0.5, -0.15), ncol=3)

plt.tight_layout()
plt.savefig('resultado_mapa.png', dpi=300, bbox_inches='tight')
print("\n✅ Gráfico clínico actualizado con medianas visuales guardado como 'resultado_mapa.png'")
