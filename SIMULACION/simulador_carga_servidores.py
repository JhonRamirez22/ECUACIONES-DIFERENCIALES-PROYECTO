import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ==============================================================================
# RESOLVEDOR DE ECUACIONES DIFERENCIALES (RK4 propio para evitar dependencias)
# ==============================================================================
def resolver_segundo_orden_rk4(a, b, c, y0, dy0, t_max=20, steps=1000):
    """
    Resuelve numéricamente a*y'' + b*y' + c*y = 0 usando Runge-Kutta de 4to Orden.
    Convierte la ED de 2do orden en un sistema de dos EDs de 1er orden:
    dy/dt = u
    du/dt = -(b*u + c*y)/a
    """
    t = np.linspace(0, t_max, steps)
    dt = t[1] - t[0]
    y = np.zeros(steps)
    u = np.zeros(steps) # u representa y' (velocidad de cambio)
    
    y[0] = y0
    u[0] = dy0
    
    def f(y_val, u_val):
        return u_val, -(b * u_val + c * y_val) / a
        
    for i in range(steps - 1):
        k1_y, k1_u = f(y[i], u[i])
        k2_y, k2_u = f(y[i] + 0.5 * dt * k1_y, u[i] + 0.5 * dt * k1_u)
        k3_y, k3_u = f(y[i] + 0.5 * dt * k2_y, u[i] + 0.5 * dt * k2_u)
        k4_y, k4_u = f(y[i] + dt * k3_y, u[i] + dt * k3_u)
        
        y[i+1] = y[i] + (dt / 6.0) * (k1_y + 2*k2_y + 2*k3_y + k4_y)
        u[i+1] = u[i] + (dt / 6.0) * (k1_u + 2*k2_u + 2*k3_u + k4_u)
        
    return t, y, u

# ==============================================================================
# INTERFAZ GRÁFICA CON TKINTER
# ==============================================================================
class SimuladorServidoresApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulador de Carga en Servidores - UCC Pasto")
        self.root.geometry("1150x720")
        self.root.configure(bg="#f4f6f7")
        
        # Estilo de la interfaz
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("TNotebook.Tab", font=("Arial", 11, "bold"), padding=[10, 5])
        
        # Panel superior del título
        header = tk.Frame(self.root, bg="#1f77b4", height=70)
        header.pack(fill=tk.X)
        lbl_titulo = tk.Label(
            header, 
            text="🖥️ SIMULADOR DE DINÁMICA DE CARGA EN SERVIDORES", 
            font=("Arial", 16, "bold"), 
            bg="#1f77b4", 
            fg="white"
        )
        lbl_titulo.pack(pady=10)
        lbl_sub = tk.Label(
            header, 
            text="Modelado con Ecuaciones Diferenciales - Ingeniería de Software", 
            font=("Arial", 10, "italic"), 
            bg="#1f77b4", 
            fg="#e0f0ff"
        )
        lbl_sub.pack()

        # Contenedor principal dividido en dos: Izquierda (Inputs) - Derecha (Gráfico)
        main_container = tk.Frame(self.root, bg="#f4f6f7")
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Panel Izquierdo para las pestañas de configuración
        self.left_panel = tk.Frame(main_container, width=420, bg="#f4f6f7")
        self.left_panel.pack(side=tk.LEFT, fill=tk.BOTH, padx=5, pady=5)
        self.left_panel.pack_propagate(False)
        
        # Panel Derecho para renderizar el gráfico de Matplotlib
        self.right_panel = tk.Frame(main_container, bg="white", bd=1, relief=tk.SOLID)
        self.right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Inicializar el área del gráfico
        self.fig, self.ax = plt.subplots(figsize=(6, 5))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.right_panel)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Crear las pestañas
        self.notebook = ttk.Notebook(self.left_panel)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        self.crear_pestaña_primer_orden()
        self.crear_pestaña_segundo_orden()
        
        # Simulación inicial por defecto al abrir el programa
        self.graficar_primer_orden()

    # --------------------------------------------------------------------------
    # PESTAÑA 1: PRIMER ORDEN (Ley de Enfriamiento de Newton aplicada a CPU)
    # --------------------------------------------------------------------------
    def crear_pestaña_primer_orden(self):
        tab1 = tk.Frame(self.notebook, bg="#ffffff", padx=15, pady=15)
        self.notebook.add(tab1, text="1er Orden: Enfriamiento CPU")
        
        # Explicación simple
        explicacion = (
            "Este módulo simula cómo un servidor disipa una sobrecarga "
            "excesiva (L0) y regresa gradualmente a su carga base de reposo (La) "
            "según la Ley de Enfriamiento de Newton:\n\n"
            "                 dL/dt = k * (L - La)"
        )
        lbl_exp = tk.Label(tab1, text=explicacion, font=("Arial", 10), justify=tk.LEFT, bg="#eef5f9", fg="#2c3e50", wraplength=360, bd=1, relief=tk.SOLID, padx=8, pady=8)
        lbl_exp.pack(fill=tk.X, pady=10)
        
        # Inputs de datos claros
        frame_inputs = tk.LabelFrame(tab1, text=" Datos de Operación del Servidor ", font=("Arial", 10, "bold"), bg="white", padx=10, pady=10)
        frame_inputs.pack(fill=tk.X, pady=5)
        
        # L0 - Carga Inicial
        tk.Label(frame_inputs, text="Pico inicial de sobrecarga (L0 %):", font=("Arial", 10), bg="white").grid(row=0, column=0, sticky=tk.W, pady=6)
        self.ent_l0 = ttk.Spinbox(frame_inputs, from_=0, to=150, width=10)
        self.ent_l0.set(90.0)
        self.ent_l0.grid(row=0, column=1, pady=6, padx=5)
        
        # La - Carga Base / Idle
        tk.Label(frame_inputs, text="Carga de reposo ideal (La %):", font=("Arial", 10), bg="white").grid(row=1, column=0, sticky=tk.W, pady=6)
        self.ent_la = ttk.Spinbox(frame_inputs, from_=0, to=50, width=10)
        self.ent_la.set(15.0)
        self.ent_la.grid(row=1, column=1, pady=6, padx=5)
        
        # k - Constante de disipación
        tk.Label(frame_inputs, text="Eficiencia de disipación (k < 0):", font=("Arial", 10), bg="white").grid(row=2, column=0, sticky=tk.W, pady=6)
        self.ent_k = ttk.Spinbox(frame_inputs, from_=-2.0, to=0.0, increment=0.1, width=10)
        self.ent_k.set(-0.4)
        self.ent_k.grid(row=2, column=1, pady=6, padx=5)
        
        # Tiempo de simulación
        tk.Label(frame_inputs, text="Tiempo de observación (Horas/Min):", font=("Arial", 10), bg="white").grid(row=3, column=0, sticky=tk.W, pady=6)
        self.ent_t1 = ttk.Spinbox(frame_inputs, from_=5, to=100, width=10)
        self.ent_t1.set(15.0)
        self.ent_t1.grid(row=3, column=1, pady=6, padx=5)
        
        # Botón de simulación
        btn_simular = tk.Button(tab1, text="⚡ GENERAR SIMULACIÓN", font=("Arial", 11, "bold"), bg="#27ae60", fg="white", activebackground="#2196f3", command=self.graficar_primer_orden, cursor="hand2")
        btn_simular.pack(fill=tk.X, pady=15)
        
        # Cuadro de resultados
        self.lbl_res_t1 = tk.Label(tab1, text="", font=("Arial", 10, "bold"), bg="#f8f9fa", justify=tk.LEFT, anchor="w", bd=1, relief=tk.SUNKEN, padx=10, pady=10)
        self.lbl_res_t1.pack(fill=tk.X, pady=5)

    # --------------------------------------------------------------------------
    # PESTAÑA 2: SEGUNDO ORDEN (Modelos de Estabilidad del Servidor UCC)
    # --------------------------------------------------------------------------
    def crear_pestaña_segundo_orden(self):
        tab2 = tk.Frame(self.notebook, bg="#ffffff", padx=15, pady=15)
        self.notebook.add(tab2, text="2do Orden: Estabilidad del Sistema")
        
        # Explicación simple
        explicacion = (
            "Modelado de estabilidad física y auto-escalado basado en "
            "ecuaciones diferenciales de segundo orden:\n"
            "                 a*y'' + b*y' + c*y = 0\n"
            "Selecciona un caso real del taller académico:"
        )
        lbl_exp = tk.Label(tab2, text=explicacion, font=("Arial", 10), justify=tk.LEFT, bg="#fcf8e3", fg="#8a6d3b", wraplength=360, bd=1, relief=tk.SOLID, padx=8, pady=8)
        lbl_exp.pack(fill=tk.X, pady=8)
        
        # Selector de Casos del Taller
        tk.Label(tab2, text="Casos preconfigurados del Taller:", font=("Arial", 10, "bold"), bg="white").pack(anchor=tk.W, pady=5)
        
        self.combo_casos = ttk.Combobox(
            tab2, 
            values=[
                "Caso 1: CPU Desbocado (Inestable)",
                "Caso 2: Plataforma de Solicitudes (Sobreamortiguado)",
                "Caso 3: Recuperación del Servidor (Crítico)"
            ], 
            state="readonly", 
            font=("Arial", 10)
        )
        self.combo_casos.pack(fill=tk.X, pady=5)
        self.combo_casos.set("Caso 3: Recuperación del Servidor (Crítico)")
        self.combo_casos.bind("<<ComboboxSelected>>", self.cargar_caso_seleccionado)
        
        # Frame para ver/editar coeficientes si se desea (sin enredarse)
        frame_coefs = tk.LabelFrame(tab2, text=" Parámetros del Modelo de Segundo Orden ", font=("Arial", 10, "bold"), bg="white", padx=10, pady=8)
        frame_coefs.pack(fill=tk.X, pady=5)
        
        # Coeficientes a, b, c
        tk.Label(frame_coefs, text="Coeficiente 'a':", bg="white").grid(row=0, column=0, sticky=tk.W, pady=4)
        self.ent_a = ttk.Entry(frame_coefs, width=8)
        self.ent_a.grid(row=0, column=1, pady=4, padx=5)
        
        tk.Label(frame_coefs, text="Coeficiente 'b':", bg="white").grid(row=1, column=0, sticky=tk.W, pady=4)
        self.ent_b = ttk.Entry(frame_coefs, width=8)
        self.ent_b.grid(row=1, column=1, pady=4, padx=5)
        
        tk.Label(frame_coefs, text="Coeficiente 'c':", bg="white").grid(row=2, column=0, sticky=tk.W, pady=4)
        self.ent_c = ttk.Entry(frame_coefs, width=8)
        self.ent_c.grid(row=2, column=1, pady=4, padx=5)
        
        # Condiciones Iniciales y0, dy0
        tk.Label(frame_coefs, text="Carga Inicial y(0) %:", bg="white").grid(row=3, column=0, sticky=tk.W, pady=4)
        self.ent_y0 = ttk.Entry(frame_coefs, width=8)
        self.ent_y0.grid(row=3, column=1, pady=4, padx=5)
        
        tk.Label(frame_coefs, text="Variación Inicial y'(0) %/u:", bg="white").grid(row=4, column=0, sticky=tk.W, pady=4)
        self.ent_dy0 = ttk.Entry(frame_coefs, width=8)
        self.ent_dy0.grid(row=4, column=1, pady=4, padx=5)
        
        # Tiempo de simulación
        tk.Label(frame_coefs, text="Tiempo de Simulación:", bg="white").grid(row=5, column=0, sticky=tk.W, pady=4)
        self.ent_t2 = ttk.Entry(frame_coefs, width=8)
        self.ent_t2.grid(row=5, column=1, pady=4, padx=5)
        self.ent_t2.insert(0, "15.0")
        
        # Cargar el caso inicial en los campos
        self.cargar_caso_seleccionado()
        
        # Botón de simulación
        btn_simular = tk.Button(tab2, text="⚡ SIMULAR ESTABILIDAD", font=("Arial", 11, "bold"), bg="#3498db", fg="white", activebackground="#2196f3", command=self.graficar_segundo_orden, cursor="hand2")
        btn_simular.pack(fill=tk.X, pady=10)
        
        # Cuadro de resultados
        self.lbl_res_t2 = tk.Label(tab2, text="", font=("Arial", 9, "bold"), bg="#f8f9fa", justify=tk.LEFT, anchor="w", bd=1, relief=tk.SUNKEN, padx=10, pady=8)
        self.lbl_res_t2.pack(fill=tk.X, pady=5)

    # --------------------------------------------------------------------------
    # LÓGICA DE CONTROL Y CARGA DE DATOS
    # --------------------------------------------------------------------------
    def cargar_caso_seleccionado(self, event=None):
        caso = self.combo_casos.get()
        
        # Vaciar cajas de texto
        for entry in [self.ent_a, self.ent_b, self.ent_c, self.ent_y0, self.ent_dy0]:
            entry.delete(0, tk.END)
            
        # Insertar los valores exactos definidos en los puntos del PDF de la UCC
        if "Caso 1" in caso:
            # y'' - 5y' + 6y = 0, y(0)=40, y'(0)=10
            self.ent_a.insert(0, "1.0")
            self.ent_b.insert(0, "-5.0")
            self.ent_c.insert(0, "6.0")
            self.ent_y0.insert(0, "40.0")
            self.ent_dy0.insert(0, "10.0")
        elif "Caso 2" in caso:
            # y'' + 7y' + 10y = 0, y(0)=120, y'(0)=-15
            self.ent_a.insert(0, "1.0")
            self.ent_b.insert(0, "7.0")
            self.ent_c.insert(0, "10.0")
            self.ent_y0.insert(0, "120.0")
            self.ent_dy0.insert(0, "-15.0")
        elif "Caso 3" in caso:
            # y'' + 6y' + 9y = 0, y(0)=70, y'(0)=8
            self.ent_a.insert(0, "1.0")
            self.ent_b.insert(0, "6.0")
            self.ent_c.insert(0, "9.0")
            self.ent_y0.insert(0, "70.0")
            self.ent_dy0.insert(0, "8.0")

    # --------------------------------------------------------------------------
    # ACCIONES DE GRAFICACIÓN (Se conectan con Matplotlib)
    # --------------------------------------------------------------------------
    def graficar_primer_orden(self):
        try:
            L0 = float(self.ent_l0.get())
            La = float(self.ent_la.get())
            k = float(self.ent_k.get())
            t_max = float(self.ent_t1.get())
        except ValueError:
            messagebox.showerror("Error", "Por favor ingresa números válidos en los campos.")
            return
            
        # Solución analítica del modelo de Newton adaptado a servidores
        t = np.linspace(0, t_max, 500)
        L = La + (L0 - La) * np.exp(k * t)
        
        # Calcular el tiempo teórico en que se recupera el servidor (Llegar al 2% de la carga base)
        t_rec = "Inestable"
        if k < 0:
            if L0 > La:
                target = La + 0.02 * La
                t_rec_num = np.log((target - La) / (L0 - La)) / k
                t_rec = f"{max(0, t_rec_num):.2f} unidades de tiempo."
            else:
                t_rec = "Ya está recuperado."
        else:
            t_rec = "Infinito (El servidor colapsará, nunca recupera)"
            
        # Clasificar la estabilidad de forma clara
        estabilidad = "ESTABLE (Decaimiento seguro)" if k < 0 else ("INESTABLE (CPU fuera de control)" if k > 0 else "CRÍTICO (Sin cambios)")
        
        # Mostrar los resultados teóricos
        self.lbl_res_t1.config(
            text=f"Estabilidad: {estabilidad}\n"
                 f"Ecuación del Sistema: dL/dt = {k} * (L - {La})\n"
                 f"Tiempo de Recuperación CPU: {t_rec}"
        )
        
        # Renderizar en Matplotlib
        self.ax.clear()
        self.ax.plot(t, L, color="#1f77b4", linewidth=2.5, label="Carga de CPU L(t)")
        self.ax.axhline(y=La, color="green", linestyle="--", label=f"Carga Base (Idle) = {La}%")
        self.ax.axhspan(La * 0.98, La * 1.02, alpha=0.15, color="green", label="Zona de Tolerancia Estable")
        self.ax.scatter([0], [L0], color="red", s=80, zorder=5, label=f"Pico Inicial = {L0}%")
        
        self.ax.set_title("Dinámica de Desalojo de Carga en CPU (1er Orden)", fontsize=11, fontweight="bold")
        self.ax.set_xlabel("Tiempo (t)", fontsize=10)
        self.ax.set_ylabel("Uso del Servidor (%)", fontsize=10)
        self.ax.set_xlim(0, t_max)
        self.ax.legend(loc="upper right", fontsize=9)
        self.ax.grid(True, linestyle=":", alpha=0.6)
        
        # Cambiar fondo del gráfico según el peligro
        if k > 0:
            self.ax.set_facecolor("#ffebee") # Rojo claro de alerta
        else:
            self.ax.set_facecolor("#f1fcf1") # Verde claro de estabilidad
            
        self.canvas.draw()

    def graficar_segundo_orden(self):
        try:
            a = float(self.ent_a.get())
            b = float(self.ent_b.get())
            c = float(self.ent_c.get())
            y0 = float(self.ent_y0.get())
            dy0 = float(self.ent_dy0.get())
            t_max = float(self.ent_t2.get())
        except ValueError:
            messagebox.showerror("Error", "Por favor ingresa números válidos en los campos.")
            return
            
        if a == 0:
            messagebox.showerror("Error", "El coeficiente 'a' no puede ser cero para segundo orden.")
            return
            
        # Calcular autovalores analíticamente (Ecuación característica)
        disc = b**2 - 4*a*c
        if disc > 0:
            r1 = (-b + np.sqrt(disc)) / (2*a)
            r2 = (-b - np.sqrt(disc)) / (2*a)
            autovalores_str = f"Raíces reales: r1 = {r1:.2f}, r2 = {r2:.2f}"
            tipo_amortiguamiento = "SOBREAMORTIGUADO"
            es_estable = "ESTABLE" if r1 < 0 and r2 < 0 else "INESTABLE"
        elif disc == 0:
            r = -b / (2*a)
            autovalores_str = f"Raíz real doble: r = {r:.2f}"
            tipo_amortiguamiento = "CRÍTICAMENTE AMORTIGUADO"
            es_estable = "ESTABLE" if r < 0 else "INESTABLE"
        else:
            real = -b / (2*a)
            imag = np.sqrt(-disc) / (2*a)
            autovalores_str = f"Complejas: {real:.2f} ± {imag:.2f}i"
            tipo_amortiguamiento = "SUBAMORTIGUADO (Oscilatorio)"
            es_estable = "ESTABLE" if real < 0 else "INESTABLE"
            
        # Resolver numéricamente con RK4
        t, y, u = resolver_segundo_orden_rk4(a, b, c, y0, dy0, t_max)
        
        # Mostrar diagnóstico matemático en el panel
        self.lbl_res_t2.config(
            text=f"Ecuación: {a}y'' + {b}y' + {c}y = 0\n"
                 f"Raíces (Autovalores): {autovalores_str}\n"
                 f"Estabilidad: {es_estable} ({tipo_amortiguamiento})"
        )
        
        # Renderizar en Matplotlib
        self.ax.clear()
        self.ax.plot(t, y, color="#2c3e50" if es_estable=="ESTABLE" else "#e74c3c", linewidth=2.5, label="Carga del Servidor y(t)")
        self.ax.plot(t, u, color="#95a5a6", linestyle=":", label="Velocidad de cambio y'(t)")
        self.ax.axhline(y=0, color="black", linestyle="-", alpha=0.3)
        self.ax.scatter([0], [y0], color="orange", s=70, zorder=5, label=f"Carga Inicial = {y0}%")
        
        self.ax.set_title("Simulación de Estabilidad del Servidor (2do Orden)", fontsize=11, fontweight="bold")
        self.ax.set_xlabel("Tiempo (t)", fontsize=10)
        self.ax.set_ylabel("Estado de Recursos (%)", fontsize=10)
        self.ax.set_xlim(0, t_max)
        self.ax.legend(loc="upper right", fontsize=9)
        self.ax.grid(True, linestyle=":", alpha=0.6)
        
        # Color del fondo del gráfico según el veredicto de estabilidad
        if es_estable == "INESTABLE":
            self.ax.set_facecolor("#ffebee") # Rojo de colapso de recursos
        else:
            self.ax.set_facecolor("#eef9ff") # Azulado de estabilidad controlada
            
        self.canvas.draw()


# ==============================================================================
# EJECUCIÓN DEL PROGRAMA
# ==============================================================================
if __name__ == "__main__":
    root = tk.Tk()
    app = SimuladorServidoresApp(root)
    root.mainloop()