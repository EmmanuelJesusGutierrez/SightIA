import tkinter as tk
from tkinter import filedialog, messagebox
from typing import Optional
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import warnings

warnings.filterwarnings('ignore')

df: Optional[pd.DataFrame] = None

# ==== COLORES Y ESTILO ====
COLOR_BG = "#F5E9D8"       # Fondo general beige
COLOR_FRAME = "#FFF9F0"    # Fondo de secciones
COLOR_PRIMARY = "#E76F51"  # Naranja principal
COLOR_SECONDARY = "#2A9D8F" # Verde suave
COLOR_TEXT = "#3B2F2F"
COLOR_BORDER = "#E0CDB9"
FONT_MAIN = ("Segoe UI", 10)
FONT_TITLE = ("Segoe UI", 14, "bold")

# ==== VENTANA PRINCIPAL ====
ventana = tk.Tk()
ventana.title("SightIA - Analizador Inteligente")
ventana.geometry("850x850")
ventana.configure(bg=COLOR_BG)

# ==== FUNCIÓN DE CIERRE SEGURO ====
def cerrar_aplicacion():
    """Función segura para cerrar la aplicación"""
    try:
        # Cerrar todas las figuras de matplotlib
        plt.close('all')
        # Terminar la aplicación
        ventana.quit()
        ventana.destroy()
    except Exception as e:
        # Si hay error, forzar cierre
        print(f"Cerrando aplicación: {e}")
        import sys
        sys.exit()

# Configurar el cierre seguro
ventana.protocol("WM_DELETE_WINDOW", cerrar_aplicacion)

# ==== FUNCIONES PRINCIPALES ====
def cargar_csv():
    global df
    archivo = filedialog.askopenfilename(
        title="Seleccionar archivo CSV",
        filetypes=[("CSV files", "*.csv")]
    )

    if archivo:
        try:
            df = pd.read_csv(archivo)
            nombre_archivo = archivo.split("/")[-1]
            label_archivo.config(text=nombre_archivo)
            info_datos.config(
                text=f"✓ {len(df)} registros | {len(df.columns)} columnas")

            textos_resultados.config(state="normal")
            textos_resultados.delete("1.0", "end")
            textos_resultados.insert(
                "1.0", f"📁 Archivo cargado: {nombre_archivo}\n")
            textos_resultados.insert(
                "end", f"📊 Columnas: {', '.join(df.columns)}\n")
            textos_resultados.insert(
                "end", "✅ Listo para ejecutar análisis...\n")
            textos_resultados.config(state="disabled")
        except Exception as e:
            messagebox.showerror(
                "Error", f"No se pudo cargar el archivo:\n{str(e)}")


def mostrar_graficos():
    if df is None or len(df) == 0:
        messagebox.showwarning(
            "Advertencia", "No hay datos para generar gráficos")
        return

    try:
        ventana_graficos = tk.Toplevel(ventana)
        ventana_graficos.title("Gráficos - SightIA")
        ventana_graficos.geometry("900x700")
        ventana_graficos.configure(bg=COLOR_BG)

        frame_graficos = tk.Frame(ventana_graficos, bg=COLOR_FRAME, bd=0)
        frame_graficos.pack(fill="both", expand=True, padx=20, pady=20)

        fig, axes = plt.subplots(2, 2, figsize=(12, 10))
        fig.suptitle('Análisis Visual de Datos de Clientes',
                     fontsize=16, fontweight='bold')

        graficos_creados = 0

        if 'edad' in df.columns and df['edad'].notna().any():
            df['edad'].plot(kind='hist', ax=axes[0, 0], bins=10,
                            color='#90CAF9', edgecolor='black')
            axes[0, 0].set_title('Distribución de Edades')
            graficos_creados += 1

        if all(col in df.columns for col in ['monto', 'satisfaccion']):
            df.plot(kind='scatter', x='satisfaccion', y='monto',
                    ax=axes[0, 1], color='#FF8A65', alpha=0.6)
            axes[0, 1].set_title('Satisfacción vs Monto Gastado')
            graficos_creados += 1

        if 'compras' in df.columns and df['compras'].notna().any():
            df['compras'].value_counts().sort_index().plot(
                kind='bar', ax=axes[1, 0], color='#81C784')
            axes[1, 0].set_title('Frecuencia de Compras')
            graficos_creados += 1

        if all(col in df.columns for col in ['edad', 'monto']):
            scatter = axes[1, 1].scatter(
                df['edad'], df['monto'], c=df['monto'], cmap='viridis', alpha=0.7)
            axes[1, 1].set_title('Edad vs Monto Gastado')
            plt.colorbar(scatter, ax=axes[1, 1])
            graficos_creados += 1

        for i in range(2):
            for j in range(2):
                if graficos_creados <= (i * 2 + j):
                    axes[i, j].set_visible(False)

        plt.tight_layout()

        canvas = FigureCanvasTkAgg(fig, frame_graficos)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

        tk.Button(ventana_graficos, text="Cerrar Gráficos", bg=COLOR_PRIMARY, fg="white",
                  font=FONT_MAIN, relief="flat", command=ventana_graficos.destroy).pack(pady=10)
    except Exception as e:
        messagebox.showerror("Error", f"No se pudieron generar los gráficos:\n{str(e)}")


def segmentar_clientes_real():
    if df is None or len(df) < 3:
        return "❌ Se necesitan al menos 3 clientes para segmentación"
    try:
        columnas_necesarias = ['edad', 'monto', 'compras']
        columnas_disponibles = [col for col in columnas_necesarias if col in df.columns]
        if len(columnas_disponibles) < 2:
            return f"❌ Se necesitan al menos 2 columnas válidas: {', '.join(columnas_necesarias)}"

        x = df[columnas_disponibles].copy().dropna()
        if len(x) < 3:
            return "❌ No hay suficientes datos válidos para segmentación"

        scaler = StandardScaler()
        x_scaled = scaler.fit_transform(x)
        n_clusters = min(3, len(x))
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        clusters = kmeans.fit_predict(x_scaled)

        resultado = " SEGMENTACIÓN CON MACHINE LEARNING (K-MEANS):\n"
        for i in range(n_clusters):
            segmento = x[clusters == i]
            resultado += f"\n• Segmento {chr(65 + i)}: {len(segmento)} clientes\n"
            if 'edad' in columnas_disponibles:
                resultado += f"  - Edad promedio: {segmento['edad'].mean():.1f}\n"
            if 'monto' in columnas_disponibles:
                resultado += f"  - Monto promedio: ${segmento['monto'].mean():.2f}\n"
            if 'compras' in columnas_disponibles:
                resultado += f"  - Compras promedio: {segmento['compras'].mean():.1f}\n"
        return resultado + "\n✅ Segmentación completada."
    except Exception as e:
        return f"❌ Error en segmentación: {str(e)}"


def ejecutar_analisis():
    global df
    if df is None:
        textos_resultados.config(state="normal")
        textos_resultados.delete("1.0", "end")
        textos_resultados.insert("1.0", "❌ Error: Primero carga un archivo CSV\n")
        textos_resultados.config(state="disabled")
        return

    if not (estadisticas_var.get() or graficos_var.get() or segmentos_var.get() or reporte_var.get()):
        textos_resultados.config(state="normal")
        textos_resultados.delete("1.0", "end")
        textos_resultados.insert("1.0", "⚠️ Selecciona al menos una opción de análisis\n")
        textos_resultados.config(state="disabled")
        return

    textos_resultados.config(state="normal")
    textos_resultados.delete("1.0", "end")
    textos_resultados.insert("1.0", "📊 RESULTADOS DEL ANÁLISIS\n" + "=" * 50 + "\n\n")

    if estadisticas_var.get():
        textos_resultados.insert("end", "📈 ESTADÍSTICAS BÁSICAS:\n")
        textos_resultados.insert("end", f"• Total de clientes: {len(df)}\n")
        if 'edad' in df.columns: textos_resultados.insert("end", f"• Edad promedio: {df['edad'].mean():.1f}\n")
        if 'compras' in df.columns: textos_resultados.insert("end", f"• Compras promedio: {df['compras'].mean():.1f}\n")
        if 'monto' in df.columns: textos_resultados.insert("end", f"• Valor promedio: ${df['monto'].mean():,.2f}\n")
        if 'satisfaccion' in df.columns: textos_resultados.insert("end", f"• Satisfacción promedio: {df['satisfaccion'].mean():.1f}/5.0\n")
        textos_resultados.insert("end", "\n")

    if graficos_var.get():
        textos_resultados.insert("end", "📊 GENERANDO GRÁFICOS...\n")
        textos_resultados.update()
        mostrar_graficos()
        textos_resultados.insert("end", "✅ Gráficos generados.\n\n")

    if segmentos_var.get():
        textos_resultados.insert("end", segmentar_clientes_real() + "\n\n")

    if reporte_var.get():
        textos_resultados.insert("end", "📄 REPORTE COMPLETO:\n- Datos analizados correctamente.\n")

    textos_resultados.insert("end", "=" * 50 + "\n✅ Análisis completado exitosamente!\n")
    textos_resultados.config(state="disabled")


def exportar_reporte():
    if df is None:
        messagebox.showwarning("Advertencia", "Primero carga y ejecuta un análisis")
        return
    archivo_guardar = filedialog.asksaveasfilename(
        title="Guardar reporte como", defaultextension=".txt",
        filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")]
    )
    if archivo_guardar:
        try:
            contenido = textos_resultados.get("1.0", "end")
            with open(archivo_guardar, 'w', encoding='utf-8') as f:
                f.write("REPORTE SIGHTIA - ANÁLISIS DE CLIENTES\n" + "=" * 50 + "\n\n")
                f.write(contenido)
            messagebox.showinfo("Éxito", f"Reporte guardado en:\n{archivo_guardar}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el reporte:\n{str(e)}")

# ==== INTERFAZ GRÁFICA ====
# Título principal
titulo_frame = tk.Frame(ventana, bg=COLOR_PRIMARY, height=80)
titulo_frame.pack(fill="x", padx=10, pady=10)
titulo_frame.pack_propagate(False)

titulo = tk.Label(titulo_frame, text="SightIA - Analizador Inteligente",
                  font=("Segoe UI", 18, "bold"), bg=COLOR_PRIMARY, fg="white")
titulo.pack(expand=True)

# Sección 1: Carga de datos
seccion1 = tk.Frame(ventana, bg=COLOR_FRAME, relief="flat", bd=1, highlightbackground=COLOR_BORDER, highlightthickness=1)
seccion1.pack(fill="x", padx=20, pady=15)

tk.Label(seccion1, text="CARGA DE DATOS", font=FONT_TITLE, bg=COLOR_FRAME, fg=COLOR_TEXT).grid(row=0, column=0, columnspan=3, pady=10)

boton_cargar = tk.Button(seccion1, text='📁 Seleccionar Archivo CSV', bg=COLOR_SECONDARY, fg='white',
                        font=FONT_MAIN, relief="flat", command=cargar_csv, height=1)
boton_cargar.grid(row=1, column=0, padx=10, pady=5)

label_archivo = tk.Label(seccion1, text="Ningún archivo seleccionado", bg=COLOR_FRAME,
                        fg=COLOR_TEXT, font=("Segoe UI", 9))
label_archivo.grid(row=1, column=1, padx=10, pady=5, sticky="w")

info_datos = tk.Label(seccion1, text="", bg=COLOR_FRAME, fg=COLOR_SECONDARY,
                     font=("Segoe UI", 9, "bold"))
info_datos.grid(row=2, column=0, columnspan=3, pady=5)

# Sección 2: Opciones de análisis
seccion2 = tk.Frame(ventana, bg=COLOR_FRAME, relief="flat", bd=1, highlightbackground=COLOR_BORDER, highlightthickness=1)
seccion2.pack(fill="x", padx=20, pady=15)

tk.Label(seccion2, text="OPCIONES DE ANÁLISIS", font=FONT_TITLE, bg=COLOR_FRAME, fg=COLOR_TEXT).pack(pady=10)

# Variables para checkboxes
estadisticas_var = tk.BooleanVar()
graficos_var = tk.BooleanVar()
segmentos_var = tk.BooleanVar()
reporte_var = tk.BooleanVar()

frame_checkbox = tk.Frame(seccion2, bg=COLOR_FRAME)
frame_checkbox.pack(pady=10)

checkbox1 = tk.Checkbutton(frame_checkbox, text='📊 Estadísticas Básicas', variable=estadisticas_var,
                          bg=COLOR_FRAME, fg=COLOR_TEXT, font=FONT_MAIN, selectcolor=COLOR_FRAME)
checkbox1.grid(row=0, column=0, sticky="w", padx=20, pady=5)

checkbox2 = tk.Checkbutton(frame_checkbox, text='📈 Gráficos Avanzados', variable=graficos_var,
                          bg=COLOR_FRAME, fg=COLOR_TEXT, font=FONT_MAIN, selectcolor=COLOR_FRAME)
checkbox2.grid(row=1, column=0, sticky="w", padx=20, pady=5)

checkbox3 = tk.Checkbutton(frame_checkbox, text=' Segmentación ML', variable=segmentos_var,
                          bg=COLOR_FRAME, fg=COLOR_TEXT, font=FONT_MAIN, selectcolor=COLOR_FRAME)
checkbox3.grid(row=0, column=1, sticky="w", padx=20, pady=5)

#checkbox4 = tk.Checkbutton(frame_checkbox, text='📄 Reporte Completo', variable=reporte_var,
 #                         bg=COLOR_FRAME, fg=COLOR_TEXT, font=FONT_MAIN, selectcolor=COLOR_FRAME)
 #checkbox4.grid(row=1, column=1, sticky="w", padx=20, pady=5) ###Opcion eliminada por conclusion de poco aporte.

# Botones de acción
frame_botones = tk.Frame(seccion2, bg=COLOR_FRAME)
frame_botones.pack(pady=15)

boton_ejecutar = tk.Button(frame_botones, text='Ejecutar Análisis', bg=COLOR_PRIMARY, fg='white',
                          font=FONT_MAIN, relief="flat", width=15, command=ejecutar_analisis)
boton_ejecutar.grid(row=0, column=0, padx=10)

boton_exportar = tk.Button(frame_botones, text='Exportar Reporte', bg=COLOR_SECONDARY, fg='white',
                          font=FONT_MAIN, relief="flat", width=15, command=exportar_reporte)
boton_exportar.grid(row=0, column=1, padx=10)

# Sección 3: Resultados
seccion3 = tk.Frame(ventana, bg=COLOR_FRAME, relief="flat", bd=1, highlightbackground=COLOR_BORDER, highlightthickness=1)
seccion3.pack(fill="both", padx=20, pady=15, expand=True)

tk.Label(seccion3, text='RESULTADOS DEL ANÁLISIS', font=FONT_TITLE, bg=COLOR_FRAME, fg=COLOR_TEXT).pack(pady=10)

# Área de resultados
textos_resultados = tk.Text(seccion3, height=20, width=80, font=('Consolas', 9),
                           bg='#F8F8F8', relief="flat", wrap="word")
textos_resultados.pack(padx=10, pady=10, fill='both', expand=True)

# Scrollbar para el área de texto
scrollbar = tk.Scrollbar(textos_resultados)
scrollbar.pack(side="right", fill="y")
textos_resultados.config(yscrollcommand=scrollbar.set)
scrollbar.config(command=textos_resultados.yview)

# Texto inicial
textos_resultados.insert("1.0", "SightIA - Sistema Inteligente de Análisis de Clientes\n\n")
textos_resultados.insert("end", "Instrucciones:\n")
textos_resultados.insert("end", "1.  Carga un archivo CSV con datos de clientes\n")
textos_resultados.insert("end", "2.  Selecciona las opciones de análisis\n")
textos_resultados.insert("end", "3.  Ejecuta el análisis\n")
textos_resultados.insert("end", "4.  Exporta el reporte si lo deseas\n\n")
textos_resultados.insert("end", "Columnas recomendadas: nombre, edad, compras, monto, satisfaccion")

textos_resultados.config(state="disabled")

# ==== INICIAR APLICACIÓN ====
ventana.mainloop()