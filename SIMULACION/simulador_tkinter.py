import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import warnings
warnings.filterwarnings('ignore')

class SimuladorED:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulador de Ecuaciones Diferenciales")
        self.root.geometry("1300x900")
        self.root.configure(bg='#f0f0f0')
        
        self.entries_primer = {}
        self.entries_segundo = {}
        self.ultima_simulacion = {"tipo": None, "datos": {}, "resultados": {}}
        
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.crear_pestana_primer_orden()
        self.crear_pestana_segundo_orden()
        self.crear_pestana_aplicaciones()
        self.crear_pestana_analisis()
        
    def crear_pestana_primer_orden(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="1er Orden")
        
        left_frame = ttk.LabelFrame(frame, text="Datos del Modelo", padding=10)
        left_frame.pack(side='left', fill='both', expand=False, padx=5, pady=5)
        
        canvas = tk.Canvas(left_frame)
        scrollbar = ttk.Scrollbar(left_frame, orient='vertical', command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        ttk.Label(scrollable_frame, text="Tipo:", font=('Arial', 10, 'bold')).pack(anchor='w')
        self.tipo_primer = ttk.Combobox(scrollable_frame, width=30, 
            values=["Ley de Enfriamiento de Newton",
                   "Crecimiento/Decrecimiento Poblacional",
                   "Mezclas (Tanques)"],
            state='readonly')
        self.tipo_primer.current(0)
        self.tipo_primer.pack(fill='x', pady=3)
        self.tipo_primer.bind('<<ComboboxSelected>>', self.actualizar_campos_primer)
        
        self.frame_campos_primer = ttk.LabelFrame(scrollable_frame, text="Parametros", padding=5)
        self.frame_campos_primer.pack(fill='x', pady=3)
        
        btn_frame = ttk.Frame(scrollable_frame)
        btn_frame.pack(fill='x', pady=3)
        
        ttk.Button(btn_frame, text="Simular", command=self.simular_primer_orden).pack(side='left', padx=2, fill='x', expand=True)
        ttk.Button(btn_frame, text="Limpiar", command=self.actualizar_campos_primer).pack(side='left', padx=2, fill='x', expand=True)
        
        self.actualizar_campos_primer()
        
        self.right_frame = ttk.LabelFrame(frame, text="Grafico", padding=10)
        self.right_frame.pack(side='right', fill='both', expand=True, padx=5, pady=5)
        
    def actualizar_campos_primer(self, event=None):
        for widget in self.frame_campos_primer.winfo_children():
            widget.destroy()
        self.entries_primer = {}
        
        tipo = self.tipo_primer.get()
        
        if tipo == "Ley de Enfriamiento de Newton":
            self.crear_campo_primer("T(0) [C]:", "T0", "100", "Temp. inicial")
            self.crear_campo_primer("Tm [C]:", "Tm", "25", "Temp. ambiente")
            self.crear_campo_primer("T(t1) [C]:", "Tt1", "80", "Temp. medida")
            self.crear_campo_primer("t1 [min]:", "t1", "10", "Tiempo med.")
            self.crear_campo_primer("tmax [min]:", "tmax", "100", "Rango final")
            
            help = ttk.Label(self.frame_campos_primer, 
                text="k se calcula auto con T(t1)\nT(t) = Tm + (T0-Tm)e^(kt)",
                foreground='blue', font=('Arial', 8), wraplength=200)
            help.pack(pady=3)
            
        elif tipo == "Crecimiento/Decrecimiento Poblacional":
            self.crear_campo_primer("P(0):", "P0", "100", "Poblacion inicial")
            self.crear_campo_primer("P(t1):", "Pt1", "200", "Poblacion medida")
            self.crear_campo_primer("t1:", "t1", "10", "Tiempo medicion")
            self.crear_campo_primer("tmax:", "tmax", "50", "Rango grafica")
            
            help = ttk.Label(self.frame_campos_primer, 
                text="k se calcula auto\nP(t) = P0*e^(kt)",
                foreground='blue', font=('Arial', 8), wraplength=200)
            help.pack(pady=3)
            
        elif tipo == "Mezclas (Tanques)":
            self.crear_campo_primer("V0 [L]:", "V0", "100", "Volumen inicial")
            self.crear_campo_primer("Q [L/min]:", "Q", "10", "Flujo entrada/salida")
            self.crear_campo_primer("c [g/L]:", "c", "2", "Concentracion entrada")
            self.crear_campo_primer("tmax [min]:", "tmax", "50", "Tiempo maximo")
            
            help = ttk.Label(self.frame_campos_primer, 
                text="dm/dt = Q*c - (Q/V)*m",
                foreground='blue', font=('Arial', 8), wraplength=200)
            help.pack(pady=3)
            
    def crear_campo_primer(self, label, key, default="", descripcion=""):
        container = ttk.Frame(self.frame_campos_primer)
        container.pack(fill='x', pady=2)
        
        ttk.Label(container, text=label, font=('Arial', 9, 'bold')).pack(anchor='w')
        
        entry = ttk.Entry(container, width=25)
        entry.insert(0, default)
        entry.pack(fill='x', pady=2)
        self.entries_primer[key] = entry
        
        if descripcion:
            ayuda = ttk.Label(container, text=descripcion, font=('Arial', 7), 
                            foreground='#666666', wraplength=280, justify='left')
            ayuda.pack(anchor='w', pady=(0, 5))
        
    def simular_primer_orden(self):
        tipo = self.tipo_primer.get()
        
        try:
            if tipo == "Ley de Enfriamiento de Newton":
                T0 = float(self.entries_primer["T0"].get())
                Tm = float(self.entries_primer["Tm"].get())
                T_t1 = float(self.entries_primer["Tt1"].get())
                t1 = float(self.entries_primer["t1"].get())
                tmax = float(self.entries_primer["tmax"].get())
                
                if T_t1 == Tm:
                    messagebox.showerror("Error", "T(t1) no puede ser igual a Tm")
                    return
                k = np.log((T_t1 - Tm) / (T0 - Tm)) / t1
                
                t = np.linspace(0, tmax, 500)
                T = Tm + (T0 - Tm) * np.exp(k * t)
                
                self.mostrar_grafico_primer(t, T, f"Enfriamiento: T(t) = {Tm} + ({T0}-{Tm})e^({k:.5f}t)")
                self.mostrar_resultados_primer_newton(T0, Tm, k, t, T, t1, T_t1)
                self.actualizar_analisis_dinamico("Newton", {"T0": T0, "Tm": Tm, "k": k, "t1": t1, "Tt1": T_t1, "tmax": tmax, "tipo": "Enfriamiento"})
                
            elif tipo == "Crecimiento/Decrecimiento Poblacional":
                P0 = float(self.entries_primer["P0"].get())
                P_t1 = float(self.entries_primer["Pt1"].get())
                t1 = float(self.entries_primer["t1"].get())
                tmax = float(self.entries_primer["tmax"].get())
                
                if P_t1 <= 0 or P0 <= 0:
                    messagebox.showerror("Error", "La poblacion debe ser mayor a 0")
                    return
                k = np.log(P_t1 / P0) / t1
                
                t = np.linspace(0, tmax, 500)
                P = P0 * np.exp(k * t)
                
                tipo_crec = "CRECIMIENTO" if k > 0 else "DECRECIMIENTO"
                self.mostrar_grafico_primer(t, P, f"{tipo_crec}: P(t) = {P0}e^({k:.5f}t)")
                self.mostrar_resultados_primer_crecimiento(P0, k, t, P, t1, P_t1, tipo_crec)
                self.actualizar_analisis_dinamico("Poblacional", {"P0": P0, "k": k, "t1": t1, "Pt1": P_t1, "tmax": tmax, "tipo": tipo_crec})
                
            elif tipo == "Mezclas (Tanques)":
                V0 = float(self.entries_primer["V0"].get())
                Q = float(self.entries_primer["Q"].get())
                c = float(self.entries_primer["c"].get())
                tmax = float(self.entries_primer["tmax"].get())
                
                t = np.linspace(0, tmax, 500)
                m = Q * c * (1 - np.exp(-Q * t / V0))
                
                self.mostrar_grafico_primer(t, m, f"Mezcla: m(t) = {Q*c}(1 - e^(-{Q/V0:.4f}t))")
                self.mostrar_resultados_primer_mezclas(V0, Q, c, t, m)
                self.actualizar_analisis_dinamico("Mezclas", {"V0": V0, "Q": Q, "c": c, "tmax": tmax, "tipo": "Mezclas"})
                
        except ValueError as e:
            messagebox.showerror("Error", f"Valor invalido: {e}")
        except Exception as e:
            messagebox.showerror("Error", str(e))
            
    def mostrar_grafico_primer(self, t, y, titulo):
        for widget in self.right_frame.winfo_children():
            widget.destroy()
            
        fig = Figure(figsize=(8, 6), dpi=100)
        ax = fig.add_subplot(111)
        ax.plot(t, y, 'r-', linewidth=2, label='Solucion')
        ax.fill_between(t, 0, y, alpha=0.2, color='red')
        ax.set_xlabel('Tiempo t (minutos)', fontsize=11)
        ax.set_ylabel('Variable', fontsize=11)
        ax.set_title(titulo, fontweight='bold', fontsize=12)
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        canvas = FigureCanvasTkAgg(fig, master=self.right_frame)
        canvas.get_tk_widget().pack(fill='both', expand=True)
        
    def mostrar_resultados_primer_newton(self, T0, Tm, k, t, T, t1, T_t1):
        ventana = tk.Toplevel(self.root)
        ventana.title("Resultados - Ley de Enfriamiento")
        ventana.geometry("600x500")
        
        text = scrolledtext.ScrolledText(ventana, width=70, height=25, font=('Courier', 10))
        text.pack(fill='both', expand=True, padx=10, pady=10)
        
        texto = f"""============================================================
  LEY DE ENFRIAMIENTO DE NEWTON
============================================================

ECUACION DIFERENCIAL:
  dT/dt = k(T - Tm)

SOLUCION ANALITICA:
  T(t) = Tm + (T0 - Tm) * e^(kt)
  T(t) = {Tm} + ({T0} - {Tm}) * e^({k:.5f}t)

DATOS INGRESADOS:
  T(0) = {T0}C
  Tm = {Tm}C
  T({t1}) = {T_t1}C

CONSTANTE CALCULADA:
  k = ln((T(t1) - Tm)/(T0 - Tm)) / t1
  k = {k:.5f} min^-1

ESTABILIDAD:
  {'ESTABLE (k < 0): Enfriamiento hacia Tm' if k < 0 else 'INESTABLE (k > 0): Calentamiento'}

============================================================
  TABLA DE VALORES
============================================================

  {'t (min)':>10} | {'T(t) (C)':>12} | {'Diferencia Tm':>12}
  {'-'*40}
"""
        text.insert('1.0', texto)
        
        for ti in [0, 5, 10, 15, 20, 30, 40, 50, 60, 80, 100]:
            if ti <= t[-1]:
                idx = np.argmin(np.abs(t - ti))
                text.insert('end', f"  {ti:>10.1f} | {T[idx]:>12.2f} | {T[idx]-Tm:>12.2f}\n")
                
    def mostrar_resultados_primer_crecimiento(self, P0, k, t, P, t1, P_t1, tipo_crec):
        ventana = tk.Toplevel(self.root)
        ventana.title("Resultados - Crecimiento Poblacional")
        ventana.geometry("600x450")
        
        text = scrolledtext.ScrolledText(ventana, width=70, height=22, font=('Courier', 10))
        text.pack(fill='both', expand=True, padx=10, pady=10)
        
        texto = f"""============================================================
  CRECIMIENTO/DECRECIMIENTO ({tipo_crec})
============================================================

ECUACION DIFERENCIAL:
  dP/dt = kP

SOLUCION ANALITICA:
  P(t) = P0 * e^(kt)
  P(t) = {P0} * e^({k:.5f}t)

DATOS INGRESADOS:
  P(0) = {P0}
  P({t1}) = {P_t1}

CONSTANTE CALCULADA:
  k = ln(P(t1)/P0) / t1 = {k:.5f}

============================================================
  TABLA DE VALORES
============================================================

  {'t':>10} | {'P(t)':>15}
  {'-'*28}
"""
        text.insert('1.0', texto)
        
        for ti in np.linspace(0, t[-1], 10):
            idx = np.argmin(np.abs(t - ti))
            text.insert('end', f"  {ti:>10.1f} | {P[idx]:>15.2f}\n")
            
    def mostrar_resultados_primer_mezclas(self, V0, Q, c, t, m):
        ventana = tk.Toplevel(self.root)
        ventana.title("Resultados - Mezclas")
        ventana.geometry("600x400")
        
        text = scrolledtext.ScrolledText(ventana, width=70, height=20, font=('Courier', 10))
        text.pack(fill='both', expand=True, padx=10, pady=10)
        
        texto = f"""============================================================
  MEZCLAS (TANQUES)
============================================================

ECUACION DIFERENCIAL:
  dm/dt = Q*c - (Q/V)*m

DATOS:
  V0 = {V0}L, Q = {Q}L/min, c = {c}g/L

============================================================
  TABLA DE VALORES
============================================================

  {'t (min)':>10} | {'V(t) (L)':>10} | {'m(t) (g)':>10}
  {'-'*35}
"""
        text.insert('1.0', texto)
        
        for ti in np.linspace(0, t[-1], 10):
            idx = np.argmin(np.abs(t - ti))
            V = V0 + Q * ti
            text.insert('end', f"  {ti:>10.1f} | {V:>10.2f} | {m[idx]:>10.4f}\n")
            
    def crear_pestana_segundo_orden(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="2do Orden")
        
        left_frame = ttk.LabelFrame(frame, text="Datos del Modelo", padding=10)
        left_frame.pack(side='left', fill='both', expand=False, padx=5, pady=5)
        
        canvas = tk.Canvas(left_frame)
        scrollbar = ttk.Scrollbar(left_frame, orient='vertical', command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        ttk.Label(scrollable_frame, text="ED: ay'' + by' + cy = 0", 
                 font=('Arial', 10, 'bold')).pack(anchor='w', pady=2)
        
        self.frame_campos_segundo = ttk.LabelFrame(scrollable_frame, text="Parametros", padding=5)
        self.frame_campos_segundo.pack(fill='x', pady=2)
        
        self.crear_campo_segundo("a:", "a", "1", "coef. y''")
        self.crear_campo_segundo("b:", "b", "7", "coef. y'")
        self.crear_campo_segundo("c:", "c", "10", "coef. y")
        
        ttk.Separator(self.frame_campos_segundo, orient='horizontal').pack(fill='x', pady=2)
        
        self.crear_campo_segundo("y(0):", "y0", "120", "valor inicial")
        self.crear_campo_segundo("y'(0):", "dy0", "-15", "derivada inicial")
        
        help = ttk.Label(self.frame_campos_segundo, 
            text="Ej: y''+7y'+10y=0 → a=1,b=7,c=10",
            foreground='blue', font=('Arial', 7))
        help.pack(pady=2)
        
        btn_frame = ttk.Frame(scrollable_frame)
        btn_frame.pack(fill='x', pady=5)
        
        ttk.Button(btn_frame, text="Simular", command=self.simular_segundo_orden).pack(side='left', padx=2, fill='x', expand=True)
        ttk.Button(btn_frame, text="Limpiar", command=self.limpiar_segundo).pack(side='left', padx=2, fill='x', expand=True)
        
        self.right_frame2 = ttk.LabelFrame(frame, text="Grafico", padding=10)
        self.right_frame2.pack(side='right', fill='both', expand=True, padx=5, pady=5)
        
    def crear_campo_segundo(self, label, key, default="", descripcion=""):
        container = ttk.Frame(self.frame_campos_segundo)
        container.pack(fill='x', pady=2)
        
        ttk.Label(container, text=label, font=('Arial', 9, 'bold')).pack(anchor='w')
        
        entry = ttk.Entry(container, width=25)
        entry.insert(0, default)
        entry.pack(fill='x', pady=2)
        self.entries_segundo[key] = entry
        
        if descripcion:
            ayuda = ttk.Label(container, text=descripcion, font=('Arial', 7), 
                            foreground='#666666', wraplength=280, justify='left')
            ayuda.pack(anchor='w', pady=(0, 5))
        
    def simular_segundo_orden(self):
        try:
            a = float(self.entries_segundo["a"].get())
            b = float(self.entries_segundo["b"].get())
            c = float(self.entries_segundo["c"].get())
            y0 = float(self.entries_segundo["y0"].get())
            dy0 = float(self.entries_segundo["dy0"].get())
            xmax = 10
            
            if a == 0:
                messagebox.showerror("Error", "El coeficiente 'a' no puede ser cero")
                return
                
            discriminante = b**2 - 4*a*c
            x = np.linspace(0, xmax, 500)
            y = None
            
            if discriminante > 1e-10:
                m1 = (-b + np.sqrt(discriminante)) / (2*a)
                m2 = (-b - np.sqrt(discriminante)) / (2*a)
                
                if abs(m1 - m2) > 1e-10:
                    tipo = "Sobreamortiguado"
                    C2 = (dy0 - m1 * y0) / (m2 - m1)
                    C1 = y0 - C2
                    y = C1 * np.exp(m1 * x) + C2 * np.exp(m2 * x)
                    sol_text = f"y(x) = {C1:.4f}e^({m1:.4f}x) + {C2:.4f}e^({m2:.4f}x)"
                else:
                    tipo = "Criticamente Amortiguado"
                    m = m1
                    C2 = dy0 + m * y0
                    C1 = y0
                    y = (C1 + C2 * x) * np.exp(m * x)
                    sol_text = f"y(x) = ({C1:.4f} + {C2:.4f}x)e^({m:.4f}x)"
                    
            elif abs(discriminante) <= 1e-10:
                tipo = "Criticamente Amortiguado"
                m = -b / (2*a)
                C2 = dy0 + m * y0
                C1 = y0
                y = (C1 + C2 * x) * np.exp(m * x)
                sol_text = f"y(x) = ({C1:.4f} + {C2:.4f}x)e^({m:.4f}x)"
                
            else:
                tipo = "Subamortiguado"
                alpha = -b / (2*a)
                beta = np.sqrt(-discriminante) / (2*a)
                C1 = y0
                C2 = (dy0 - alpha * y0) / beta
                y = np.exp(alpha * x) * (C1 * np.cos(beta * x) + C2 * np.sin(beta * x))
                sol_text = f"y(x) = e^({alpha:.4f}x)[{C1:.4f}cos({beta:.4f}x) + {C2:.4f}sin({beta:.4f}x)]"
            
            self.mostrar_grafico_segundo(x, y, f"{tipo}: {sol_text}")
            self.mostrar_resultados_segundo(a, b, c, y0, dy0, discriminante, x, y)
            
            roots_data = self.obtener_raices(a, b, c, y0, dy0, discriminante)
            self.actualizar_analisis_dinamico("SegundoOrden", {"a": a, "b": b, "c": c, "y0": y0, "dy0": dy0, 
                                                              "disc": discriminante, "tipo": tipo, "raices": roots_data,
                                                              "xmax": xmax})
            
        except ValueError:
            messagebox.showerror("Error", "Ingrese valores numericos validos")
            
    def obtener_raices(self, a, b, c, y0, dy0, disc):
        if disc > 1e-10:
            m1 = (-b + np.sqrt(disc)) / (2*a)
            m2 = (-b - np.sqrt(disc)) / (2*a)
            return {"tipo": "reales_distintas", "m1": m1, "m2": m2}
        elif abs(disc) <= 1e-10:
            m = -b / (2*a)
            return {"tipo": "repetida", "m": m}
        else:
            alpha = -b / (2*a)
            beta = np.sqrt(-disc) / (2*a)
            return {"tipo": "complejas", "alpha": alpha, "beta": beta}
            
    def actualizar_analisis_dinamico(self, tipo_simulacion, datos):
        self.ultima_simulacion = {"tipo": tipo_simulacion, "datos": datos}
        self.generar_analisis_completo()
        
    def mostrar_grafico_segundo(self, x, y, titulo):
        for widget in self.right_frame2.winfo_children():
            widget.destroy()
            
        fig = Figure(figsize=(8, 6), dpi=100)
        ax = fig.add_subplot(111)
        ax.plot(x, y, 'b-', linewidth=2, label='y(x)')
        ax.axhline(0, color='k', linestyle='-', linewidth=0.5, alpha=0.3)
        ax.fill_between(x, 0, y, where=(y > 0), alpha=0.2, color='green')
        ax.fill_between(x, 0, y, where=(y < 0), alpha=0.2, color='red')
        ax.set_xlabel('Variable x', fontsize=11)
        ax.set_ylabel('y(x)', fontsize=11)
        ax.set_title(titulo, fontweight='bold', fontsize=11)
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        canvas = FigureCanvasTkAgg(fig, master=self.right_frame2)
        canvas.get_tk_widget().pack(fill='both', expand=True)
        
    def mostrar_resultados_segundo(self, a, b, c, y0, dy0, disc, x, y):
        ventana = tk.Toplevel(self.root)
        ventana.title("Resultados - Modelo 2do Orden")
        ventana.geometry("650x550")
        
        text = scrolledtext.ScrolledText(ventana, width=75, height=28, font=('Courier', 10))
        text.pack(fill='both', expand=True, padx=10, pady=10)
        
        texto = f"""============================================================
  MODELO DE SEGUNDO ORDEN
============================================================

ECUACION DIFERENCIAL:
  {a}y'' + {b}y' + {c}y = 0

ECUACION CARACTERISTICA:
  {a}m^2 + {b}m + {c} = 0
  Discriminante: D = b^2 - 4ac = {disc:.4f}

"""
        text.insert('1.0', texto)
        
        xmax = 10
        
        if disc > 0:
            m1 = (-b + np.sqrt(disc)) / (2*a)
            m2 = (-b - np.sqrt(disc)) / (2*a)
            C2 = (dy0 - m1 * y0) / (m2 - m1)
            C1 = y0 - C2
            
            text.insert('end', "RAICES REALES DISTINTAS:\n")
            text.insert('end', f"  m1 = {m1:.6f}\n")
            text.insert('end', f"  m2 = {m2:.6f}\n\n")
            
            text.insert('end', "SOLUCION:\n")
            text.insert('end', f"  y(x) = C1*e^(m1*x) + C2*e^(m2*x)\n")
            text.insert('end', f"  y(x) = {C1:.4f}e^({m1:.4f}x) + {C2:.4f}e^({m2:.4f}x)\n\n")
            
            estable = m1 < 0 and m2 < 0
            text.insert('end', f"ESTABILIDAD: {'ESTABLE' if estable else 'INESTABLE'}\n")
            text.insert('end', f"  ({'Ambas raices negativas' if estable else 'Al menos una raiz positiva'})\n\n")
            
        elif abs(disc) <= 1e-10:
            m = -b / (2*a)
            C2 = dy0 + m * y0
            C1 = y0
            
            text.insert('end', "RAIZ REAL REPETIDA:\n")
            text.insert('end', f"  m = {m:.6f} (repetida)\n\n")
            
            text.insert('end', "SOLUCION:\n")
            text.insert('end', f"  y(x) = (C1 + C2*x)*e^(m*x)\n")
            text.insert('end', f"  y(x) = ({C1:.4f} + {C2:.4f}x)e^({m:.4f}x)\n\n")
            
            text.insert('end', f"ESTABILIDAD: {'ESTABLE' if m < 0 else 'INESTABLE'}\n")
            text.insert('end', f"  ({'Retorno rapido sin oscilacion' if m < 0 else 'Divergencia'})\n\n")
            
        else:
            alpha = -b / (2*a)
            beta = np.sqrt(-disc) / (2*a)
            C1 = y0
            C2 = (dy0 - alpha * y0) / beta
            
            text.insert('end', "RAICES COMPLEJAS CONJUGADAS:\n")
            text.insert('end', f"  m = alpha +/- beta*i\n")
            text.insert('end', f"  alpha = {alpha:.6f}\n")
            text.insert('end', f"  beta = {beta:.6f}\n\n")
            
            text.insert('end', "SOLUCION:\n")
            text.insert('end', f"  y(x) = e^(alpha*x)[C1*cos(beta*x) + C2*sin(beta*x)]\n")
            text.insert('end', f"  y(x) = e^({alpha:.4f}x)[{C1:.4f}cos({beta:.4f}x) + {C2:.4f}sin({beta:.4f}x)]\n\n")
            
            text.insert('end', f"PERIODO: T = 2*pi/beta = {2*np.pi/beta:.4f}\n")
            text.insert('end', f"ESTABILIDAD: {'ESTABLE' if alpha < 0 else 'INESTABLE'}\n")
            text.insert('end', f"  ({'Oscila convergiendo' if alpha < 0 else 'Oscila divergiendo'})\n\n")
            
        text.insert('end', "============================================================\n")
        text.insert('end', "  TABLA DE VALORES\n")
        text.insert('end', "============================================================\n\n")
        text.insert('end', f"  {'x':>8} | {'y(x)':>15}\n")
        text.insert('end', f"  {'-'*26}\n")
        
        for xi in np.linspace(0, xmax, 10):
            idx = np.argmin(np.abs(x - xi))
            text.insert('end', f"  {xi:>8.2f} | {y[idx]:>15.4f}\n")
            
    def limpiar_segundo(self):
        defaults = {"a": "1", "b": "7", "c": "10", "y0": "120", "dy0": "-15", "xmax": "10"}
        for key, entry in self.entries_segundo.items():
            entry.delete(0, 'end')
            entry.insert(0, defaults.get(key, ""))
            
    def crear_pestana_aplicaciones(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Escenarios del Proyecto")
        
        left_panel = ttk.Frame(frame)
        left_panel.pack(side='left', fill='both', expand=False, padx=10, pady=10)
        
        app_frame = ttk.LabelFrame(left_panel, text="Seleccionar Escenario", padding=10)
        app_frame.pack(fill='x', pady=5)
        
        ttk.Label(app_frame, text="Escenario:", font=('Arial', 10, 'bold')).pack(anchor='w')
        self.escenario = ttk.Combobox(app_frame, width=45,
            values=["1. Enfriamiento Procesador (1er Orden)",
                   "2. Uso CPU - Inestable (2do Orden)",
                   "3. Solicitudes Plataforma (2do Orden)",
                   "4. Recuperacion Servidor (2do Orden)",
                   "5. Balanceador Carga (2do Orden)",
                   "6. Trafico Red Oscilatorio (2do Orden)",
                   "7. TODOS LOS MODELOS"],
            state='readonly')
        self.escenario.current(0)
        self.escenario.pack(fill='x', pady=5)
        
        info_frame = ttk.LabelFrame(left_panel, text="Descripcion", padding=10)
        info_frame.pack(fill='both', expand=True)
        
        self.info_text = scrolledtext.ScrolledText(info_frame, width=40, height=20, font=('Courier', 9))
        self.info_text.pack(fill='both', expand=True)
        
        ttk.Button(app_frame, text="Simular Escenario", command=self.simular_escenario).pack(pady=5, fill='x')
        
        self.escenario.bind('<<ComboboxSelected>>', lambda e: self.mostrar_info_escenario())
        self.mostrar_info_escenario()
        
        self.app_frame_right = ttk.LabelFrame(frame, text="Visualizacion", padding=10)
        self.app_frame_right.pack(side='right', fill='both', expand=True, padx=10, pady=10)
        
    def mostrar_info_escenario(self, event=None):
        self.info_text.delete('1.0', 'end')
        
        info = {
            0: """ESCENARIO 1: ENFRIAMIENTO CPU

Ecuacion: dT/dt = k(T - Tm)
Solucion: T(t) = 25 + 75e^(-0.03101t)

DATOS:
- T(0) = 100C
- Tm = 25C  
- k = -0.03101 min^-1

ANALISIS:
Sistema ESTABLE.
Tiempo a 40C: ~52 min
""",
            1: """ESCENARIO 2: USO DE CPU

Ecuacion: y'' - 5y' + 6y = 0
Solucion: y(x) = 110e^(2x) - 70e^(3x)

DATOS:
- y(0) = 40
- y'(0) = 10
- m1 = 2, m2 = 3

ANALISIS:
Sistema INESTABLE.
Raices positivas.
""",
            2: """ESCENARIO 3: SOLICITUDES

Ecuacion: y'' + 7y' + 10y = 0
Solucion: y(x) = 195e^(-2x) - 75e^(-5x)

DATOS:
- y(0) = 120
- y'(0) = -15
- m1 = -2, m2 = -5

ANALISIS:
Sistema ESTABLE.
Sobreamortiguado.
""",
            3: """ESCENARIO 4: RECUPERACION

Ecuacion: y'' + 6y' + 9y = 0
Solucion: y(x) = (70+218x)e^(-3x)

DATOS:
- y(0) = 70
- y'(0) = 8
- m = -3 (repetida)

ANALISIS:
Sistema ESTABLE.
Criticamente Amort.
""",
            4: """ESCENARIO 5: BALANCEADOR

Ecuacion: 4y'' + 12y' + 9y = 0
Solucion: y(x) = (50+70x)e^(-1.5x)

DATOS:
- y(0) = 50
- y'(0) = -5
- m = -1.5 (repetida)

ANALISIS:
Sistema ESTABLE.
Criticamente Amort.
""",
            5: """ESCENARIO 6: TRAFICO RED

Ecuacion: y'' - 2y' + 5y = 15e^x
Solucion: y(x) = e^x(10cos2x+5sin2x+3.75)

DATOS:
- Raices: 1 +/- 2i
- alpha = 1 > 0

ANALISIS:
Sistema INESTABLE.
Subamortiguado.
""",
            6: """ESCENARIO 7: TODOS

Muestra los 6 modelos
del proyecto.
"""
        }
        
        idx = self.escenario.current()
        self.info_text.insert('1.0', info.get(idx, ""))
            
    def simular_escenario(self):
        for widget in self.app_frame_right.winfo_children():
            widget.destroy()
            
        idx = self.escenario.current()
        x = np.linspace(0, 10, 500)
        t = np.linspace(0, 100, 500)
        
        if idx == 0:
            T = 25 + 75 * np.exp(-0.03101 * t)
            fig, ax = plt.subplots(figsize=(8, 5))
            ax.plot(t, T, 'r-', linewidth=2, label='Temperatura')
            ax.axhline(25, color='gray', ls='--', label='Tm=25C')
            ax.axhline(40, color='green', ls=':', label='Reinicio=40C')
            ax.set_title('Enfriamiento de Procesador', fontweight='bold')
            ax.set_xlabel('Tiempo (min)')
            ax.set_ylabel('Temperatura (C)')
            ax.legend()
            ax.grid(True, alpha=0.3)
            
        elif idx == 6:
            fig, axes = plt.subplots(3, 2, figsize=(12, 10))
            fig.suptitle('Simulacion: Ecuaciones Diferenciales en Ingenieria de Software', fontsize=14, fontweight='bold')
            
            modelos = [
                (t, 25 + 75*np.exp(-0.03101*t), 'Enfriamiento CPU', 'r-', 'Temperatura (C)'),
                (x, 110*np.exp(2*x) - 70*np.exp(3*x), 'Uso CPU [INESTABLE]', 'b-', 'CPU %'),
                (x, 195*np.exp(-2*x) - 75*np.exp(-5*x), 'Solicitudes [ESTABLE]', 'g-', 'Solicitudes'),
                (x, (70+218*x)*np.exp(-3*x), 'Recuperacion [ESTABLE]', 'm-', 'Recursos %'),
                (x, (50+70*x)*np.exp(-1.5*x), 'Balanceador [ESTABLE]', 'c-', 'Conexiones'),
                (x, np.exp(x)*(10*np.cos(2*x)+5*np.sin(2*x)+3.75), 'Trafico Red [INESTABLE]', 'orange', 'Paquetes/s')
            ]
            
            for i, (xd, yd, titulo, color, ylabel) in enumerate(modelos):
                ax = axes[i//2, i%2]
                ax.plot(xd, yd, color, linewidth=2)
                ax.set_title(titulo, fontweight='bold')
                ax.set_xlabel('Variable')
                ax.set_ylabel(ylabel)
                ax.grid(True, alpha=0.3)
                ax.axhline(0, color='k', linewidth=0.5, alpha=0.3)
                
        else:
            soluciones = [
                (110*np.exp(2*x) - 70*np.exp(3*x), 'Uso CPU', 'b-', 'y(x)'),
                (195*np.exp(-2*x) - 75*np.exp(-5*x), 'Solicitudes', 'g-', 'y(x)'),
                ((70+218*x)*np.exp(-3*x), 'Recuperacion Servidor', 'm-', 'y(x)'),
                ((50+70*x)*np.exp(-1.5*x), 'Balanceador de Carga', 'c-', 'y(x)'),
                (np.exp(x)*(10*np.cos(2*x)+5*np.sin(2*x)+3.75), 'Trafico de Red', 'orange', 'y(x)')
            ]
            
            y_data, titulo, color, ylabel = soluciones[idx - 1]
            fig, ax = plt.subplots(figsize=(8, 5))
            ax.plot(x, y_data, color, linewidth=2)
            ax.set_title(titulo, fontweight='bold')
            ax.set_xlabel('Variable x')
            ax.set_ylabel(ylabel)
            ax.grid(True, alpha=0.3)
            ax.axhline(0, color='k', linewidth=0.5, alpha=0.3)
            
        canvas = FigureCanvasTkAgg(fig, master=self.app_frame_right)
        canvas.get_tk_widget().pack(fill='both', expand=True)
        
    def crear_pestana_analisis(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Analisis Completo")
        
        self.analisis_text = scrolledtext.ScrolledText(frame, width=80, height=35, font=('Courier', 10))
        self.analisis_text.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.generar_analisis_completo()
        
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=5)
        ttk.Button(btn_frame, text="Guardar Analisis", command=self.guardar_analisis).pack(side='left', padx=5)
        
    def generar_analisis_completo(self):
        self.analisis_text.delete('1.0', 'end')
        
        sim_tipo = self.ultima_simulacion.get("tipo")
        sim_datos = self.ultima_simulacion.get("datos", {})
        
        if sim_tipo is None:
            analisis = self.generar_analisis_vacio()
        elif sim_tipo == "Newton":
            analisis = self.generar_analisis_newton(sim_datos)
        elif sim_tipo == "Poblacional":
            analisis = self.generar_analisis_poblacional(sim_datos)
        elif sim_tipo == "Mezclas":
            analisis = self.generar_analisis_mezclas(sim_datos)
        elif sim_tipo == "SegundoOrden":
            analisis = self.generar_analisis_segundo(sim_datos)
        else:
            analisis = self.generar_analisis_vacio()
            
        self.analisis_text.insert('1.0', analisis)
        
    def generar_analisis_vacio(self):
        return """================================================================================
           ANALISIS COMPLETO - SIMULADOR DE ECUACIONES DIFERENCIALES
================================================================================

>>> SIMULA ALGUN MODELO PARA VER EL ANALISIS <<<

===============================================================================
TEORIA RESUMIDA - ECUACIONES DIFERENCIALES
===============================================================================

1. ECUACIONES DE PRIMER ORDEN
-----------------------------
   Forma: dy/dx = ky       (separables)
   Solucion: y = Ce^(kx)
   
   Tipos:
   - Enfriamiento: dy/dt = k(y - Tm) → y = Tm + (y0-Tm)e^(kt)
   - Crecimiento: dy/dt = ky → y = y0e^(kt)
   - Mezclas: dm/dt = Q*c - (Q/V)m

2. ECUACIONES DE SEGUNDO ORDEN
------------------------------
   Forma: ay'' + by' + cy = 0
   Ecuacion caracteristica: am² + bm + c = 0
   
   Segun el discriminante D = b² - 4ac:
   
   D > 0: Raices reales distintas (Sobreamortiguado)
           y = C1e^(m1x) + C2e^(m2x)
   
   D = 0: Raiz real repetida (Criticamente Amortiguado)
           y = (C1 + C2x)e^(mx)
   
   D < 0: Raices complejas (Subamortiguado)
           y = e^(αx)[C1cos(βx) + C2sin(βx)]

3. ESTABILIDAD
--------------
   Primer Orden: k < 0 → estable, k > 0 → inestable
   Segundo Orden: raices con parte real negativa → estable

===============================================================================
COMO USAR EL SIMULADOR
===============================================================================
1. Ve a "1er Orden" o "2do Orden"
2. Ingresa los parametros
3. Haz click en "Simular"
4. Revisa esta pestana para el analisis completo

================================================================================
"""
        
    def generar_analisis_newton(self, d):
        T0 = d.get("T0", 0)
        Tm = d.get("Tm", 0)
        k = d.get("k", 0)
        t1 = d.get("t1", 0)
        Tt1 = d.get("Tt1", 0)
        tmax = d.get("tmax", 100)
        
        estable = k < 0
        tau = abs(1/k) if k != 0 else 0
        Tf = Tm + (T0 - Tm) * np.exp(k * tmax)
        
        linhas = []
        linhas.append("=" * 70)
        linhas.append("      ANALISIS COMPLETO - LEY DE ENFRIAMIENTO DE NEWTON")
        linhas.append("=" * 70)
        linhas.append("")
        linhas.append("DATOS INGRESADOS:")
        linhas.append("-" * 70)
        linhas.append(f"  Temperatura inicial T(0)  = {T0:.2f} °C")
        linhas.append(f"  Temperatura ambiente Tm    = {Tm:.2f} °C")
        linhas.append(f"  Temperatura medida T({t1})    = {Tt1:.2f} °C")
        linhas.append(f"  Tiempo de medicion        = {t1} min")
        linhas.append(f"  Tiempo de simulacion     = {tmax} min")
        linhas.append("")
        linhas.append("CALCULO DE LA CONSTANTE k:")
        linhas.append("-" * 70)
        linhas.append(f"  Formula: k = ln[(T(t1) - Tm)/(T0 - Tm)] / t1")
        linhas.append(f"  Reemplazando: k = ln[({Tt1} - {Tm})/({T0} - {Tm})] / {t1}")
        linhas.append(f"  Resultado: k = {k:.6f} min^-1")
        linhas.append("")
        linhas.append("ECUACION DIFERENCIAL Y SOLUCION:")
        linhas.append("-" * 70)
        linhas.append(f"  dT/dt = k(T - Tm)")
        linhas.append(f"  T(t) = {Tm:.2f} + ({T0:.2f} - {Tm:.2f}) * e^({k:.5f}t)")
        linhas.append(f"  T(t) = {Tm:.2f} + {T0-Tm:.2f} * e^({k:.5f}t)")
        linhas.append("")
        linhas.append("ESTABILIDAD:")
        linhas.append("-" * 70)
        linhas.append(f"  Tipo: {'ESTABLE' if estable else 'INESTABLE'}")
        linhas.append(f"  Constante de tiempo tau = {tau:.2f} min")
        if estable:
            linhas.append(f"  El sistema ENFRIEA hacia Tm = {Tm}°C")
        else:
            linhas.append(f"  El sistema se CALIENTA sin limite")
        linhas.append("")
        linhas.append("TABLA DE VALORES:")
        linhas.append("-" * 70)
        linhas.append(f"  {'t (min)':<10} {'T(t) (°C)':<12} {'Diff Tm':<10}")
        linhas.append("  " + "-" * 35)
        for pct in [0, 0.2, 0.4, 0.6, 0.8, 1.0]:
            t = tmax * pct
            T = Tm + (T0 - Tm) * np.exp(k * t)
            diff = T - Tm
            linhas.append(f"  {t:<10.1f} {T:<12.2f} {diff:<10.2f}")
        linhas.append("")
        linhas.append("TIEMPOS CARACTERISTICOS:")
        linhas.append("-" * 70)
        if k < 0:
            try:
                t40 = np.log((40-Tm)/(T0-Tm))/k
                linhas.append(f"  Tiempo para alcanzar 40°C: {abs(t40):.2f} min")
            except:
                linhas.append(f"  Tiempo para alcanzar 40°C: No alcanzado")
        linhas.append(f"  Tiempo para 63.2% del cambio: {tau:.2f} min")
        linhas.append(f"  Temperatura final en t={tmax}: {Tf:.2f} °C")
        linhas.append("")
        linhas.append("CONCLUSION:")
        linhas.append("-" * 70)
        if estable:
            linhas.append(f"  SISTEMA ESTABLE: Converge hacia Tm = {Tm}°C")
            linhas.append(f"  El enfriamiento es seguro para equipos electronicos")
        else:
            linhas.append(f"  SISTEMA INESTABLE: Diverge - revisar parametros")
        linhas.append("=" * 70)
        
        return "\n".join(linhas)

    def generar_analisis_poblacional(self, d):
        P0 = d.get("P0", 0)
        k = d.get("k", 0)
        t1 = d.get("t1", 0)
        Pt1 = d.get("Pt1", 0)
        tmax = d.get("tmax", 50)
        tipo = d.get("tipo", "")
        
        estable = k < 0
        Pf = P0 * np.exp(k * tmax)
        
        linhas = []
        linhas.append("=" * 70)
        linhas.append("    ANALISIS COMPLETO - CRECIMIENTO/DECRECIMIENTO POBLACIONAL")
        linhas.append("=" * 70)
        linhas.append("")
        linhas.append("DATOS INGRESADOS:")
        linhas.append("-" * 70)
        linhas.append(f"  Poblacion inicial P(0)   = {P0:.2f}")
        linhas.append(f"  Poblacion medida P({t1})    = {Pt1:.2f}")
        linhas.append(f"  Tiempo de medicion       = {t1}")
        linhas.append(f"  Tiempo de simulacion     = {tmax}")
        linhas.append("")
        linhas.append("CALCULO DE LA CONSTANTE k:")
        linhas.append("-" * 70)
        linhas.append(f"  Formula: k = ln[P(t1)/P0] / t1")
        linhas.append(f"  Resultado: k = {k:.6f}")
        linhas.append("")
        linhas.append("ECUACION DIFERENCIAL Y SOLUCION:")
        linhas.append("-" * 70)
        linhas.append(f"  dP/dt = kP")
        linhas.append(f"  P(t) = {P0:.2f} * e^({k:.5f}t)")
        linhas.append("")
        linhas.append("ESTABILIDAD:")
        linhas.append("-" * 70)
        linhas.append(f"  Tipo: {tipo}")
        if k > 0:
            linhas.append(f"  Crecimiento exponencial sin limite")
            try:
                td = np.log(2)/k
                linhas.append(f"  Tiempo para duplicar: {td:.2f}")
            except:
                pass
        else:
            linhas.append(f"  Decrecimiento hacia cero")
            try:
                tm = np.log(0.5)/k
                linhas.append(f"  Tiempo para reducir a la mitad: {abs(tm):.2f}")
            except:
                pass
        linhas.append("")
        linhas.append("TABLA DE VALORES:")
        linhas.append("-" * 70)
        linhas.append(f"  {'t':<10} {'P(t)':<15} {'Cambio %':<10}")
        linhas.append("  " + "-" * 38)
        for pct in [0, 0.2, 0.4, 0.6, 0.8, 1.0]:
            t = tmax * pct
            P = P0 * np.exp(k * t)
            cambio = (P - P0) / P0 * 100
            linhas.append(f"  {t:<10.1f} {P:<15.2f} {cambio:<10.1f}%")
        linhas.append("")
        linhas.append(f"  Poblacion final P({tmax}) = {Pf:.2f}")
        linhas.append("")
        linhas.append("CONCLUSION:")
        linhas.append("-" * 70)
        if k > 0:
            linhas.append(f"  SISTEMA INESTABLE: Crecimiento sin limite")
        else:
            linhas.append(f"  SISTEMA ESTABLE: Decreimiento hacia cero")
        linhas.append("=" * 70)
        
        return "\n".join(linhas)

    def generar_analisis_mezclas(self, d):
        V0 = d.get("V0", 0)
        Q = d.get("Q", 0)
        c = d.get("c", 0)
        tmax = d.get("tmax", 50)
        
        tau = V0 / Q if Q > 0 else 0
        massa_final = Q * c * (1 - np.exp(-Q * tmax / V0))
        V_final = V0 + Q * tmax
        conc_final = massa_final / V_final if V_final > 0 else 0
        
        linhas = []
        linhas.append("=" * 70)
        linhas.append("         ANALISIS COMPLETO - MEZCLAS (TANQUES)")
        linhas.append("=" * 70)
        linhas.append("")
        linhas.append("DATOS INGRESADOS:")
        linhas.append("-" * 70)
        linhas.append(f"  Volumen inicial V0      = {V0:.2f} L")
        linhas.append(f"  Flujo (entrada/salida)  = {Q:.2f} L/min")
        linhas.append(f"  Concentracion entrada   = {c:.2f} g/L")
        linhas.append(f"  Tiempo de simulacion    = {tmax} min")
        linhas.append("")
        linhas.append("PARAMETROS CALCULADOS:")
        linhas.append("-" * 70)
        linhas.append(f"  Constante de tiempo tau = V0/Q = {tau:.2f} min")
        linhas.append(f"  Masa maxima posible    = {Q*c*tau:.2f} g")
        linhas.append("")
        linhas.append("ECUACION DIFERENCIAL Y SOLUCION:")
        linhas.append("-" * 70)
        linhas.append(f"  dm/dt = Q*c - (Q/V)*m")
        linhas.append(f"  m(t) = {Q*c:.2f} * (1 - e^(-t/{tau:.2f}))")
        linhas.append("")
        linhas.append("TABLA DE VALORES:")
        linhas.append("-" * 70)
        linhas.append(f"  {'t (min)':<8} {'V (L)':<10} {'m (g)':<10} {'c (g/L)':<10}")
        linhas.append("  " + "-" * 42)
        for pct in [0, 0.2, 0.4, 0.6, 0.8, 1.0]:
            t = tmax * pct
            V = V0 + Q * t
            m = Q * c * (1 - np.exp(-Q * t / V0))
            conc = m / V if V > 0 else 0
            linhas.append(f"  {t:<8.1f} {V:<10.2f} {m:<10.2f} {conc:<10.4f}")
        linhas.append("")
        linhas.append("ESTADO FINAL (t = {} min):".format(tmax))
        linhas.append("-" * 70)
        linhas.append(f"  Volumen total:     {V_final:.2f} L")
        linhas.append(f"  Masa de soluto:    {massa_final:.2f} g")
        linhas.append(f"  Concentracion:      {conc_final:.4f} g/L")
        linhas.append("")
        linhas.append("CONCLUSION:")
        linhas.append("-" * 70)
        linhas.append(f"  SISTEMA ESTABLE: Converge hacia c = {c} g/L")
        linhas.append(f"  El tanque se llena mientras la concentracion se estabiliza")
        linhas.append("=" * 70)
        
        return "\n".join(linhas)

    def generar_analisis_segundo(self, d):
        a = d.get("a", 1)
        b = d.get("b", 0)
        c = d.get("c", 0)
        y0 = d.get("y0", 0)
        dy0 = d.get("dy0", 0)
        disc = d.get("disc", 0)
        tipo = d.get("tipo", "")
        raices = d.get("raices", {})
        
        if raices.get("tipo") == "reales_distintas":
            m1 = raices.get("m1", 0)
            m2 = raices.get("m2", 0)
            estable = m1 < 0 and m2 < 0
            raices_txt = f"m1 = {m1:.6f}, m2 = {m2:.6f}"
            tipo_raiz = "Reales distintas"
            C2 = (dy0 - m1 * y0) / (m2 - m1) if m2 != m1 else 0
            C1 = y0 - C2
            sol = f"y(x) = {C1:.4f}e^({m1:.4f}x) + {C2:.4f}e^({m2:.4f}x)"
        elif raices.get("tipo") == "repetida":
            m = raices.get("m", 0)
            estable = m < 0
            raices_txt = f"m = {m:.6f} (repetida)"
            tipo_raiz = "Raiz repetida"
            C2 = dy0 + m * y0
            C1 = y0
            sol = f"y(x) = ({C1:.4f} + {C2:.4f}x)e^({m:.4f}x)"
        else:
            alpha = raices.get("alpha", 0)
            beta = raices.get("beta", 0)
            estable = alpha < 0
            raices_txt = f"alpha = {alpha:.4f}, beta = {beta:.4f} (complejas)"
            tipo_raiz = "Complejas conjugadas"
            C1 = y0
            C2 = (dy0 - alpha * y0) / beta if beta != 0 else 0
            sol = f"y(x) = e^({alpha:.4f}x)[{C1:.4f}cos({beta:.4f}x) + {C2:.4f}sin({beta:.4f}x)]"
        
        xmax = 10
        x = np.linspace(0, xmax, 50)
        
        if raices.get("tipo") == "reales_distintas":
            y = C1 * np.exp(m1 * x) + C2 * np.exp(m2 * x)
        elif raices.get("tipo") == "repetida":
            y = (C1 + C2 * x) * np.exp(m * x)
        else:
            y = np.exp(alpha * x) * (C1 * np.cos(beta * x) + C2 * np.sin(beta * x))
        
        linhas = []
        linhas.append("=" * 70)
        linhas.append("      ANALISIS COMPLETO - ECUACION DE SEGUNDO ORDEN")
        linhas.append("=" * 70)
        linhas.append("")
        linhas.append("DATOS INGRESADOS:")
        linhas.append("-" * 70)
        linhas.append(f"  Ecuacion: {a}y'' + {b}y' + {c}y = 0")
        linhas.append(f"  Condicion inicial: y(0) = {y0}")
        linhas.append(f"  Derivada inicial:   y'(0) = {dy0}")
        linhas.append("")
        linhas.append("ECUACION CARACTERISTICA:")
        linhas.append("-" * 70)
        linhas.append(f"  {a}m^2 + {b}m + {c} = 0")
        linhas.append(f"  Discriminante: D = {disc:.6f}")
        linhas.append(f"  Tipo de solucion: {tipo}")
        linhas.append(f"  Tipo de raices: {tipo_raiz}")
        linhas.append("")
        linhas.append("RAICES:")
        linhas.append("-" * 70)
        linhas.append(f"  {raices_txt}")
        linhas.append("")
        linhas.append("CONSTANTES DE INTEGRACION:")
        linhas.append("-" * 70)
        linhas.append(f"  C1 = {C1:.6f}")
        linhas.append(f"  C2 = {C2:.6f}")
        linhas.append("")
        linhas.append("SOLUCION PARTICULAR:")
        linhas.append("-" * 70)
        linhas.append(f"  {sol}")
        linhas.append("")
        linhas.append("TABLA DE VALORES:")
        linhas.append("-" * 70)
        linhas.append(f"  {'x':<10} {'y(x)':<15}")
        linhas.append("  " + "-" * 28)
        for pct in [0, 0.2, 0.4, 0.6, 0.8, 1.0]:
            xi = xmax * pct
            idx = int(pct * 49)
            yi = y[idx]
            linhas.append(f"  {xi:<10.2f} {yi:<15.4f}")
        linhas.append("")
        linhas.append("ANALISIS DE ESTABILIDAD:")
        linhas.append("-" * 70)
        linhas.append(f"  Sistema: {'ESTABLE' if estable else 'INESTABLE'}")
        linhas.append(f"  Tipo: {tipo}")
        
        if raices.get("tipo") == "complejas" and beta != 0:
            periodo = 2 * np.pi / beta
            linhas.append(f"  Periodo de oscilacion: {periodo:.4f}")
        
        linhas.append("")
        linhas.append("COMPORTAMIENTO:")
        linhas.append("-" * 70)
        if estable:
            linhas.append(f"  La solucion CONVERGE hacia y = 0 cuando x -> infinito")
        else:
            linhas.append(f"  La solucion DIVERGE cuando x -> infinito")
        linhas.append("")
        linhas.append("CONCLUSION:")
        linhas.append("-" * 70)
        if estable:
            linhas.append(f"  SISTEMA ESTABLE: Convergencia asintotica hacia cero")
        else:
            linhas.append(f"  SISTEMA INESTABLE: Divergencia - requiere intervencion")
        linhas.append("=" * 70)
        
        return "\n".join(linhas)

    def guardar_analisis(self):
        from tkinter import filedialog
        filename = filedialog.asksaveasfilename(defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if filename:
            with open(filename, 'w') as f:
                f.write(self.analisis_text.get('1.0', 'end'))
            messagebox.showinfo("Guardado", f"Analisis guardado en {filename}")

def main():
    root = tk.Tk()
    app = SimuladorED(root)
    root.mainloop()

if __name__ == "__main__":
    main()

