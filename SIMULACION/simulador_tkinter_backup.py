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
        tiempo_50 = round(np.log((50-Tm)/(T0-Tm))/k, 2) if k < 0 and (50-Tm)/(T0-Tm) > 0 else "N/A"
        tiempo_40 = round(np.log((40-Tm)/(T0-Tm))/k, 2) if k < 0 and (40-Tm)/(T0-Tm) > 0 else "N/A"
        
        t_vals = [0, tmax*0.2, tmax*0.4, tmax*0.6, tmax*0.8, tmax]
        temp_vals = [Tm + (T0 - Tm) * np.exp(k * t) for t in t_vals]
        
        return f"""================================================================================
              ANALISIS COMPLETO - LEY DE ENFRIAMIENTO DE NEWTON
================================================================================

DATOS DEL PROBLEMA:
--------------------------------------------------------------------------------
  Temperatura inicial:    T(0) = {T0:.2f} °C
  Temperatura ambiente:   Tm   = {Tm:.2f} °C
  Temperatura medida:     T({t1}) = {Tt1:.2f} °C
  Tiempo de medicion:     t1   = {t1} min
  Rango de simulacion:    tmax = {tmax} min

CALCULO DE LA CONSTANTE k:
--------------------------------------------------------------------------------
  Formula: k = ln[(T(t1) - Tm)/(T0 - Tm)] / t1
  
  Reemplazando: k = ln[({Tt1} - {Tm})/({T0} - {Tm})] / {t1}
  
  Resultado: k = {k:.6f} min⁻¹

ECUACION DIFERENCIAL:
--------------------------------------------------------------------------------
  dT/dt = k(T - Tm)
  
  Solucion general: T(t) = Tm + (T0 - Tm) · e^(kt)
  
  Solucion particular: T(t) = {Tm:.2f} + ({T0:.2f} - {Tm:.2f})e^({k:.5f}t)
                       T(t) = {Tm:.2f} + {T0-Tm:.2f}e^({k:.5f}t)

ANALISIS DE ESTABILIDAD:
--------------------------------------------------------------------------------
  Tipo de sistema: {"ESTABLE" if estable else "INESTABLE"}
  Constante de tiempo τ = 1/|k| = {tau:.2f} min
  
  {"✓ El sistema ENFRIEA hacia Tm (k < 0)" if estable else "✗ El sistema se CALIENTA sin limite (k > 0)"}
  {"  Convergencia exponencial con tasa |k| = " + str(abs(k)) if estable else ""}

TABLA DE TEMPERATURAS:
--------------------------------------------------------------------------------
     t (min)      T(t) (°C)    Diferencia Tm    % de cambio
  -----------------------------------------------------------------
"""
+ "\n".join([f"    {t:>6.1f}       {Tm + (T0-Tm)*np.exp(k*t):>8.2f}      {Tm + (T0-Tm)*np.exp(k*t) - Tm:>8.2f}       {(Tm + (T0-Tm)*np.exp(k*t) - Tm)/(T0-Tm)*100:>6.1f}%" for t in t_vals]) + f"""

TIEMPOS CARACTERISTICOS:
--------------------------------------------------------------------------------
  Tiempo para llegar a 50°C:  {tiempo_50} min
  Tiempo para llegar a 40°C:  {tiempo_40} min  
  Tiempo para 63.2% del cambio: τ = {tau:.2f} min
  Tiempo para 99.3% del cambio: 5τ = {5*tau:.2f} min

INTERPRETACION FISICA:
--------------------------------------------------------------------------------
  {"El cuerpo empieza a " + str(T0) + "°C y se enfria hacia la temperatura ambiente de " + str(Tm) + "°C." if T0 > Tm else "El cuerpo esta mas frio que el ambiente y se calentara."}
  En {tmax} minutos, la temperatura sera {Tm + (T0-Tm)*np.exp(k*tmax):.2f}°C.
  
  {"El sistema es seguros para equipos electronicos ya que converge al equilibrio." if estable else "El sistema diverge - revisar parametros de entrada."}

CONCLUSION:
--------------------------------------------------------------------------------
  {"SISTEMA ESTABLE: Convergencia asegurada hacia Tm = " + str(Tm) + "°C" if estable else "SISTEMA INESTABLE: Divergencia - no alcanza equilibrio"}

================================================================================
        """
    def generar_analisis_poblacional(self, d):
        k = d.get("k", 0)
        t1 = d.get("t1", 0)
        Pt1 = d.get("Pt1", 0)
        tmax = d.get("tmax", 50)
        tipo = d.get("tipo", "")
        
        estable = k < 0
        tiempo_doble = round(np.log(2)/k, 2) if k > 0 else None
        tiempo_mitad = round(np.log(0.5)/k, 2) if k < 0 else None
        
        t_vals = [0, tmax*0.2, tmax*0.4, tmax*0.6, tmax*0.8, tmax]
        pob_vals = [P0 * np.exp(k * t) for t in t_vals]
        
        tabla = "\n".join([f"   {t:>4.0f}    {P0*np.exp(k*t):>10.2f}     {(P0*np.exp(k*t)-P0)/P0*100:>8.1f}%" for t in t_vals])
        
        return f"""================================================================================
         ANALISIS COMPLETO - CRECIMIENTO/DECRECIMIENTO POBLACIONAL
================================================================================

DATOS DEL PROBLEMA:
--------------------------------------------------------------------------------
  Poblacion inicial:    P(0) = {P0:.2f}
  Poblacion medida:     P({t1}) = {Pt1:.2f}
  Tiempo de medicion:   t1 = {t1}
  Rango de simulacion: tmax = {tmax}

CALCULO DE LA CONSTANTE k:
--------------------------------------------------------------------------------
  Formula: k = ln[P(t1)/P0] / t1
  
  Reemplazando: k = ln({Pt1}/{P0}) / {t1}
  
  Resultado: k = {k:.6f}

ECUACION DIFERENCIAL:
--------------------------------------------------------------------------------
  dP/dt = kP
  
  Solucion general: P(t) = P0 · e^(kt)
  
  Solucion particular: P(t) = {P0:.2f} · e^({k:.5f}t)

ANALISIS DE ESTABILIDAD:
--------------------------------------------------------------------------------
  Tipo de sistema: {tipo}
  Constante de tiempo τ = 1/|k| = {abs(1/k):.2f}
  
  {"✓ CRECIMIENTO: Poblacion aumenta exponencialmente" if k > 0 else "✓ DECRECIMIENTO: Poblacion decrece hacia cero"}

TABLA DE POBLACION:
--------------------------------------------------------------------------------
     t        P(t)         Cambio (%)    Doble/Mitad
  --------------------------------------------------
{tabla}

TIEMPOS CARACTERISTICOS:
--------------------------------------------------------------------------------
  {"Tiempo para duplicar (Td): " + str(tiempo_doble) if tiempo_doble else ""}
  {"Tiempo para reducir a la mitad (Tm): " + str(tiempo_mitad) if tiempo_mitad else ""}
  Periodo de duplicacion (si k>0): T = ln(2)/k = {tiempo_doble if tiempo_doble else 'N/A'}

COMPORTAMIENTO A LARGO PLAZO:
--------------------------------------------------------------------------------
  {"La poblacion CRECE sin limite - modelo exponential positivo" if k > 0 else "La poblacion DECRECE hacia cero - extincion segura"}
  
  En t = {tmax}: P({tmax}) = {P0 * np.exp(k*tmax):.2f}
  
  {"Advertencia: Crecimiento ilimitado - considerar recursos finitos" if k > 0 else "Advertencia: extincion segura - necesario intervencion"}

CONCLUSION:
--------------------------------------------------------------------------------
  {"SISTEMA INESTABLE: Crecimiento exponential sin limite" if k > 0 else "SISTEMA ESTABLE: Decreimiento hacia cero"}

================================================================================
"""
        P0 = d.get("P0", 0)
        k = d.get("k", 0)
        t1 = d.get("t1", 0)
        Pt1 = d.get("Pt1", 0)
        tmax = d.get("tmax", 50)
        tipo = d.get("tipo", "")
        
        estable = k < 0
        tiempo_doble = round(np.log(2)/k, 2) if k > 0 else None
        tiempo_mitad = round(np.log(0.5)/k, 2) if k < 0 else None
        
        t_vals = [0, tmax*0.2, tmax*0.4, tmax*0.6, tmax*0.8, tmax]
        pob_vals = [P0 * np.exp(k * t) for t in t_vals]
        
        return f"""================================================================================
         ANALISIS COMPLETO - CRECIMIENTO/DECRECIMIENTO POBLACIONAL
================================================================================

DATOS DEL PROBLEMA:
--------------------------------------------------------------------------------
  Poblacion inicial:    P(0) = {P0:.2f}
  Poblacion medida:     P({t1}) = {Pt1:.2f}
  Tiempo de medicion:   t1 = {t1}
  Rango de simulacion: tmax = {tmax}

CALCULO DE LA CONSTANTE k:
--------------------------------------------------------------------------------
  Formula: k = ln[P(t1)/P0] / t1
  
  Reemplazando: k = ln({Pt1}/{P0}) / {t1}
  
  Resultado: k = {k:.6f}

ECUACION DIFERENCIAL:
--------------------------------------------------------------------------------
  dP/dt = kP
  
  Solucion general: P(t) = P0 · e^(kt)
  
  Solucion particular: P(t) = {P0:.2f} · e^({k:.5f}t)

ANALISIS DE ESTABILIDAD:
--------------------------------------------------------------------------------
  Tipo de sistema: {tipo}
  Constante de tiempo τ = 1/|k| = {abs(1/k):.2f}
  
  {"✓ CRECIMIENTO: Poblacion aumenta exponencialmente" if k > 0 else "✓ DECRECIMIENTO: Poblacion decrece hacia cero"}

TABLA DE POBLACION:
--------------------------------------------------------------------------------
     t        P(t)         Cambio (%)    Doble/Mitad
  --------------------------------------------------"""
+ "\n".join([f"   {t:>4.0f}    {P0*np.exp(k*t):>10.2f}     {(P0*np.exp(k*t)-P0)/P0*100:>8.1f}%    {t if k>0 and abs(P0*np.exp(k*t)-2*P0)<0.1*P0 else (t if k<0 and abs(P0*np.exp(k*t)-0.5*P0)<0.05*P0 else '-'):>6}" for t in t_vals]) + f"""

TIEMPOS CARACTERISTICOS:
--------------------------------------------------------------------------------
  {"Tiempo para duplicar (Td): " + str(tiempo_doble) if tiempo_doble else ""}
  {"Tiempo para reducir a la mitad (Tm): " + str(tiempo_mitad) if tiempo_mitad else ""}
  Periodo de duplicacion (si k>0): T = ln(2)/k = {tiempo_doble if tiempo_doble else 'N/A'}

COMPORTAMIENTO A LARGO PLAZO:
--------------------------------------------------------------------------------
  {"La poblacion CRECE sin limite - modelo exponential positivo" if k > 0 else "La poblacion DECRECE hacia cero - extincion segura"}
  
  En t = {tmax}: P({tmax}) = {P0 * np.exp(k*tmax):.2f}
  
  {"Advertencia: Crecimiento ilimitado - considerar recursos finitos" if k > 0 else "Advertencia: Extincion segura - necesario intervencion"}

CONCLUSION:
--------------------------------------------------------------------------------
  {"SISTEMA INESTABLE: Crecimiento exponential sin limite" if k > 0 else "SISTEMA ESTABLE: Decreimiento hacia cero"}

================================================================================
"""
    
    def generar_analisis_mezclas(self, d):
        V0 = d.get("V0", 0)
        Q = d.get("Q", 0)
        c = d.get("c", 0)
        tmax = d.get("tmax", 50)
        
        tau = V0 / Q if Q > 0 else float('inf')
        masa_max = Q * c * tau
        conc_entrada = c
        
        t_vals = [0, tmax*0.2, tmax*0.4, tmax*0.6, tmax*0.8, tmax]
        m_vals = [Q * c * (1 - np.exp(-Q * t / V0)) for t in t_vals]
        V_vals = [V0 + Q * t for t in t_vals]
        c_vals = [m/V if V > 0 else 0 for m, V in zip(m_vals, V_vals)]
        
        return f"""================================================================================
                 ANALISIS COMPLETO - MEZCLAS (TANQUES)
================================================================================

DATOS DEL PROBLEMA:
--------------------------------------------------------------------------------
  Volumen inicial:      V0 = {V0:.2f} L
  Flujo (entrada/salida): Q = {Q:.2f} L/min
  Concentracion entrada: c = {c:.2f} g/L
  Rango de simulacion:  tmax = {tmax} min

PARAMETROS CALCULADOS:
--------------------------------------------------------------------------------
  Constante de tiempo: τ = V0/Q = {V0}/{Q} = {tau:.2f} min
  Masa maxima posible: m_max = Q·c·τ = {Q*c*tau:.2f} g

ECUACION DIFERENCIAL:
--------------------------------------------------------------------------------
  dm/dt = Q·c - (Q/V)·m
  
  donde: m = masa de soluto, V = volumen total
  
  Solucion: m(t) = Q·c·(1 - e^(-t/τ))
           m(t) = {Q*c:.2f}·(1 - e^(-t/{tau:.2f}))

COMPORTAMIENTO:
--------------------------------------------------------------------------------
  - En t = 0: m(0) = 0 g (sin soluto)
  - Cuando t → ∞: m(∞) = Q·c = {Q*c:.2f} g (estado estable)
  - La concentracion tiende a c = {c:.2f} g/L

TABLA DE VALORES:
--------------------------------------------------------------------------------
     t         Volumen      Masa soluto    Concentracion    % Estado final
     (min)       (L)           (g)           (g/L)            (%)
  --------------------------------------------------------------------------"""
+ "\n".join([f"    {t:>4.0f}      {V0+Q*t:>7.2f}       {Q*c*(1-np.exp(-Q*t/V0)):>9.2f}        {Q*c*(1-np.exp(-Q*t/V0))/(V0+Q*t) if V0+Q*t>0 else 0:>6.3f}         {Q*c*(1-np.exp(-Q*t/V0))/(Q*c)*100:>6.1f}" for t in t_vals]) + f"""

TIEMPOS CARACTERISTICOS:
--------------------------------------------------------------------------------
  Tiempo para 63.2% del cambio: τ = {tau:.2f} min
  Tiempo para 99.3% del cambio: 5τ = {5*tau:.2f} min
  Tiempo para alcanzar 90%: ~2.3τ = {2.3*tau:.2f} min

ANALISIS:
--------------------------------------------------------------------------------
  El sistema converge asintoticamente hacia la concentracion de entrada ({c} g/L)
  El volumen aumenta linealmente: V(t) = V0 + Q·t
  
  En t = {tmax}:
    - Volumen total: {V0 + Q*tmax:.2f} L
    - Masa de soluto: {Q*c*(1-np.exp(-Q*tmax/V0)):.2f} g
    - Concentracion: {Q*c*(1-np.exp(-Q*tmax/V0))/(V0+Q*tmax):.4f} g/L

CONCLUSION:
--------------------------------------------------------------------------------
  SISTEMA ESTABLE: Converge hacia concentracion de entrada = {c} g/L
  El tanque se llena mientras la concentracion se estabiliza

================================================================================
"""
    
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
            raices_txt = f"m1 = {m1:.6f},  m2 = {m2:.6f}"
            tipo_raiz = "Reales distintas"
        elif raices.get("tipo") == "repetida":
            m = raices.get("m", 0)
            estable = m < 0
            raices_txt = f"m = {m:.6f} (repetida)"
            tipo_raiz = "Raiz repetida"
        else:
            alpha = raices.get("alpha", 0)
            beta = raices.get("beta", 0)
            estable = alpha < 0
            raices_txt = f"α = {alpha:.4f},  β = {beta:.4f} (complejas)"
            tipo_raiz = "Complejas conjugadas"
        
        if raices.get("tipo") == "reales_distintas":
            m1 = raices.get("m1", 0)
            m2 = raices.get("m2", 0)
            C2 = (dy0 - m1 * y0) / (m2 - m1) if m2 != m1 else 0
            C1 = y0 - C2
            sol_text = f"y(x) = {C1:.4f}e^({m1:.4f}x) + {C2:.4f}e^({m2:.4f}x)"
            periodo = "N/A"
            tau = 1/abs(m1) if m1 < 0 else (1/abs(m2) if m2 < 0 else 0)
        elif raices.get("tipo") == "repetida":
            m = raices.get("m", 0)
            C2 = dy0 + m * y0
            C1 = y0
            sol_text = f"y(x) = ({C1:.4f} + {C2:.4f}x)e^({m:.4f}x)"
            periodo = "N/A"
            tau = 1/abs(m) if m != 0 else 0
        else:
            alpha = raices.get("alpha", 0)
            beta = raices.get("beta", 0)
            C1_val = y0
            C2_val = (dy0 - alpha * y0) / beta if beta != 0 else 0
            sol_text = f"y(x) = e^({alpha:.4f}x)[{C1_val:.4f}cos({beta:.4f}x) + {C2_val:.4f}sin({beta:.4f}x)]"
            periodo = f"T = 2π/β = {2*np.pi/beta:.4f}"
            tau = 1/abs(alpha) if alpha != 0 else 0
        
        xmax = 10
        x = np.linspace(0, xmax, 100)
        
        if raices.get("tipo") == "reales_distintas":
            m1 = raices.get("m1", 0)
            m2 = raices.get("m2", 0)
            C2 = (dy0 - m1 * y0) / (m2 - m1) if m2 != m1 else 0
            C1 = y0 - C2
            y = C1 * np.exp(m1 * x) + C2 * np.exp(m2 * x)
        elif raices.get("tipo") == "repetida":
            m = raices.get("m", 0)
            C2 = dy0 + m * y0
            C1 = y0
            y = (C1 + C2 * x) * np.exp(m * x)
        else:
            alpha = raices.get("alpha", 0)
            beta = raices.get("beta", 0)
            C1_val = y0
            C2_val = (dy0 - alpha * y0) / beta if beta != 0 else 0
            y = np.exp(alpha * x) * (C1_val * np.cos(beta * x) + C2_val * np.sin(beta * x))
        
        x_vals = [0, xmax*0.2, xmax*0.4, xmax*0.6, xmax*0.8, xmax]
        y_vals = [y[int(xv/xmax*99)] for xv in x_vals]
        
        return f"""================================================================================
              ANALISIS COMPLETO - ECUACION DE SEGUNDO ORDEN
================================================================================

DATOS DEL PROBLEMA:
--------------------------------------------------------------------------------
  Ecuacion diferencial: {a}y'' + {b}y' + {c}y = 0
  Condicion inicial:     y(0) = {y0}
  Derivada inicial:      y'(0) = {dy0}

ECUACION CARACTERISTICA:
--------------------------------------------------------------------------------
  {a}m² + {b}m + {c} = 0
  
  Discriminante: D = b² - 4ac = {b}² - 4({a})({c}) = {disc:.4f}
  
  Tipo de solucion: {tipo}
  Tipo de raices: {tipo_raiz}

RAICES CALCULADAS:
--------------------------------------------------------------------------------
  {raices_txt}

CONSTANTES DE INTEGRACION (C1, C2):
--------------------------------------------------------------------------------
  Resolviendo el sistema:
    C1 + C2 = y(0) = {y0}
    m1·C1 + m2·C2 = y'(0) = {dy0}
  
  Obtenemos:
    C1 = {y0 - (dy0 - raices.get('m1',0)*y0)/(raices.get('m2',0)-raices.get('m1',0)) if raices.get('tipo')=='reales_distintas' else (y0 if raices.get('tipo')=='repetida' else y0):.4f}
    C2 = {(dy0 - raices.get('m1',0)*y0)/(raices.get('m2',0)-raices.get('m1',0)) if raices.get('tipo')=='reales_distintas' else (dy0 + raices.get('m',0)*y0 if raices.get('tipo')=='repetida' else (dy0 - raices.get('alpha',0)*y0)/raices.get('beta',1) if raices.get('tipo')=='complejas' else 0):.4f}

SOLUCION PARTICULAR:
--------------------------------------------------------------------------------
  {sol_text}

TABLA DE VALORES y(x):
--------------------------------------------------------------------------------
       x          y(x)         Significado
  --------------------------------------------
"""
+ "\n".join([f"    {xv:>6.2f}     {yv:>10.4f}    {'x=0 (inicio)' if xv==0 else ('x='+str(xmax)+' (final)' if xv==xmax else f'x={xv:.1f}'):>12}" for xv, yv in zip(x_vals, y_vals)]) + f"""

ANALISIS DETALLADO:
--------------------------------------------------------------------------------
  Tipo de sistema: {"SOBREAMORTIGUADO" if raices.get("tipo")=="reales_distintas" else "CRITICAMENTE AMORTIGUADO" if raices.get("tipo")=="repetida" else "SUBAMORTIGUADO"}
  
  Estabilidad: {"ESTABLE" if estable else "INESTABLE"}
  
  {"✓ Raices reales negativas → Convergencia exponencial hacia y=0" if (raices.get("tipo")=="reales_distintas" and estable) else ""}
  {"✓ Raiz real negativa repetida → Retorno rapido sin oscilaciones" if (raices.get("tipo")=="repetida" and estable) else ""}
  {"✓ Parte real negativa → Oscilaciones amortiguadas hacia y=0" if (raices.get("tipo")=="complejas" and estable) else ""}
  {"✗ Raiz real positiva → Crecimiento exponencial (inestable)" if (raices.get("tipo")=="reales_distintas" and not estable) else ""}
  {"✗ Parte real positiva → Oscilaciones crecientes (inestable)" if (raices.get("tipo")=="complejas" and not estable) else ""}

TIEMPOS CARACTERISTICOS:
--------------------------------------------------------------------------------
  Constante de tiempo (τ): {tau:.2f}
  {"Periodo de oscilacion: T = " + f"{2*np.pi/beta:.4f}" if raices.get("tipo")=="complejas" else "Sin oscilacion (no oscila)"}
  {"Frecuencia: f = " + f"{beta/(2*np.pi):.4f}" if raices.get("tipo")=="complejas" else ""}

COMPORTAMIENTO A LARGO PLAZO:
--------------------------------------------------------------------------------
  """
+ (f"y(x) → 0 cuando x → ∞ (convergencia exponencial)" if estable else f"y(x) → {'±∞' if raices.get('tipo')!='complejas' else 'oscilaciones crecientes'} cuando x → ∞ (divergencia)") + f"""

CONCLUSION:
--------------------------------------------------------------------------------
  {"SISTEMA ESTABLE: La solucion converge asintoticamente hacia y = 0" if estable else "SISTEMA INESTABLE: La solucion diverge - requiere intervencion"}
  {"Tipo de respuesta: Sin oscilaciones (amortiguamiento rapido)" if raices.get("tipo")!="complejas" else f"Tipo de respuesta: Oscilatoria con frecuencia β = {beta:.4f}"}

================================================================================
"""
        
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
