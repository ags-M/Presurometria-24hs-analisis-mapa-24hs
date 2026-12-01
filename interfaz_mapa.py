"""Interfaz gráfica simple para cargar estudios de presurometría 24 hs.

Pensada para personal sin conocimientos técnicos:

  1. Presionar ``NUEVO ESTUDIO``.
  2. Completar los mismos datos que tiene ``paciente.json`` en formularios.
  3. Cargar o ingresar las mediciones.
  4. Ver el gráfico generado con matplotlib y guardar el estudio en ``informes/``.

Ejecutar desde la raíz del proyecto:  python3 interfaz_mapa.py
"""

from __future__ import annotations

import glob
import os
import subprocess
import sys
from datetime import date, datetime, timedelta

import matplotlib.image as mpimg
import pandas as pd
import tkinter as tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
from tkinter import filedialog, messagebox, scrolledtext, ttk
from tkinter.font import Font

from analisis_mapa import (
    CAMPOS_FORM,
    CARPETA_INFORMES,
    RAIZ_PROYECTO,
    a_datos_analisis,
    analizar,
    form_vacio,
    guardar_snapshot,
    leer_json_form,
    leer_mediciones_csv,
    leer_planilla,
    datos_a_form,
)

RUTA_PLANTILLA_JSON = os.path.join(RAIZ_PROYECTO, "paciente.json")
CONDICIONES_COMUNES = [
    "DBT tipo 2", "Sobrepeso", "Hipertensión", "Dislipidemia", "Tabaquismo",
]

COLOR_FONDO = "#f5f8fa"
COLOR_PRIMARIO = "#0b6e75"
COLOR_BOTON = "#26916b"
COLOR_TEXTO = "#26343d"
COLOR_SUAVE = "#667784"


class AppMapa(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Presurometría 24 hs · Gestión de estudios")
        self.geometry("1200x820")
        self.minsize(1000, 700)
        self.configure(bg=COLOR_FONDO)

        self.vars = {campo: tk.StringVar(value="") for campo in CAMPOS_FORM}
        self.vars_condiciones = {c: tk.IntVar(value=0) for c in CONDICIONES_COMUNES}
        self.mediciones_df: pd.DataFrame | None = None
        self.resultado = None
        self.estado = tk.StringVar(value="Bienvenido. Presione NUEVO ESTUDIO para comenzar.")
        self.paso_actual = 0
        self.canvas_resultado = None
        self.barra_resultado = None

        self._configurar_estilos()
        self._construir_inicio()
        self._construir_asistente()
        self._construir_barra_estado()
        self.mostrar_inicio()

    # ------------------------------------------------------------ presentación
    def _configurar_estilos(self) -> None:
        estilo = ttk.Style(self)
        estilo.theme_use("clam")
        estilo.configure(".", background=COLOR_FONDO, foreground=COLOR_TEXTO,
                         font=("Segoe UI", 10))
        estilo.configure("TFrame", background=COLOR_FONDO)
        estilo.configure("TLabelframe", background=COLOR_FONDO)
        estilo.configure("TLabelframe.Label", background=COLOR_FONDO,
                         foreground=COLOR_PRIMARIO, font=("Segoe UI", 10, "bold"))
        estilo.configure("TButton", padding=(10, 6))
        estilo.configure("Verde.TButton", background=COLOR_BOTON, foreground="white",
                         font=("Segoe UI", 10, "bold"))
        estilo.map("Verde.TButton", background=[("active", "#1f7757")],
                   foreground=[("active", "white")])
        estilo.configure("Gran.TButton", background=COLOR_BOTON, foreground="white",
                         font=("Segoe UI", 15, "bold"))
        estilo.map("Gran.TButton", background=[("active", "#1f7757")],
                   foreground=[("active", "white")])
        estilo.configure("TNotebook.Tab", padding=(12, 6))
        estilo.configure("Tabla.Treeview", rowheight=24)

    def _construir_barra_estado(self) -> None:
        barra = ttk.Frame(self, padding=(14, 6))
        barra.pack(fill="x", side="bottom")
        ttk.Label(barra, textvariable=self.estado, foreground=COLOR_SUAVE).pack(anchor="w")

    def _decir(self, mensaje: str) -> None:
        self.estado.set(mensaje)

    # ------------------------------------------------------------------- inicio
    def _construir_inicio(self) -> None:
        self.inicio = ttk.Frame(self, padding=(26, 20))

        titulo = ttk.Label(
            self.inicio, text="Presurometría 24 hs", font=Font(size=24, weight="bold"),
            foreground=COLOR_PRIMARIO,
        )
        titulo.pack(anchor="w")
        ttk.Label(
            self.inicio,
            text="Cargue un estudio nuevo o consulte los estudios ya guardados.",
            font=("Segoe UI", 12), foreground=COLOR_SUAVE,
        ).pack(anchor="w", pady=(4, 18))

        boton_nuevo = ttk.Button(
            self.inicio, text="➕   NUEVO ESTUDIO", style="Gran.TButton",
            command=self.nuevo_estudio, width=26,
        )
        boton_nuevo.pack(anchor="w", ipady=12)
        ttk.Label(
            self.inicio,
            text="El asistente lo guiará paso a paso para completar los datos del paciente y las mediciones.",
            foreground=COLOR_SUAVE,
        ).pack(anchor="w", pady=(8, 22))

        guardados = ttk.LabelFrame(
            self.inicio, text=" Estudios guardados en informes/ ", padding=12
        )
        guardados.pack(fill="both", expand=True)

        marco = ttk.Frame(guardados)
        marco.pack(fill="both", expand=True)
        self.lista = ttk.Treeview(
            marco, columns=("Paciente", "Fecha", "Archivo"), show="headings",
            style="Tabla.Treeview",
        )
        self.lista.heading("Paciente", text="Paciente")
        self.lista.heading("Fecha", text="Fecha del estudio")
        self.lista.heading("Archivo", text="Archivo")
        self.lista.column("Paciente", width=280, anchor="w")
        self.lista.column("Fecha", width=160, anchor="center")
        self.lista.column("Archivo", width=320, anchor="w")
        scroll = ttk.Scrollbar(marco, orient="vertical", command=self.lista.yview)
        self.lista.configure(yscrollcommand=scroll.set)
        self.lista.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.lista.bind("<Double-1>", self.ver_estudio)

        acciones = ttk.Frame(guardados)
        acciones.pack(fill="x", pady=(10, 0))
        ttk.Button(acciones, text="Ver estudio (informe y gráfico)",
                   command=self.ver_estudio).pack(side="left")
        ttk.Button(acciones, text="Actualizar lista",
                   command=self.actualizar_lista).pack(side="left", padx=6)
        ttk.Button(acciones, text="Abrir carpeta informes/",
                   command=lambda: self.abrir_ruta(CARPETA_INFORMES)).pack(side="left")

        utilidades = ttk.Frame(self.inicio)
        utilidades.pack(fill="x", pady=(16, 0))
        ttk.Button(utilidades, text="Explorar carpetas del proyecto",
                   command=self.abrir_explorador).pack(side="left")
        ttk.Button(utilidades, text="Ver plantilla paciente.json",
                   command=lambda: self.abrir_ruta(RUTA_PLANTILLA_JSON)).pack(side="left", padx=6)

    def actualizar_lista(self) -> None:
        for hijo in self.lista.get_children():
            self.lista.delete(hijo)
        for ruta in sorted(glob.glob(os.path.join(CARPETA_INFORMES, "informe_*.txt"))):
            try:
                with open(ruta, "r", encoding="utf-8") as archivo:
                    lineas = archivo.read().splitlines()
            except OSError:
                continue

            def buscar(prefijo: str) -> str:
                return next(
                    (linea.split(":", 1)[1].strip() for linea in lineas
                     if linea.startswith(prefijo)), ""
                )

            fecha = buscar("Fecha estudio:").split("|")[0].strip()
            self.lista.insert(
                "", "end",
                values=(buscar("Paciente:"), fecha, os.path.basename(ruta)),
            )
        self._decir(f"{len(self.lista.get_children())} estudios guardados.")

    def ver_estudio(self, _evento=None) -> None:
        seleccion = self.lista.selection()
        if not seleccion:
            messagebox.showinfo("Sin selección", "Seleccione un estudio de la lista.")
            return
        archivo = self.lista.item(seleccion[0], "values")[2]
        sufijo = archivo[len("informe_"):-len(".txt")]
        ruta_informe = os.path.join(CARPETA_INFORMES, archivo)
        ruta_grafico = os.path.join(CARPETA_INFORMES, f"grafico_{sufijo}.png")

        ventana = tk.Toplevel(self)
        ventana.title(f"Estudio: {sufijo.replace('_', ' ')}")
        ventana.geometry("1150x760")
        ventana.transient(self)

        titulo = ttk.Label(
            ventana, text=f"Estudio guardado · {sufijo.replace('_', ' ')}",
            font=Font(size=15, weight="bold"), foreground=COLOR_PRIMARIO,
        )
        titulo.pack(anchor="w", padx=16, pady=(12, 8))

        cuerpo = ttk.PanedWindow(ventana, orient="horizontal")
        cuerpo.pack(fill="both", expand=True, padx=12, pady=6)
        izq = ttk.Frame(cuerpo)
        derecho = ttk.Frame(cuerpo)
        cuerpo.add(izq, weight=3)
        cuerpo.add(derecho, weight=2)

        ttk.Label(izq, text="Gráfico de presión arterial y glucemia (matplotlib)",
                  font=("Segoe UI", 10, "bold")).pack(anchor="w")
        marco_grafico = ttk.Frame(izq)
        marco_grafico.pack(fill="both", expand=True, pady=(6, 0))
        if os.path.exists(ruta_grafico):
            try:
                imagen = mpimg.imread(ruta_grafico)
                figura = Figure(figsize=(12, 5))
                ejes = figura.subplots()
                ejes.imshow(imagen)
                ejes.axis("off")
                figura.tight_layout(pad=0.5)
                lienzo = FigureCanvasTkAgg(figura, master=marco_grafico)
                lienzo.draw()
                lienzo.get_tk_widget().pack(fill="both", expand=True)
                barra = NavigationToolbar2Tk(lienzo, marco_grafico, pack_toolbar=False)
                barra.update()
                barra.pack(fill="x")
            except Exception as error:
                ttk.Label(marco_grafico, text=f"No se pudo mostrar el gráfico: {error}").pack()
        else:
            ttk.Label(marco_grafico, text="No se encontró el archivo del gráfico.").pack()

        ttk.Label(derecho, text="Informe clínico",
                  font=("Segoe UI", 10, "bold")).pack(anchor="w")
        texto = scrolledtext.ScrolledText(derecho, wrap="word", font=("Consolas", 10))
        texto.pack(fill="both", expand=True, pady=(6, 0))
        try:
            with open(ruta_informe, "r", encoding="utf-8") as archivo:
                texto.insert("1.0", archivo.read())
        except OSError as error:
            texto.insert("1.0", f"No se pudo leer el informe: {error}")
        texto.configure(state="disabled")

        ttk.Button(ventana, text="Abrir carpeta informes/",
                   command=lambda: self.abrir_ruta(CARPETA_INFORMES)).pack(pady=10)

    # --------------------------------------------------------------- asistente
    def _construir_asistente(self) -> None:
        self.asistente = ttk.Frame(self, padding=(20, 14))
        self.etiqueta_paso = ttk.Label(
            self.asistente, text="", font=Font(size=17, weight="bold"),
            foreground=COLOR_PRIMARIO,
        )
        self.etiqueta_paso.pack(anchor="w")
        self.etiqueta_ayuda = ttk.Label(
            self.asistente, text="", foreground=COLOR_SUAVE, wraplength=1050,
            justify="left",
        )
        self.etiqueta_ayuda.pack(anchor="w", pady=(4, 12))

        self.marco_pasos = ttk.Frame(self.asistente)
        self.marco_pasos.pack(fill="both", expand=True)

        self.pasos = [
            self._paso_paciente(),
            self._paso_clinica(),
            self._paso_configuracion(),
            self._paso_mediciones(),
            self._paso_resultados(),
        ]

        navegacion = ttk.Frame(self.asistente)
        navegacion.pack(fill="x", pady=(12, 0))
        self.boton_volver = ttk.Button(navegacion, text="← Anterior", command=self.paso_anterior)
        self.boton_volver.pack(side="left")
        self.boton_cancelar = ttk.Button(navegacion, text="Cancelar", command=self.mostrar_inicio)
        self.boton_cancelar.pack(side="left", padx=8)
        self.boton_siguiente = ttk.Button(
            navegacion, text="Siguiente →", style="Verde.TButton",
            command=self.paso_siguiente,
        )
        self.boton_siguiente.pack(side="right")

    def _paso_paciente(self) -> ttk.Frame:
        marco = ttk.Frame(self.marco_pasos)
        seccion = ttk.LabelFrame(marco, text=" Datos personales ", padding=16)
        seccion.pack(fill="x")

        campos = [
            ("Nombre", "nombre", 0, 0),
            ("Apellido", "apellido", 0, 1),
            ("Edad", "edad", 1, 0),
            ("Sexo", "sexo", 1, 1),
            ("Fecha del estudio", "fecha_estudio", 2, 0),
            ("Médico solicitante", "medico_solicitante", 2, 1),
        ]
        for etiqueta, clave, fila, columna in campos:
            ttk.Label(seccion, text=etiqueta).grid(row=fila * 2, column=columna,
                                                   sticky="w", pady=(4, 0), padx=(0, 16))
            ancho = 10 if clave == "edad" else 26
            entrada = ttk.Entry(seccion, textvariable=self.vars[clave], width=ancho,
                                font=("Segoe UI", 11))
            entrada.grid(row=fila * 2 + 1, column=columna, sticky="ew",
                         padx=(0, 16), pady=(2, 8))
            if clave == "sexo":
                entrada.configure(state="readonly")
                combo = ttk.Combobox(
                    seccion, textvariable=self.vars[clave],
                    values=["M", "F", "Otro"], state="readonly", width=ancho,
                    font=("Segoe UI", 11),
                )
                combo.grid(row=fila * 2 + 1, column=columna, sticky="ew",
                           padx=(0, 16), pady=(2, 8))
            seccion.columnconfigure(columna, weight=1)

        fecha_frame = ttk.Frame(seccion)
        fecha_frame.grid(row=6, column=0, columnspan=2, sticky="w", pady=(2, 4))
        ttk.Label(fecha_frame, text="Formato: AAAA-MM-DD (ej.: 2026-12-01)  ",
                  foreground=COLOR_SUAVE).pack(side="left")
        ttk.Button(fecha_frame, text="Usar la fecha de hoy",
                   command=self._fecha_hoy).pack(side="left")

        ttk.Label(
            marco,
            text="Los campos con Nombre, Apellido y Fecha del estudio son obligatorios.",
            foreground=COLOR_SUAVE,
        ).pack(anchor="w", pady=(12, 0))
        return marco

    def _paso_clinica(self) -> ttk.Frame:
        marco = ttk.Frame(self.marco_pasos)
        seccion = ttk.LabelFrame(marco, text=" Información clínica ", padding=16)
        seccion.pack(fill="x")

        ttk.Label(seccion, text="Condiciones (marque las que correspondan)").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(4, 0)
        )
        casillas = ttk.Frame(seccion)
        casillas.grid(row=1, column=0, columnspan=2, sticky="w", pady=(6, 6))
        for indice, texto in enumerate(CONDICIONES_COMUNES):
            ttk.Checkbutton(
                casillas, text=texto, variable=self.vars_condiciones[texto],
                command=self._sincronizar_condiciones,
            ).grid(row=indice // 3, column=indice % 3, sticky="w", padx=(0, 22), pady=2)

        ttk.Label(seccion, text="Condiciones (también puede escribir otras, separadas por ;)").grid(
            row=2, column=0, columnspan=2, sticky="w", pady=(4, 0)
        )
        ttk.Entry(seccion, textvariable=self.vars["condiciones"], width=80,
                  font=("Segoe UI", 11)).grid(row=3, column=0, columnspan=2,
                                              sticky="ew", pady=(2, 10))

        campos = [
            ("Medicación actual", "medicacion_actual", 4),
            ("Motivo del estudio", "motivo_estudio", 6),
            ("Observaciones", "observaciones", 8),
        ]
        for etiqueta, clave, fila in campos:
            ttk.Label(seccion, text=etiqueta).grid(row=fila, column=0,
                                                   columnspan=2, sticky="w", pady=(4, 0))
            ttk.Entry(seccion, textvariable=self.vars[clave], width=80,
                      font=("Segoe UI", 11)).grid(row=fila + 1, column=0,
                                                  columnspan=2, sticky="ew", pady=(2, 6))
        seccion.columnconfigure(0, weight=1)
        return marco

    def _paso_configuracion(self) -> ttk.Frame:
        marco = ttk.Frame(self.marco_pasos)
        seccion = ttk.LabelFrame(marco, text=" Configuración del monitoreo ", padding=16)
        seccion.pack(fill="x")

        ttk.Label(seccion, text="Intervalo entre tomas (minutos)").grid(
            row=0, column=0, sticky="w", pady=(4, 0))
        ttk.Combobox(seccion, textvariable=self.vars["intervalo_medicion_min"],
                     values=["15", "30", "60"], state="readonly", width=12,
                     font=("Segoe UI", 11)).grid(row=1, column=0, sticky="w", pady=(2, 10))

        ttk.Label(seccion, text="Hora de inicio del sueño").grid(
            row=0, column=1, sticky="w", pady=(4, 0), padx=(30, 0))
        ttk.Entry(seccion, textvariable=self.vars["hora_inicio_sueno"], width=12,
                  font=("Segoe UI", 11)).grid(row=1, column=1, sticky="w",
                                              pady=(2, 10), padx=(30, 0))

        ttk.Label(seccion, text="Hora de fin del sueño").grid(
            row=0, column=2, sticky="w", pady=(4, 0), padx=(30, 0))
        ttk.Entry(seccion, textvariable=self.vars["hora_fin_sueno"], width=12,
                  font=("Segoe UI", 11)).grid(row=1, column=2, sticky="w",
                                              pady=(2, 10), padx=(30, 0))

        for columna in range(3):
            seccion.columnconfigure(columna, weight=1)

        ttk.Label(
            marco,
            text="Use horas en formato 22:00. El análisis clasifica las tomas en día y noche para calcular el descenso nocturno.",
            foreground=COLOR_SUAVE, wraplength=900, justify="left",
        ).pack(anchor="w", pady=(14, 0))
        return marco

    def _paso_mediciones(self) -> ttk.Frame:
        marco = ttk.Frame(self.marco_pasos)
        superior = ttk.Frame(marco)
        superior.pack(fill="x")

        ttk.Button(
            superior, text="📂 Cargar archivo de mediciones (CSV)",
            command=self.cargar_csv,
        ).pack(side="left")
        ttk.Label(
            superior, text="Acepta el CSV del monitor o la planilla_paciente.csv",
            foreground=COLOR_SUAVE,
        ).pack(side="left", padx=10)

        entrada = ttk.LabelFrame(marco, text=" Agregar una medición manualmente ", padding=10)
        entrada.pack(fill="x", pady=(12, 0))
        self.campos_medicion = {
            "Hora": tk.StringVar(value="06:00"),
            "Sistolica": tk.StringVar(value=""),
            "Diastolica": tk.StringVar(value=""),
            "Glucemia": tk.StringVar(value=""),
        }
        for indice, (etiqueta, variable) in enumerate(self.campos_medicion.items()):
            ttk.Label(entrada, text=etiqueta).grid(row=0, column=indice * 2,
                                                   sticky="w", padx=(0, 6))
            ttk.Entry(entrada, textvariable=variable, width=10).grid(
                row=0, column=indice * 2 + 1, sticky="w", padx=(0, 18)
            )
        ttk.Button(entrada, text="Agregar medición",
                   command=self.agregar_medicion).grid(row=0, column=8, padx=(4, 0))
        ttk.Label(entrada, text="La glucemia es opcional; se mide a las 06:00 y 18:00.",
                  foreground=COLOR_SUAVE).grid(row=1, column=0, columnspan=9,
                                               sticky="w", pady=(8, 0))

        tabla_marco = ttk.Frame(marco)
        tabla_marco.pack(fill="both", expand=True, pady=(12, 0))
        self.tabla = ttk.Treeview(
            tabla_marco,
            columns=("Hora", "Sistolica", "Diastolica", "Glucemia"),
            show="headings", style="Tabla.Treeview",
        )
        for columna in ("Hora", "Sistolica", "Diastolica", "Glucemia"):
            self.tabla.heading(columna, text=columna)
            self.tabla.column(columna, width=140, anchor="center")
        scroll = ttk.Scrollbar(tabla_marco, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll.set)
        self.tabla.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        acciones = ttk.Frame(marco)
        acciones.pack(fill="x", pady=(8, 0))
        ttk.Button(acciones, text="Eliminar fila seleccionada",
                   command=self.eliminar_medicion).pack(side="left")
        ttk.Button(acciones, text="Vaciar tabla", command=self.vaciar_mediciones).pack(
            side="left", padx=6)
        self.etiqueta_mediciones = ttk.Label(acciones, text="0 mediciones cargadas.",
                                             foreground=COLOR_SUAVE)
        self.etiqueta_mediciones.pack(side="right")
        return marco

    def _paso_resultados(self) -> ttk.Frame:
        marco = ttk.Frame(self.marco_pasos)
        cuerpo = ttk.PanedWindow(marco, orient="horizontal")
        cuerpo.pack(fill="both", expand=True)

        izquierda = ttk.Frame(cuerpo)
        derecha = ttk.Frame(cuerpo)
        cuerpo.add(izquierda, weight=3)
        cuerpo.add(derecha, weight=2)

        ttk.Label(izquierda, text="Gráfico generado con matplotlib",
                  font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.marco_resultado = ttk.Frame(izquierda)
        self.marco_resultado.pack(fill="both", expand=True, pady=(6, 0))

        ttk.Label(derecha, text="Informe clínico",
                  font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.informe_texto = scrolledtext.ScrolledText(
            derecha, wrap="word", font=("Consolas", 10), height=16
        )
        self.informe_texto.pack(fill="both", expand=True, pady=(6, 0))

        resumen = ttk.LabelFrame(derecha, text=" Resumen ", padding=10)
        resumen.pack(fill="x", pady=(10, 0))
        self.resumen_etiqueta = ttk.Label(resumen, text="—", justify="left",
                                          foreground=COLOR_TEXTO)
        self.resumen_etiqueta.pack(anchor="w")

        acciones = ttk.Frame(derecha)
        acciones.pack(fill="x", pady=(10, 0))
        ttk.Button(acciones, text="💾 Guardar estudio", style="Verde.TButton",
                   command=self.guardar_estudio).pack(fill="x", ipady=4)
        ttk.Button(acciones, text="Abrir carpeta informes/",
                   command=lambda: self.abrir_ruta(CARPETA_INFORMES)).pack(
                       fill="x", pady=(6, 0))
        return marco

    # ------------------------------------------------------------- navegación
    def mostrar_inicio(self) -> None:
        self.asistente.pack_forget()
        self.inicio.pack(fill="both", expand=True)
        self.actualizar_lista()
        self._decir("Bienvenido. Presione NUEVO ESTUDIO para comenzar.")

    def nuevo_estudio(self) -> None:
        self.inicio.pack_forget()
        self.asistente.pack(fill="both", expand=True)
        valores = form_vacio()
        try:
            plantilla = leer_json_form(RUTA_PLANTILLA_JSON)
            for clave in ("intervalo_medicion_min", "hora_inicio_sueno", "hora_fin_sueno"):
                if plantilla.get(clave):
                    valores[clave] = plantilla[clave]
        except (OSError, ValueError):
            pass
        valores["fecha_estudio"] = date.today().isoformat()
        self.volcar_form(valores)
        for variable in self.vars_condiciones.values():
            variable.set(0)
        self.mediciones_df = None
        self.resultado = None
        self._sincronizar_tabla()
        self._ir_paso(0)

    def _ir_paso(self, numero: int) -> None:
        self.paso_actual = numero
        for indice, paso in enumerate(self.pasos):
            paso.pack_forget()
        self.pasos[numero].pack(fill="both", expand=True)

        titulos = [
            ("Paso 1 de 5 · Datos del paciente",
             "Ingrese los datos personales del paciente tal como figuran en su historia clínica."),
            ("Paso 2 de 5 · Información clínica",
             "Marque las condiciones que correspondan y complete la medicación y las observaciones."),
            ("Paso 3 de 5 · Configuración del monitoreo",
             "Confirme cada cuánto se tomó la presión y el horario de sueño."),
            ("Paso 4 de 5 · Mediciones",
             "Cargue el archivo con las tomas o ingréselas una por una. Se necesitan 24 horas de datos."),
            ("Paso 5 de 5 · Resultados",
             "Revise el gráfico y el informe. Cuando esté conforme, guarde el estudio."),
        ]
        titulo, ayuda = titulos[numero]
        self.etiqueta_paso.configure(text=titulo)
        self.etiqueta_ayuda.configure(text=ayuda)
        self.boton_volver.configure(state="normal" if numero > 0 else "disabled")
        self.boton_siguiente.configure(
            text="Siguiente →" if numero < 4 else "Ir a resultados"
        )
        self.boton_siguiente.pack(side="right")
        if numero < 4:
            self.boton_siguiente.configure(state="normal")
        else:
            self.boton_siguiente.configure(state="disabled")

        if numero == 4:
            self.procesar()

    def paso_siguiente(self) -> None:
        if self.paso_actual == 0 and not self._validar_paciente():
            return
        if self.paso_actual == 2 and not self._validar_configuracion():
            return
        if self.paso_actual == 3 and not self._validar_mediciones():
            return
        self._ir_paso(min(self.paso_actual + 1, 4))

    def paso_anterior(self) -> None:
        if self.paso_actual > 0:
            self._ir_paso(self.paso_actual - 1)

    # -------------------------------------------------------------- formulario
    def form_actual(self) -> dict:
        return {campo: self.vars[campo].get().strip() for campo in CAMPOS_FORM}

    def volcar_form(self, valores: dict) -> None:
        for campo, valor in valores.items():
            if campo in self.vars:
                self.vars[campo].set("" if valor is None else str(valor))

    def _fecha_hoy(self) -> None:
        self.vars["fecha_estudio"].set(date.today().isoformat())

    def _sincronizar_condiciones(self) -> None:
        seleccionadas = [
            texto for texto, variable in self.vars_condiciones.items()
            if variable.get()
        ]
        self.vars["condiciones"].set("; ".join(seleccionadas))

    def _validar_paciente(self) -> bool:
        form = self.form_actual()
        if not form["nombre"] or not form["apellido"]:
            messagebox.showwarning("Faltan datos", "Ingrese el nombre y el apellido del paciente.")
            return False
        if form["edad"] and not form["edad"].isdigit():
            messagebox.showwarning("Edad inválida", "La edad debe ser un número entero.")
            return False
        texto_fecha = form["fecha_estudio"]
        for formato in ("%Y-%m-%d", "%d/%m/%Y"):
            try:
                fecha = datetime.strptime(texto_fecha, formato)
                self.vars["fecha_estudio"].set(fecha.date().isoformat())
                return True
            except ValueError:
                continue
        messagebox.showwarning(
            "Fecha inválida", "Ingrese la fecha del estudio como AAAA-MM-DD (ej.: 2026-12-01)."
        )
        return False

    def _validar_configuracion(self) -> bool:
        for campo, etiqueta in (("hora_inicio_sueno", "inicio del sueño"),
                                ("hora_fin_sueno", "fin del sueño")):
            try:
                hora = datetime.strptime(self.vars[campo].get().strip(), "%H:%M")
                self.vars[campo].set(hora.strftime("%H:%M"))
            except ValueError:
                messagebox.showwarning(
                    "Hora inválida", f"Ingrese la hora de {etiqueta} en formato 22:00."
                )
                return False
        return True

    # -------------------------------------------------------------- mediciones
    def cargar_csv(self) -> None:
        ruta = filedialog.askopenfilename(
            title="Seleccionar archivo de mediciones",
            initialdir=RAIZ_PROYECTO,
            filetypes=[("Archivos CSV", "*.csv"), ("Todos", "*.*")],
        )
        if not ruta:
            return
        try:
            datos, df = leer_planilla(ruta)
            self.volcar_form(datos_a_form(datos))
            self._sincronizar_casillas()
        except Exception:
            try:
                df = leer_mediciones_csv(ruta)
            except Exception as error:
                messagebox.showerror(
                    "No se pudo leer el archivo",
                    f"Verifique que sea un CSV de mediciones con las columnas "
                    f"Hora, Sistolica y Diastolica.\n\n{error}",
                )
                return
        self._poner_mediciones(df)
        self._decir(f"Se cargaron {len(df)} mediciones desde {os.path.basename(ruta)}.")
        messagebox.showinfo("Archivo cargado", f"Se cargaron {len(df)} mediciones.")

    def _sincronizar_casillas(self) -> None:
        condiciones = self.vars["condiciones"].get()
        for texto, variable in self.vars_condiciones.items():
            variable.set(1 if texto.lower() in condiciones.lower() else 0)

    def agregar_medicion(self) -> None:
        hora = self.campos_medicion["Hora"].get().strip()
        try:
            hora = datetime.strptime(hora, "%H:%M").strftime("%H:%M")
        except ValueError:
            messagebox.showwarning("Hora inválida", "Ingrese la hora como 06:30.")
            return

        valores = {}
        for campo in ("Sistolica", "Diastolica", "Glucemia"):
            texto = self.campos_medicion[campo].get().strip().replace(",", ".")
            if not texto:
                valores[campo] = None
                continue
            try:
                numero = float(texto)
            except ValueError:
                messagebox.showwarning("Valor inválido", f"Revise el valor de {campo.lower()}.")
                return
            valores[campo] = int(numero) if numero.is_integer() else numero

        if valores["Sistolica"] is None or valores["Diastolica"] is None:
            messagebox.showwarning(
                "Faltan presiones", "Ingrese la presión sistólica y la diastólica."
            )
            return

        fila = {"Hora": hora, **valores}
        if self.mediciones_df is None:
            self.mediciones_df = pd.DataFrame(columns=list(fila.keys()))
        self.mediciones_df = pd.concat(
            [self.mediciones_df, pd.DataFrame([fila])], ignore_index=True
        )
        self._sincronizar_tabla()
        self.campos_medicion["Hora"].set(self._sugerir_siguiente(hora))
        for campo in ("Sistolica", "Diastolica", "Glucemia"):
            self.campos_medicion[campo].set("")

    def _sugerir_siguiente(self, hora: str) -> str:
        try:
            momentos = pd.to_datetime(self.mediciones_df["Hora"], format="%H:%M")
            ultimo = momentos.max()
            return (ultimo + timedelta(minutes=30)).strftime("%H:%M")
        except Exception:
            return hora

    def eliminar_medicion(self) -> None:
        seleccion = self.tabla.selection()
        if not seleccion or self.mediciones_df is None:
            messagebox.showinfo("Sin selección", "Seleccione una fila para eliminar.")
            return
        indice = self.tabla.index(seleccion[0])
        self.mediciones_df = self.mediciones_df.drop(
            self.mediciones_df.index[indice]
        ).reset_index(drop=True)
        self._sincronizar_tabla()

    def vaciar_mediciones(self) -> None:
        if self.mediciones_df is not None and not messagebox.askyesno(
            "Confirmar", "¿Eliminar todas las mediciones cargadas?"
        ):
            return
        self.mediciones_df = None
        self._sincronizar_tabla()

    def _poner_mediciones(self, df: pd.DataFrame) -> None:
        self.mediciones_df = df.reset_index(drop=True)
        self._sincronizar_tabla()

    def _sincronizar_tabla(self) -> None:
        for hijo in self.tabla.get_children():
            self.tabla.delete(hijo)
        if self.mediciones_df is not None:
            for _, fila in self.mediciones_df.iterrows():
                valores = []
                for columna in ("Hora", "Sistolica", "Diastolica", "Glucemia"):
                    valor = fila.get(columna)
                    if valor is None or (isinstance(valor, float) and pd.isna(valor)):
                        valores.append("")
                    else:
                        valores.append(valor)
                self.tabla.insert("", "end", values=tuple(valores))
        cantidad = 0 if self.mediciones_df is None else len(self.mediciones_df)
        self.etiqueta_mediciones.configure(text=f"{cantidad} mediciones cargadas.")

    def _validar_mediciones(self) -> bool:
        if self.mediciones_df is None or self.mediciones_df.empty:
            messagebox.showwarning(
                "Sin mediciones", "Cargue el archivo de mediciones o agregue las tomas manualmente."
            )
            return False
        for columna in ("Hora", "Sistolica", "Diastolica"):
            if columna not in self.mediciones_df.columns:
                messagebox.showwarning("Datos incompletos", f"Falta la columna {columna}.")
                return False
        if self.mediciones_df["Sistolica"].isna().any() or \
                self.mediciones_df["Diastolica"].isna().any():
            messagebox.showwarning(
                "Datos incompletos", "Hay filas sin presión sistólica o diastólica."
            )
            return False
        return True

    # --------------------------------------------------------------- resultados
    def procesar(self) -> None:
        if not self._validar_mediciones():
            self._ir_paso(3)
            return
        try:
            self.resultado = analizar(
                self.mediciones_df, a_datos_analisis(self.form_actual()), guardar=False
            )
        except Exception as error:
            messagebox.showerror("No se pudo procesar el estudio", str(error))
            return

        self.informe_texto.delete("1.0", "end")
        self.informe_texto.insert("1.0", self.resultado["informe"])

        metricas = self.resultado["metricas"]
        self.resumen_etiqueta.configure(
            text=(
                f"Mediana 24 hs: {metricas['mediana_sys_24h']:.0f}/"
                f"{metricas['mediana_dia_24h']:.0f} mmHg\n"
                f"Patrón: {metricas['patron'].split('(')[0].strip()}\n"
                f"Descenso nocturno: {metricas['dip_sys']:.1f}%\n"
                f"Carga diastólica nocturna: {metricas['carga_dia_noche']:.0f}%"
            )
        )

        for widget in (self.barra_resultado,
                       self.canvas_resultado and self.canvas_resultado.get_tk_widget()):
            if widget is not None and widget.winfo_exists():
                widget.destroy()

        self.canvas_resultado = FigureCanvasTkAgg(
            self.resultado["figura"], master=self.marco_resultado
        )
        self.canvas_resultado.draw()
        self.canvas_resultado.get_tk_widget().pack(fill="both", expand=True)
        self.barra_resultado = NavigationToolbar2Tk(
            self.canvas_resultado, self.marco_resultado, pack_toolbar=False
        )
        self.barra_resultado.update()
        self.barra_resultado.pack(fill="x")
        self._decir("Estudio procesado. Revise el gráfico y guarde cuando esté conforme.")

    def guardar_estudio(self) -> None:
        if self.resultado is None:
            messagebox.showinfo("Sin resultados", "Primero procese el estudio.")
            return
        try:
            form = self.form_actual()
            resultado = analizar(
                self.mediciones_df, a_datos_analisis(form), guardar=True
            )
            copias = guardar_snapshot(form, self.mediciones_df)
        except Exception as error:
            messagebox.showerror("No se pudo guardar el estudio", str(error))
            return
        self.actualizar_lista()
        self._decir(f"Estudio guardado: {os.path.basename(resultado['ruta_informe'])}")
        messagebox.showinfo(
            "Estudio guardado correctamente",
            f"Se guardaron en la carpeta informes/:\n\n"
            f"• {os.path.basename(resultado['ruta_informe'])}\n"
            f"• {os.path.basename(resultado['ruta_grafico'])}\n"
            f"• {os.path.basename(resultado['ruta_grafico_general'])} (gráfico general)\n"
            f"• {os.path.basename(copias['ruta_json'])}\n"
            f"• {os.path.basename(copias['ruta_csv'])}",
        )

    # --------------------------------------------------------------- utilidades
    def abrir_explorador(self) -> None:
        ventana = tk.Toplevel(self)
        ventana.title("Carpetas del proyecto")
        ventana.geometry("900x620")
        ventana.transient(self)
        ttk.Label(
            ventana, text=f"Proyecto: {RAIZ_PROYECTO}",
            foreground=COLOR_SUAVE,
        ).pack(anchor="w", padx=14, pady=(12, 6))

        marco = ttk.Frame(ventana, padding=(14, 0))
        marco.pack(fill="both", expand=True)
        arbol = ttk.Treeview(marco, columns=("Tipo", "Tamaño"), style="Tabla.Treeview")
        arbol.heading("#0", text="Archivo / carpeta")
        arbol.heading("Tipo", text="Tipo")
        arbol.heading("Tamaño", text="Tamaño")
        arbol.column("#0", width=430, anchor="w")
        arbol.column("Tipo", width=100, anchor="center")
        arbol.column("Tamaño", width=100, anchor="e")
        scroll = ttk.Scrollbar(marco, orient="vertical", command=arbol.yview)
        arbol.configure(yscrollcommand=scroll.set)
        arbol.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        omitir = {".git", ".venv", "__pycache__", ".idea", ".vscode"}
        for directorio, subdirectorios, archivos in os.walk(RAIZ_PROYECTO):
            subdirectorios[:] = sorted(d for d in subdirectorios if d not in omitir)
            relativo = os.path.relpath(directorio, RAIZ_PROYECTO)
            nodo = "" if relativo == "." else arbol.insert(
                "", "end", text=relativo, values=("carpeta", ""), tags=("carpeta",)
            )
            for nombre in sorted(subdirectorios):
                arbol.insert(nodo, "end", text=nombre, values=("carpeta", ""),
                             tags=("carpeta",))
            for nombre in sorted(archivos):
                ruta = os.path.join(directorio, nombre)
                arbol.insert(
                    nodo, "end", text=nombre,
                    values=("archivo", f"{os.path.getsize(ruta) / 1024:.1f} KB"),
                    tags=("archivo",),
                )
        arbol.tag_configure("carpeta", foreground=COLOR_PRIMARIO)

        def abrir_seleccion(_evento=None) -> None:
            seleccion = arbol.selection()
            if seleccion:
                self.abrir_ruta(
                    os.path.join(RAIZ_PROYECTO, arbol.item(seleccion[0], "text"))
                )

        arbol.bind("<Double-1>", abrir_seleccion)
        ttk.Button(ventana, text="Abrir seleccionado / carpeta informes/",
                   command=lambda: abrir_seleccion() if arbol.selection()
                   else self.abrir_ruta(CARPETA_INFORMES)).pack(pady=12)

    @staticmethod
    def abrir_ruta(ruta: str) -> None:
        if not os.path.exists(ruta):
            messagebox.showwarning("No encontrado", f"No se encontró: {ruta}")
            return
        try:
            if sys.platform.startswith("win"):
                os.startfile(ruta)
            elif sys.platform == "darwin":
                subprocess.run(["open", ruta], check=False)
            else:
                subprocess.run(["xdg-open", ruta], check=False)
        except OSError as error:
            messagebox.showerror("No se pudo abrir", str(error))


def main() -> None:
    AppMapa().mainloop()


if __name__ == "__main__":
    main()
