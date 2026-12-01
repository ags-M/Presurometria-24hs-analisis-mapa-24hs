# Manual de usuario · Análisis de MAPA 24hs

**Para:** personal que carga estudios de presurometría. **No se necesitan comandos ni editar archivos a mano.**

---

## 1. Abrir la aplicación

En la carpeta del proyecto, haga doble clic sobre `interfaz_mapa.py`
o ejecute `python3 interfaz_mapa.py` desde una terminal.

La pantalla de inicio muestra el botón **➕ NUEVO ESTUDIO** y la lista de estudios ya guardados.

## 2. Cargar un estudio nuevo

Presione **NUEVO ESTUDIO** y complete los 5 pasos:

| Paso | Qué se carga |
| --- | --- |
| 1 · Datos del paciente | Nombre, apellido, edad, sexo, fecha del estudio y médico solicitante. |
| 2 · Información clínica | Condiciones (casillas o texto libre), medicación, motivo y observaciones. |
| 3 · Configuración | Intervalo de medición y horarios de inicio/fin del sueño (por defecto 22:00 y 06:00). |
| 4 · Mediciones | **Cargar CSV** del monitor (o `planilla_paciente.csv`) **o** ingresar las tomas manualmente en la tabla. |
| 5 · Resultados | Revise el gráfico y el informe. Si está conforme, presione **Guardar estudio**. |

Use **Siguiente** y **Anterior** para moverse. El estado de cada paso se muestra abajo de la ventana.

## 3. Ver un estudio guardado

En la pantalla de inicio, seleccione el estudio en la lista y presione
**Ver estudio (informe y gráfico)**. Se abre el informe y el gráfico correspondiente.

## 4. Qué se guarda

Se crean automáticamente en la carpeta `informes/`:

- `informe_<Paciente>_<Fecha>.txt` — informe clínico.
- `grafico_<Paciente>_<Fecha>.png` — gráfico de presión y glucemia.
- `paciente_<Paciente>_<Fecha>.json` y `mediciones_<Paciente>_<Fecha>.csv` — copia de lo cargado.

También se actualiza `resultado_mapa.png` con el último gráfico generado.
Si repite paciente y fecha, se agrega `_2`, `_3`… **nunca se sobrescribe un estudio anterior.**

---

## 5. Reglas de oro

1. **No edite** `paciente.json` ni los CSV a mano: los datos se cargan en el asistente.
2. Un MAPA 24hs necesita **al menos 24 tomas**. Con menos mediciones el programa avisa y no guarda.
3. Las horas se escriben **HH:MM** (por ejemplo `06:30`).
4. Debe haber tomas **de día y de noche** para calcular el *dipping*.
5. Revise siempre el paso 5 antes de guardar; después puede volver a abrir el estudio desde el inicio.
6. **No borre ni mueva la carpeta `informes/`**: ahí viven los estudios.

## 6. Si aparece un aviso

| Aviso | Qué hacer |
| --- | --- |
| «Solo hay N mediciones…» | Cargue el CSV completo o agregue las tomas que falten. |
| «Hora con formato inválido» | Corrija la hora a `HH:MM` en la tabla o en el CSV. |
| «Faltan valores de sistólica/diastólica» | Complete las filas vacías; una toma sin presión no se puede analizar. |
| «Valores fuera de rango» | Revise la medición: sistólica 60-250, diastólica 30-150, glucemia 20-600. |
| «Sin mediciones nocturnas / diurnas» | Verifique los horarios de sueño en el paso 3 y que haya tomas en ambos períodos. |

Si el problema persiste, reinicie la aplicación y vuelva a cargar el estudio desde el paso 1.

---

## Criterios de aceptación del estudio ✅

Un estudio se considera terminado cuando:

- [ ] El paso 5 muestra el gráfico y el informe sin valores `nan`.
- [ ] El informe indica paciente, fecha, médico y patrón de *dipping*.
- [ ] Se crearon los cuatro archivos en `informes/`.
- [ ] El estudio aparece en la lista de la pantalla de inicio.

**Soporte:** _(completar con nombre y contacto de la persona responsable)_
