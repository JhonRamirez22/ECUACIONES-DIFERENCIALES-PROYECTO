import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import sys

def clear_screen():
    import os
    os.system('cls' if os.name == 'nt' else 'clear')

def banner():
    print("=" * 70)
    print("   SIMULADOR DE ECUACIONES DIFERENCIALES")
    print("   Aplicacion en Ingenieria de Software")
    print("=" * 70)
    print()

def menu_principal():
    print("\n" + "=" * 70)
    print("                    MENU PRINCIPAL")
    print("=" * 70)
    print("  1. Modelo de Primer Orden (Ley de Enfriamiento de Newton)")
    print("  2. Modelo de Segundo Orden - Raices Reales Distintas")
    print("  3. Modelo de Segundo Orden - Raices Reales Repetidas")
    print("  4. Modelo de Segundo Orden - Raices Complejas (Subamortiguado)")
    print("  5. Simular todos los modelos del proyecto")
    print("  6. Salir")
    print("=" * 70)
    opcion = input("\n  Seleccione una opcion (1-6): ")
    return opcion

def modelo_primer_orden():
    clear_screen()
    print("\n" + "=" * 70)
    print("   MODELO DE PRIMER ORDEN: LEY DE ENFRIAMIENTO DE NEWTON")
    print("=" * 70)
    print("\n  Ecuacion: dT/dt = k(T - Tm)")
    print("  Solucion: T(t) = Tm + (T0 - Tm) * e^(kt)")
    print()

    try:
        print("-" * 50)
        T0 = float(input("  Temperatura inicial del objeto (T0 en C): "))
        Tm = float(input("  Temperatura ambiente (Tm en C): "))
        k = float(input("  Constante de proporcionalidad (k): "))
        t_max = float(input("  Tiempo maximo de simulacion (minutos): "))
        print("-" * 50)

        if T0 <= Tm:
            print("\n  ERROR: T0 debe ser mayor que Tm para que haya enfriamiento.")
            input("\n  Presione Enter para continuar...")
            return

        t = np.linspace(0, t_max, 500)
        T = Tm + (T0 - Tm) * np.exp(k * t)

        print("\n" + "=" * 70)
        print("                    RESULTADOS")
        print("=" * 70)
        print(f"\n  Ecuacion diferencial: dT/dt = {k}(T - {Tm})")
        print(f"  Condiciones iniciales: T(0) = {T0}C")
        print(f"  Temperatura ambiente: Tm = {Tm}C")
        print(f"  Constante: k = {k}")

        tiempos_eval = [5, 10, 15, 20, 30, 40, 50]
        print("\n  Tabla de temperaturas:")
        print("  " + "-" * 40)
        print("  |{:^15}|{:^20}|".format("Tiempo (min)", "Temperatura (C)"))
        print("  " + "-" * 40)
        for ti in tiempos_eval:
            if ti <= t_max:
                Ti = Tm + (T0 - Tm) * np.exp(k * ti)
                print("  |{:^15.1f}|{:^20.2f}|".format(ti, Ti))
        print("  " + "-" * 40)

        if k < 0:
            tiempo_40 = np.log(0.2) / k if (T0 - Tm) * k < 0 else float('inf')
            if tiempo_40 > 0 and tiempo_40 < t_max:
                print(f"\n  Tiempo para alcanzar 40C: {abs(tiempo_40):.2f} minutos")
            elif tiempo_40 > t_max:
                print(f"\n  Advertencia: No alcanza 40C en el tiempo de simulacion")

        print("\n  ANALISIS DE ESTABILIDAD:")
        print("  - Si k < 0: Sistema ESTABLE (enfriamiento hacia Tm)")
        print("  - Si k > 0: Sistema INESTABLE (calentamiento divergente)")
        print(f"\n  Estabilidad: {'ESTABLE' if k < 0 else 'INESTABLE'}")
        print("=" * 70)

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
        fig.suptitle(f'Modelo de Primer Orden: Enfriamiento de Newton\nT(t) = {Tm} + ({T0} - {Tm})e^({k}t)', 
                     fontsize=12, fontweight='bold')

        ax1.plot(t, T, 'r-', linewidth=2, label='Temperatura T(t)')
        ax1.axhline(Tm, color='gray', linestyle='--', linewidth=1.5, label=f'Tm = {Tm}C')
        ax1.axhline(40, color='green', linestyle=':', linewidth=2, label='Reinicio seguro (40C)')
        ax1.fill_between(t, Tm, T, alpha=0.2, color='red')
        ax1.set_xlabel('Tiempo t (minutos)')
        ax1.set_ylabel('Temperatura T(t) (C)')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        ax1.set_title('Curva de Enfriamiento')

        ax2.semilogy(t, np.abs(T - Tm) + 1e-10, 'b-', linewidth=2)
        ax2.set_xlabel('Tiempo t (minutos)')
        ax2.set_ylabel('|T - Tm| (escala log)')
        ax2.grid(True, alpha=0.3)
        ax2.set_title('Enfriamiento en Escala Logaritmica')

        plt.tight_layout()
        plt.savefig('simulacion_primer_orden.png', dpi=150, bbox_inches='tight')
        plt.show()

    except ValueError:
        print("\n  ERROR: Por favor ingrese valores numericos validos.")
    except Exception as e:
        print(f"\n  ERROR: {e}")

    input("\n  Presione Enter para continuar...")

def modelo_segundo_orden_raices_reales():
    clear_screen()
    print("\n" + "=" * 70)
    print("   MODELO 2do ORDEN: RAICES REALES DISTINTAS")
    print("=" * 70)
    print("\n  Ecuacion: ay'' + by' + cy = 0")
    print("  Solucion: y(x) = C1*e^(m1*x) + C2*e^(m2*x)")
    print()

    try:
        print("-" * 50)
        a = float(input("  Coeficiente a: "))
        b = float(input("  Coeficiente b: "))
        c = float(input("  Coeficiente c: "))
        y0 = float(input("  Condicion inicial y(0): "))
        dy0 = float(input("  Derivada inicial y'(0): "))
        x_max = float(input("  Variable maxima x: "))
        print("-" * 50)

        discriminante = b**2 - 4*a*c

        if discriminante < 0:
            print("\n  ERROR: Discriminante negativo. Use opcion 4 para raices complejas.")
            input("\n  Presione Enter para continuar...")
            return

        if a == 0:
            print("\n  ERROR: 'a' no puede ser cero para ecuacion de segundo orden.")
            input("\n  Presione Enter para continuar...")
            return

        m1 = (-b + np.sqrt(discriminante)) / (2*a)
        m2 = (-b - np.sqrt(discriminante)) / (2*a)

        C2 = dy0 / (m1 - m2) - y0 * m1 / (m1 - m2) if m1 != m2 else 0
        C1 = y0 - C2

        x = np.linspace(0, x_max, 500)
        y = C1 * np.exp(m1 * x) + C2 * np.exp(m2 * x)

        print("\n" + "=" * 70)
        print("                    RESULTADOS")
        print("=" * 70)
        print(f"\n  Ecuacion: {a}y'' + {b}y' + {c}y = 0")
        print(f"  Ecuacion caracteristica: {a}m^2 + {b}m + {c} = 0")
        print(f"  Raices: m1 = {m1:.4f}, m2 = {m2:.4f}")
        print(f"  Constantes: C1 = {C1:.4f}, C2 = {C2:.4f}")
        print(f"  Solucion: y(x) = {C1:.4f}e^({m1:.4f}x) + {C2:.4f}e^({m2:.4f}x)")

        print("\n  Tabla de valores:")
        print("  " + "-" * 50)
        print("  |{:^15}|{:^20}|{:^10}|".format("x", "y(x)", "Tipo"))
        print("  " + "-" * 50)
        for xi in np.linspace(0, x_max, 8):
            yi = C1 * np.exp(m1 * xi) + C2 * np.exp(m2 * xi)
            tipo = "Estable" if m1 < 0 and m2 < 0 else "Inestable"
            print("  |{:^15.2f}|{:^20.4f}|{:^10}|".format(xi, yi, tipo))
        print("  " + "-" * 50)

        print("\n  ANALISIS DE ESTABILIDAD:")
        if m1 > 0 or m2 > 0:
            print("  - Sistema INESTABLE: Al menos una raz es positiva")
            print("  - Las soluciones divergen exponencialmente")
        elif m1 < 0 and m2 < 0:
            print("  - Sistema ESTABLE: Ambas raices son negativas")
            print("  - Las soluciones convergen a cero")
        else:
            print("  - Sistema MARGINALMENTE ESTABLE")
        print(f"\n  Estabilidad: {'ESTABLE' if m1 < 0 and m2 < 0 else 'INESTABLE'}")
        print("=" * 70)

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
        fig.suptitle(f'Sobreamortiguado: y(x) = {C1:.2f}e^({m1:.2f}x) + {C2:.2f}e^({m2:.2f}x)', 
                     fontsize=12, fontweight='bold')

        ax1.plot(x, y, 'b-', linewidth=2, label='y(x)')
        ax1.axhline(0, color='k', linestyle='-', linewidth=0.5)
        ax1.axhline(y0, color='g', linestyle='--', alpha=0.5, label=f'y(0) = {y0}')
        ax1.fill_between(x, 0, y, where=(y > 0), alpha=0.3, color='blue')
        ax1.fill_between(x, 0, y, where=(y < 0), alpha=0.3, color='red')
        ax1.set_xlabel('Variable x')
        ax1.set_ylabel('y(x)')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        ax1.set_title('Comportamiento del Sistema')

        stability_color = 'green' if (m1 < 0 and m2 < 0) else 'red'
        ax2.text(0.5, 0.5, f'ESTABILIDAD:\n{"ESTABLE" if m1 < 0 and m2 < 0 else "INESTABLE"}\n\n'
                           f'm1 = {m1:.4f}\nm2 = {m2:.4f}', 
                ha='center', va='center', fontsize=14, fontweight='bold',
                bbox=dict(boxstyle='round', facecolor=stability_color, alpha=0.3))
        ax2.set_xlim([0, 1])
        ax2.set_ylim([0, 1])
        ax2.axis('off')
        ax2.set_title('Analisis de Estabilidad')

        plt.tight_layout()
        plt.savefig('simulacion_raices_reales.png', dpi=150, bbox_inches='tight')
        plt.show()

    except ValueError:
        print("\n  ERROR: Por favor ingrese valores numericos validos.")
    except Exception as e:
        print(f"\n  ERROR: {e}")

    input("\n  Presione Enter para continuar...")

def modelo_segundo_orden_raices_repetidas():
    clear_screen()
    print("\n" + "=" * 70)
    print("   MODELO 2do ORDEN: RAICES REALES REPETIDAS")
    print("=" * 70)
    print("\n  Ecuacion: ay'' + by' + cy = 0")
    print("  Solucion: y(x) = (C1 + C2*x)*e^(m*x)")
    print()

    try:
        print("-" * 50)
        a = float(input("  Coeficiente a: "))
        b = float(input("  Coeficiente b: "))
        c = float(input("  Coeficiente c: "))
        y0 = float(input("  Condicion inicial y(0): "))
        dy0 = float(input("  Derivada inicial y'(0): "))
        x_max = float(input("  Variable maxima x: "))
        print("-" * 50)

        discriminante = b**2 - 4*a*c

        if discriminante >= 0:
            m1 = (-b + np.sqrt(discriminante)) / (2*a)
            m2 = (-b - np.sqrt(discriminante)) / (2*a)
            if abs(m1 - m2) > 1e-10:
                print("\n  ERROR: Las raices no son repetidas. Use opcion 2.")
                input("\n  Presione Enter para continuar...")
                return

        m = -b / (2*a)

        if a == 0:
            print("\n  ERROR: 'a' no puede ser cero.")
            input("\n  Presione Enter para continuar...")
            return

        C1 = y0
        C2 = dy0 + m * y0

        x = np.linspace(0, x_max, 500)
        y = (C1 + C2 * x) * np.exp(m * x)

        print("\n" + "=" * 70)
        print("                    RESULTADOS")
        print("=" * 70)
        print(f"\n  Ecuacion: {a}y'' + {b}y' + {c}y = 0")
        print(f"  Ecuacion caracteristica: {a}m^2 + {b}m + {c} = 0")
        print(f"  Raiz repetida: m = {m:.4f}")
        print(f"  Constantes: C1 = {C1:.4f}, C2 = {C2:.4f}")
        print(f"  Solucion: y(x) = ({C1:.4f} + {C2:.4f}x)e^({m:.4f}x)")

        print("\n  Tabla de valores:")
        print("  " + "-" * 50)
        print("  |{:^15}|{:^20}|{:^15}|".format("x", "y(x)", "Tipo"))
        print("  " + "-" * 50)
        for xi in np.linspace(0, x_max, 8):
            yi = (C1 + C2 * xi) * np.exp(m * xi)
            tipo = "Estable" if m < 0 else "Inestable"
            print("  |{:^15.2f}|{:^20.4f}|{:^15}|".format(xi, yi, tipo))
        print("  " + "-" * 50)

        print("\n  ANALISIS DE ESTABILIDAD:")
        if m < 0:
            print("  - Sistema CRITICAMENTE AMORTIGUADO y ESTABLE")
            print("  - Retorna a cero rapidamente sin oscilaciones")
        else:
            print("  - Sistema CRITICAMENTE AMORTIGUADO pero INESTABLE")
            print("  - Las soluciones divergen")
        print(f"\n  Estabilidad: {'ESTABLE' if m < 0 else 'INESTABLE'}")
        print("=" * 70)

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
        fig.suptitle(f'Criticamente Amortiguado: y(x) = ({C1:.2f} + {C2:.2f}x)e^({m:.2f}x)', 
                     fontsize=12, fontweight='bold')

        ax1.plot(x, y, 'm-', linewidth=2, label='y(x)')
        ax1.axhline(0, color='k', linestyle='-', linewidth=0.5)
        ax1.axhline(y0, color='g', linestyle='--', alpha=0.5, label=f'y(0) = {y0}')
        ax1.fill_between(x, 0, y, where=(y > 0), alpha=0.3, color='green')
        ax1.fill_between(x, 0, y, where=(y < 0), alpha=0.3, color='red')
        ax1.set_xlabel('Variable x')
        ax1.set_ylabel('y(x)')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        ax1.set_title('Comportamiento del Sistema')

        ax2.text(0.5, 0.5, f'ESTABILIDAD:\n{"ESTABLE" if m < 0 else "INESTABLE"}\n\n'
                           f'm = {m:.4f} (repetida)', 
                ha='center', va='center', fontsize=14, fontweight='bold',
                bbox=dict(boxstyle='round', facecolor='green' if m < 0 else 'red', alpha=0.3))
        ax2.set_xlim([0, 1])
        ax2.set_ylim([0, 1])
        ax2.axis('off')
        ax2.set_title('Analisis de Estabilidad')

        plt.tight_layout()
        plt.savefig('simulacion_raices_repetidas.png', dpi=150, bbox_inches='tight')
        plt.show()

    except ValueError:
        print("\n  ERROR: Por favor ingrese valores numericos validos.")
    except Exception as e:
        print(f"\n  ERROR: {e}")

    input("\n  Presione Enter para continuar...")

def modelo_segundo_orden_subamortiguado():
    clear_screen()
    print("\n" + "=" * 70)
    print("   MODELO 2do ORDEN: RAICES COMPLEJAS (SUBAMORTIGUADO)")
    print("=" * 70)
    print("\n  Ecuacion: ay'' + by' + cy = 0")
    print("  Solucion: y(x) = e^(ax)(C1*cos(bx) + C2*sin(bx))")
    print()

    try:
        print("-" * 50)
        a = float(input("  Coeficiente a: "))
        b_coef = float(input("  Coeficiente b: "))
        c = float(input("  Coeficiente c: "))
        y0 = float(input("  Condicion inicial y(0): "))
        dy0 = float(input("  Derivada inicial y'(0): "))
        x_max = float(input("  Variable maxima x: "))
        print("-" * 50)

        if a == 0:
            print("\n  ERROR: 'a' no puede ser cero.")
            input("\n  Presione Enter para continuar...")
            return

        discriminante = b_coef**2 - 4*a*c

        if discriminante >= 0:
            print("\n  ERROR: Las raices no son complejas. Use opcion 2 o 3.")
            input("\n  Presione Enter para continuar...")
            return

        alpha = -b_coef / (2*a)
        beta = np.sqrt(abs(discriminante)) / (2*a)

        C1 = y0
        C2 = (dy0 - alpha * y0) / beta if beta != 0 else 0

        x = np.linspace(0, x_max, 500)
        y = np.exp(alpha * x) * (C1 * np.cos(beta * x) + C2 * np.sin(beta * x))

        print("\n" + "=" * 70)
        print("                    RESULTADOS")
        print("=" * 70)
        print(f"\n  Ecuacion: {a}y'' + {b_coef}y' + {c}y = 0")
        print(f"  Ecuacion caracteristica: {a}m^2 + {b_coef}m + {c} = 0")
        print(f"  Raices complejas: m = {alpha:.4f} +/- {beta:.4f}i")
        print(f"  Amplitud: alpha = {alpha:.4f}, Frecuencia: beta = {beta:.4f}")
        print(f"  Constantes: C1 = {C1:.4f}, C2 = {C2:.4f}")
        print(f"  Solucion: y(x) = e^({alpha:.4f}x)[{C1:.4f}cos({beta:.4f}x) + {C2:.4f}sin({beta:.4f}x)]")

        print("\n  Tabla de valores:")
        print("  " + "-" * 50)
        print("  |{:^15}|{:^20}|{:^15}|".format("x", "y(x)", "Tipo"))
        print("  " + "-" * 50)
        for xi in np.linspace(0, x_max, 8):
            yi = np.exp(alpha * xi) * (C1 * np.cos(beta * xi) + C2 * np.sin(beta * xi))
            tipo = "Estable" if alpha < 0 else "Inestable"
            print("  |{:^15.2f}|{:^20.4f}|{:^15}|".format(xi, yi, tipo))
        print("  " + "-" * 50)

        print("\n  ANALISIS DE ESTABILIDAD:")
        if alpha < 0:
            print("  - Sistema SUBAMORTIGUADO y ESTABLE")
            print("  - Oscila pero converge a cero")
        else:
            print("  - Sistema SUBAMORTIGUADO e INESTABLE")
            print("  - Oscila con amplitud creciente (colapso)")
        print(f"  Periodo de oscilacion: T = {2*np.pi/beta:.4f}")
        print(f"\n  Estabilidad: {'ESTABLE' if alpha < 0 else 'INESTABLE'}")
        print("=" * 70)

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
        fig.suptitle(f'Subamortiguado: y(x) = e^({alpha:.2f}x)[{C1:.2f}cos({beta:.2f}x) + {C2:.2f}sin({beta:.2f}x)]', 
                     fontsize=12, fontweight='bold')

        ax1.plot(x, y, 'orange', linewidth=2, label='y(x)')
        ax1.plot(x, np.exp(alpha * x) * np.sqrt(C1**2 + C2**2), 'g--', alpha=0.5, label='Envolvente superior')
        ax1.plot(x, -np.exp(alpha * x) * np.sqrt(C1**2 + C2**2), 'g--', alpha=0.5, label='Envolvente inferior')
        ax1.axhline(0, color='k', linestyle='-', linewidth=0.5)
        ax1.fill_between(x, -np.exp(alpha * x) * np.sqrt(C1**2 + C2**2), 
                         np.exp(alpha * x) * np.sqrt(C1**2 + C2**2), alpha=0.1, color='orange')
        ax1.set_xlabel('Variable x')
        ax1.set_ylabel('y(x)')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        ax1.set_title('Comportamiento Oscilatorio')

        ax2.text(0.5, 0.5, f'ESTABILIDAD:\n{"ESTABLE" if alpha < 0 else "INESTABLE"}\n\n'
                           f'Alpha = {alpha:.4f}\nBeta = {beta:.4f}\nT = {2*np.pi/beta:.4f}', 
                ha='center', va='center', fontsize=14, fontweight='bold',
                bbox=dict(boxstyle='round', facecolor='green' if alpha < 0 else 'red', alpha=0.3))
        ax2.set_xlim([0, 1])
        ax2.set_ylim([0, 1])
        ax2.axis('off')
        ax2.set_title('Analisis de Estabilidad')

        plt.tight_layout()
        plt.savefig('simulacion_subamortiguado.png', dpi=150, bbox_inches='tight')
        plt.show()

    except ValueError:
        print("\n  ERROR: Por favor ingrese valores numericos validos.")
    except Exception as e:
        print(f"\n  ERROR: {e}")

    input("\n  Presione Enter para continuar...")

def simular_proyecto_completo():
    clear_screen()
    print("\n" + "=" * 70)
    print("   SIMULACION COMPLETA DEL PROYECTO")
    print("   Ecuaciones Diferenciales en Ingenieria de Software")
    print("=" * 70)

    x = np.linspace(0, 10, 500)
    t_enfriamiento = np.linspace(0, 100, 500)

    Tm, T0, k = 25, 100, -0.03101
    T_procesador = Tm + (T0 - Tm) * np.exp(k * t_enfriamiento)

    y_model1 = 110 * np.exp(2*x) - 70 * np.exp(3*x)
    y_model2 = 195 * np.exp(-2*x) - 75 * np.exp(-5*x)
    y_model3 = (70 + 218*x) * np.exp(-3*x)
    y_model4 = (50 + 70*x) * np.exp(-1.5*x)
    y_model5 = np.exp(x) * (10*np.cos(2*x) + 5*np.sin(2*x) + 3.75)

    modelos = [
        ("Modelo 1er Orden: Enfriamiento CPU", t_enfriamiento, T_procesador, "Temperatura T(t) (C)", "r-"),
        ("Modelo 2do Orden: Uso CPU (Inestable)", x, y_model1, "CPU y(x) (%)", "b-"),
        ("Modelo 2do Orden: Solicitudes (Estable)", x, y_model2, "Solicitudes y(x)", "g-"),
        ("Modelo 2do Orden: Recuperacion Servidor", x, y_model3, "Recursos y(x) (%)", "m-"),
        ("Modelo 2do Orden: Balanceador de Carga", x, y_model4, "Conexiones y(x)", "c-"),
        ("Modelo 2do Orden: Trafico Red (Oscilatorio)", x, y_model5, "Paquetes y(x)/s", "orange"),
    ]

    fig, axes = plt.subplots(3, 2, figsize=(14, 12))
    fig.suptitle('Simulacion Completa: Ecuaciones Diferenciales en Ingenieria de Software', 
                 fontsize=14, fontweight='bold')

    for idx, (titulo, x_data, y_data, ylabel, color) in enumerate(modelos):
        ax = axes[idx // 2, idx % 2]
        ax.plot(x_data, y_data, color, linewidth=2)
        ax.set_title(titulo, fontsize=10, fontweight='bold')
        ax.set_xlabel('Variable' if idx % 2 == 1 else 'Tiempo (min)')
        ax.set_ylabel(ylabel)
        ax.grid(True, alpha=0.3)
        ax.axhline(0, color='k', linestyle='-', linewidth=0.5, alpha=0.3)

    plt.tight_layout()
    plt.savefig('simulacion_proyecto_completo.png', dpi=150, bbox_inches='tight')
    plt.show()

    print("\n" + "=" * 70)
    print("   RESUMEN DE MODELOS")
    print("=" * 70)

    modelos_info = [
        ("Enfriamiento CPU", "1er Orden", "k = -0.03101", "ESTABLE"),
        ("Uso CPU", "2do Orden - m1=2, m2=3", "Sobreamortiguado", "INESTABLE"),
        ("Solicitudes", "2do Orden - m1=-2, m2=-5", "Sobreamortiguado", "ESTABLE"),
        ("Recuperacion", "2do Orden - m=-3 (rep)", "Criticamente Amort.", "ESTABLE"),
        ("Balanceador", "2do Orden - m=-1.5 (rep)", "Criticamente Amort.", "ESTABLE"),
        ("Trafico Red", "2do Orden - m=1+/-2i", "Subamortiguado", "INESTABLE"),
    ]

    print("\n  |{:^20}|{:^25}|{:^20}|{:^12}|".format(
        "Modelo", "Tipo", "Comportamiento", "Estabilidad"))
    print("  " + "-" * 80)
    for info in modelos_info:
        print("  |{:^20}|{:^25}|{:^20}|{:^12}|".format(*info))
    print("  " + "-" * 80)

    print("\n  CONCLUSIONES:")
    print("  1. El procesador tarda ~52 min en alcanzar 40C para reinicio seguro")
    print("  2. El modelo de CPU es INESTABLE: representa fuga de recursos")
    print("  3. Solicitudes, recuperacion y balanceador son ESTABLES")
    print("  4. El trafico de red es INESTABLE: congestion ciclica")
    print("=" * 70)

    input("\n  Presione Enter para continuar...")

def main():
    while True:
        clear_screen()
        banner()
        opcion = menu_principal()

        if opcion == '1':
            modelo_primer_orden()
        elif opcion == '2':
            modelo_segundo_orden_raices_reales()
        elif opcion == '3':
            modelo_segundo_orden_raices_repetidas()
        elif opcion == '4':
            modelo_segundo_orden_subamortiguado()
        elif opcion == '5':
            simular_proyecto_completo()
        elif opcion == '6':
            clear_screen()
            print("\n  Gracias por usar el simulador!")
            print("  Archivos generados en la carpeta de simulacion.")
            break
        else:
            print("\n  ERROR: Opcion no valida. Seleccione 1-6.")
            input("\n  Presione Enter para continuar...")

if __name__ == "__main__":
    main()
