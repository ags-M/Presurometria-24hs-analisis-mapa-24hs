import pandas as pd
import matplotlib.pyplot as plt
import os

# ============================================================
# 1. LEER LA PLANILLA Y SEPARAR LAS DOS SECCIONES
# ============================================================
planilla = pd.read_csv('planilla_paciente.csv', header=None)

fila_mediciones = planilla[planilla[0] == 'MEDICIONES'].index[0]

datos = planilla.iloc[:fila_mediciones]
datos_dict = dict(zip(datos[0], datos[1]))

mediciones = planilla.iloc[fila_mediciones + 1:].copy()
mediciones.columns = mediciones.iloc[0]
mediciones = mediciones.iloc[1:].reset_index(drop=True)

for col in ['Sistolica', 'Diastolica', 'Glucemia']:
    mediciones[col] = pd.to_numeric(mediciones[col], errors='coerce')

df = mediciones

# ============================================================
# 2. EXTRAER DATOS DEL PACIENTE
# ============================================================
nombre_completo = f"{datos_dict['Nombre']} {datos_dict['Apellido']}"
edad = datos_dict['Edad']
sexo = datos_dict['Sexo']
fecha_estudio = datos_dict['Fecha estudio']
medico = datos_dict['Medico']
condiciones = datos_dict['Condiciones']
medicacion = datos_dict['Medicacion']
hora_inicio_sueno = datos_dict['Hora inicio sueño']
hora_fin_sueno = datos_dict['Hora fin sueño']

fecha_archivo = str(fecha_estudio).replace('-', '')
nombre_archivo = nombre_completo.replace(' ', '')

# ============================================================
# 3. SEGMENTACIÓN DÍA / NOCHE
# ============================================================
df['Hora_dt'] = pd.to_datetime(df['Hora'], format='%H:%M')
h_ini = pd.to_datetime(hora_inicio_sueno, format='%H:%M').time()
h_fin = pd.to_datetime(hora_fin_sueno, format='%H:%M').time()

es_noche = df['Hora_dt'].dt.time.apply(lambda t: (t >= h_ini) or (t < h_fin))
noche = df[es_noche]
dia = df[~es_noche]

# ============================================================
# 4. MÉTRICAS
# ============================================================
mediana_sys_24h = df['Sistolica'].median()
mediana_dia_24h = df['Diastolica'].median()
media_sys_dia = dia['Sistolica'].mean()
media_dia_dia = dia['Diastolica'].mean()
media_sys_noche = noche['Sistolica'].mean()
media_dia_noche = noche['Diastolica'].mean()

dip_sys = ((media_sys_dia - media_sys_noche) / media_sys_dia) * 100
if 10 <= dip_sys <= 20:
    patron = "Dipper (Descenso normal)"
elif dip_sys < 10:
    patron = "Non-Dipper (Descenso insuficiente - Riesgo CV aumentado)"
elif dip_sys > 20:
    patron = "Extreme Dipper (Descenso excesivo)"
else:
    patron = "Riser (Ascenso nocturno - Riesgo CV muy alto)"

carga_sys_dia = (dia['Sistolica'] > 140).mean() * 100
carga_dia_dia = (dia['Diastolica'] > 90).mean() * 100
carga_sys_noche = (noche['Sistolica'] > 120).mean() * 100
carga_dia_noche = (noche['Diastolica'] > 70).mean() * 100

sd_sys_24h = df['Sistolica'].std()
presion_pulso = mediana_sys_24h - mediana_dia_24h

# ============================================================
# 5. INFORME
# ============================================================
lineas = [
    "=" * 65,
    "🩺 INFORME CLÍNICO DE MAPA 24hs",
    "=" * 65,
    f"Paciente: {nombre_completo}, {edad} años, sexo {sexo}",
    f"Fecha estudio: {fecha_estudio} | Médico: {medico}",
    f"Condiciones: {condiciones}",
    f"Medicación: {medicacion}",
    "-" * 65,
    "\n📊 1. RESUMEN DE PRESIONES:",
    f"   24hs: {mediana_sys_24h:.0f}/{mediana_dia_24h:.0f} mmHg (Mediana)",
    f"   Día:  {media_sys_dia:.0f}/{media_dia_dia:.0f} mmHg (Media)",
    f"   Noche:{media_sys_noche:.0f}/{media_dia_noche:.0f} mmHg (Media)",
    "\n🌙 2. PATRÓN CIRCADIANO (DIPPING):",
    f"   Descenso sistólico nocturno: {dip_sys:.1f}%",
    f"   Clasificación: {patron}",
    "\n⚠️ 3. CARGA HIPERTENSIVA:",
    f"   Día (>140/90):    Sistólica {carga_sys_dia:.1f}% | Diastólica {carga_dia_dia:.1f}%",
    f"   Noche (>120/70):  Sistólica {carga_sys_noche:.1f}% | Diastólica {carga_dia_noche:.1f}%",
    "\n📈 4. VARIABILIDAD Y RIGIDEZ ARTERIAL:",
    f"   Desvío Estándar Sistólico (24hs): {sd_sys_24h:.1f} mmHg",
    f"   Presión de Pulso (Mediana): {presion_pulso:.0f} mmHg",
    "=" * 65,
]

if carga_dia_noche > 25:
    lineas.append("   • ⚠️ ALERTA: Carga diastólica nocturna elevada (>25%). Evaluar cronoterapia.")
if df['Sistolica'].max() > 150:
    lineas.append(f"   • ⚠️ ALERTA: Picos sistólicos elevados (Máx: {df['Sistolica'].max():.1f} mmHg).")
if presion_pulso > 60:
    lineas.append("   • ⚠️ ALERTA: Presión de pulso elevada, sugestiva de rigidez arterial.")

texto_informe = "\n".join(lineas)
print(texto_informe)

os.makedirs('informes', exist_ok=True)
archivo_informe = f"informes/informe_{nombre_archivo}_{fecha_archivo}.txt"
with open(archivo_informe, 'w', encoding='utf-8') as f:
    f.write(texto_informe)

# ============================================================
# 6. GRÁFICO
# ============================================================
fig, ax1 = plt.subplots(figsize=(15, 6))
ax1.plot(df.index, df['Sistolica'], label='Sistólica', color='#d62728', marker='.', linewidth=1.5)
ax1.plot(df.index, df['Diastolica'], label='Diastólica', color='#1f77b4', marker='.', linewidth=1.5)
ax1.axhline(120, color='#d62728', linestyle='--', alpha=0.4)
ax1.axhline(80, color='#1f77b4', linestyle='--', alpha=0.4)

info_text = f"Patrón: {patron.split('(')[0]}\nCarga Diastólica Nocturna: {carga_dia_noche:.0f}%"
plt.figtext(0.02, 0.02, info_text, fontsize=10, weight='bold',
            bbox=dict(facecolor='white', alpha=0.9, edgecolor='red', boxstyle='round,pad=0.5'))

ax1.set_ylabel('Presión Arterial (mmHg)', fontsize=12, fontweight='bold')
ax1.set_title(f'MAPA 24hs: {nombre_completo}\n({edad} años, {condiciones})',
              fontsize=13, fontweight='bold')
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

print(f"\n✅ Informe: {archivo_informe}")
print(f"✅ Gráfico: {archivo_grafico}")