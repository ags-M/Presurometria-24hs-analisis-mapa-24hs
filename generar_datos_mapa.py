import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# 1. Generar exactamente 48 horarios (cada 30 min, empezando a las 06:00)
inicio = datetime(2026, 12, 1, 6, 0)
horarios = [inicio + timedelta(minutes=30*i) for i in range(48)]

# 2. Función para clasificar los 3 grupos de 8 horas (16 tomas c/u)
def obtener_periodo(hora):
    h = hora.hour
    if 6 <= h < 14:
        return 'Mañana (06:00-13:30)'
    elif 14 <= h < 22:
        return 'Tarde (14:00-21:30)'
    else:
        return 'Noche (22:00-05:30)'

periodos = [obtener_periodo(h) for h in horarios]

# 3. Simular las 48 tomas de TA con fisiología realista
sistolicas, diastolicas, glucemias = [], [], []

for i, h in enumerate(horarios):
    hora = h.hour
    minuto = h.minute
    
    # Valores base según el período (Fisiología: descenso nocturno)
    if 'Mañana' in periodos[i]:
        sys_base, dia_base = 130, 85  # Pico matutino fisiológico
    elif 'Tarde' in periodos[i]:
        sys_base, dia_base = 125, 80  # Estabilidad relativa
    else:
        sys_base, dia_base = 110, 70  # Descenso nocturno (Dipping)

    # Variación aleatoria normal de +/- 5 mmHg para simular realidad
    sys = np.random.normal(sys_base, 5)
    dia = np.random.normal(dia_base, 4)
    glu = np.nan # Glucemia solo se mide a las 06:00 y 18:00

    # CONDICIÓN CLÍNICA: Picos a las 06:00 y 18:00 por DM2 sin tratamiento
    if (hora == 6 and minuto == 0) or (hora == 18 and minuto == 0):
        sys = np.random.normal(158, 3)  # Pico sistólico ~160
        dia = np.random.normal(98, 2)   # Pico diastólico ~100
        glu = 130.0                     # Glucemia alterada
        
    sistolicas.append(round(sys, 1))
    diastolicas.append(round(dia, 1))
    glucemias.append(glu)

# 4. Crear DataFrame y guardar
df = pd.DataFrame({
    'Hora': [h.strftime('%H:%M') for h in horarios],
    'Periodo': periodos,
    'Sistolica': sistolicas,
    'Diastolica': diastolicas,
    'Glucemia': glucemias
})

df.to_csv('datos_mapa_24hs.csv', index=False)
print(f"✅ Éxito: Se generaron {len(df)} registros (48 tomas cada 30 min).")
print("\nPrimeras 5 tomas:")
print(df.head())
