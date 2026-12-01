import pandas as pd
import matplotlib.pyplot as plt
import json
import os
from datetime import datetime

# ============================================================
# 1. CARGA DE DATOS DEL PACIENTE (desde JSON)
# ============================================================
try:
    with open('paciente.json', 'r', encoding='utf-8') as f:
        datos_paciente = json.load(f)
except FileNotFoundError:
    print("❌ Error: No se encontró 'paciente.json'.")
    print("   Crea el archivo con los datos clínicos del paciente.")
    exit(1)

pac = datos_paciente['paciente']
cli = datos_paciente['clinica']
cfg = datos_paciente['configuracion']

nombre_archivo = f"{pac['nombre']}{pac['apellido']}"
fecha_estudio = pac['fecha_estudio']

# ============================================================
# 2. CARGA DE MEDICIONES (desde CSV)
# ============================================================
df = pd.read_csv('datos_mapa_24hs.csv')

# Segmentación automática según configuración del JSON
hora_inicio = cfg['hora_inicio_sueno']
hora_fin = cfg['hora_fin_sueno']

# Convertir Hora a datetime para poder comparar
df['Hora_dt'] = pd.to_datetime(df['Hora'], format='%H:%M').dt.time
from datetime import time
t_inicio = datetime.strptime(hora_inicio, '%H:%M').time()
t_fin = datetime.strptime(hora_fin, '%H:%M').time()

# Clasificar en Día/Noche según el horario definido
def es_noche(hora):
    if t_inicio <= t_fin:
        return t_inicio <= hora <= t_fin
    else:  # Cruza medianoche (ej: 22:00 a 06:00)
        return hora >= t_inicio or hora <= t_fin

df['Es_Noche'] = df['Hora_dt'].apply(es_noche)
dia = df[~df['Es_Noche']]
noche = df[df['Es_Noche']]

# ============================================================
# 3. CÁLCULOS CLÍNICOS
# ============================================================
mediana_sys_24h = df['Sistolica'].median()
mediana_dia_24h = df['Diastolica'].median()

media_sys_dia = dia['Sistolica'].mean()
media_dia_dia = dia['Diastolica'].mean()
media_sys_noche = noche['Sistolica'].mean()
media_dia_noche = noche['Diastolica'].mean()

# Dipping
dip_sys = ((media_sys_dia - media_sys_noche) / media_sys_dia) * 100
if 10 <= dip_sys <= 20:
    patron = "Dipper (Descenso normal)"
elif dip_sys < 10:
    patron = "Non-Dipper (Descenso insuficiente)"
elif dip_sys > 20:
    patron = "Extreme Dipper (Descenso excesivo)"
else:
    patron = "Riser (Ascenso nocturno)"

# Carga hipertensiva
carga_sys_dia = (dia['Sistolica'] > 140).mean() * 100 if len(dia) > 0 else 0
carga_dia_dia = (dia['Diastolica'] > 90).mean() * 100 if len(dia) > 0 else 0
carga_sys_noche = (noche['Sistolica'] > 120).mean() * 100 if len(noche) > 0 else 0
carga_dia_noche = (noche['Diastolica'] > 70).mean() * 100 if len(noche) > 0 else 0

# Variabilidad
sd_sys_24h = df['Sistolica'].std()
presion_pulso = mediana_sys_24h - mediana_dia_24h

# ============================================================
# 4. GENERACIÓN DEL INFORME
# ============================================================
lineas_informe = []
def agregar(texto=""):
    lineas_informe.append(texto)
    print(texto)

agregar("=" * 70)
agregar("🩺 INFORME CLÍNICO DE MAPA 24hs")
agregar("=" * 70)
agregar(f"Paciente: {pac['nombre']} {pac['apellido']}")
agregar(f"Edad: {pac['edad']} años | Sexo: {pac['sexo']}")
agregar(f"Fecha del estudio: {fecha_estudio}")
agregar(f"Médico solicitante: {cli['medico_solicitante']}")
agregar(f"Motivo: {cli['motivo_estudio']}")
agregar(f"Condiciones: {', '.join(cli['condiciones'])}")
agregar(f"Medicación actual: {cli['medicacion_actual']}")
if cli['observaciones']:
    agregar(f"Observaciones: {cli['observaciones']}")

agregar(f"\n📊 1. RESUMEN DE PRESIONES:")
agregar(f"   Total de tomas válidas: {len(df)}")
agregar(f"   24hs: {mediana_sys_24h:.0f}/{mediana_dia_24h:.0f} mmHg (Mediana)")
agregar(f"   Día:  {media_sys_dia:.0f}/{media_dia_dia:.0f} mmHg (Media) - {len(dia)} tomas")
agregar(f"   Noche:{media_sys_noche:.0f}/{media_dia_noche:.0f} mmHg (Media) - {len(noche)} tomas")

agregar(f"\n🌙 2. PATRÓN CIRCADIANO (DIPPING):")
agregar(f"   Descenso sistólico nocturno: {dip_sys:.1f}%")
agregar(f"   Clasificación: {patron}")

agregar(f"\n⚠️ 3. CARGA HIPERTENSIVA (% de tomas sobre límite):")
agregar(f"   Día (>140/90):    Sistólica {carga_sys_dia:.1f}% | Diastólica {carga_dia_dia:.1f}%")
agregar(f"   Noche (>120/70):  Sistólica {carga_sys_noche:.1f}% | Diastólica {carga_dia_noche:.1f}%")
agregar("   (Nota clínica: >25% se considera anormal)")

agregar(f"\n📈 4. VARIABILIDAD Y RIGIDEZ ARTERIAL:")
agregar(f"   Desvío Estándar Sistólico (24hs): {sd_sys_24h:.1f} mmHg")
agregar(f"   Presión de Pulso (Mediana): {presion_pulso:.0f} mmHg")

agregar(f"\n💡 5. CONCLUSIÓN CLÍNICA SUGERIDA:")
agregar("   • Los hallazgos deben ser correlacionados con la clínica del paciente.")
agregar("   • Se sugiere derivación al especialista para evaluación integral.")

# Alertas dinámicas
alertas = []
if carga_dia_noche > 25:
    alertas.append("Carga diastólica nocturna elevada (>25%). Evaluar cronoterapia.")
if df['Sistolica'].max() > 150:
    alertas.append(f"Picos sistólicos elevados (Máx: {df['Sistolica'].max():.1f} mmHg).")
if presion_pulso > 60:
    alertas.append("Presión de pulso elevada, sugestiva de rigidez arterial.")
if "Non-Dipper" in patron or "Riser" in patron:
    alertas.append(f"Patrón {patron.split('(')[0]} - Riesgo cardiovascular aumentado.")

if alertas:
    for a in alertas:
        agregar(f"   • ⚠️ ALERTA: {a}")
else:
    agregar("   • ✅ Sin alertas críticas detectadas.")

agregar("=" * 70)

# ============================================================
# 5. GUARDAR INFORME EN ARCHIVO DE TEXTO
# ============================================================
os.makedirs('informes', exist_ok=True)
nombre_archivo_txt = f"informes/informe_{nombre_archivo}_{fecha_estudio.replace('-', '')}.txt"
with open(nombre_archivo_txt, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lineas_informe))
print(f"\n📄 Informe guardado en: {nombre_archivo_txt}")

# ============================================================
# 6. GRÁFICO CLÍNICO
# ============================================================
fig, ax1 = plt.subplots(figsize=(15, 6))

ax1.plot(df.index, df['Sistolica'], label='Sistólica', color='#d62728', 
         marker='.', linewidth=1.5, markersize=6)
ax1.plot(df.index, df['Diastolica'], label='Diastólica', color='#1f77b4', 
         marker='.', linewidth=1.5, markersize=6)

ax1.axhline(120, color='#d62728', linestyle='--', alpha=0.4)
ax1.axhline(80, color='#1f77b4', linestyle='--', alpha=0.4)

info_text = (f"Paciente: {pac['nombre']} {pac['apellido']}\n"
             f"Patrón: {patron.split('(')[0]}\n"
             f"Carga Diurna: {carga_sys_dia:.0f}% | Nocturna: {carga_sys_noche:.0f}%")
plt.figtext(0.02, 0.02, info_text, fontsize=10, weight='bold',
            bbox=dict(facecolor='white', alpha=0.9, edgecolor='red', boxstyle='round,pad=0.5'))

ax1.set_ylabel('Presión Arterial (mmHg)', fontsize=12, fontweight='bold')
ax1.set_title(f'MAPA 24hs - {pac["nombre"]} {pac["apellido"]} ({pac["edad"]} años)', 
              fontsize=13, fontweight='bold')
ax1.set_xticks(df.index)
ax1.set_xticklabels(df['Hora'], rotation=45, fontsize=9)
ax1.set_ylim(60, 180)

# Glucemia (si existe)
if 'Glucemia' in df.columns and df['Glucemia'].notna().any():
    ax2 = ax1.twinx()
    df_glucemia = df.dropna(subset=['Glucemia'])
    ax2.scatter(df_glucemia.index, df_glucemia['Glucemia'], color='#2ca02c', 
                s=150, label='Glucemia', zorder=5, edgecolor='black', marker='D')
    ax2.set_ylabel('Glucemia (mg/dL)', color='#2ca02c', fontsize=12, fontweight='bold')
    ax2.tick_params(axis='y', labelcolor='#2ca02c')
    ax2.set_ylim(0, 200)
    lineas1, etiquetas1 = ax1.get_legend_handles_labels()
    lineas2, etiquetas2 = ax2.get_legend_handles_labels()
    ax1.legend(lineas1 + lineas2, etiquetas1 + etiquetas2, 
               loc='upper center', bbox_to_anchor=(0.5, -0.15), ncol=3)
else:
    ax1.legend(loc='upper center', bbox_to_anchor=(0.5, -0.15), ncol=3)

plt.tight_layout()
nombre_grafico = f"informes/grafico_{nombre_archivo}_{fecha_estudio.replace('-', '')}.png"
plt.savefig(nombre_grafico, dpi=300, bbox_inches='tight')
print(f"📊 Gráfico guardado en: {nombre_grafico}")