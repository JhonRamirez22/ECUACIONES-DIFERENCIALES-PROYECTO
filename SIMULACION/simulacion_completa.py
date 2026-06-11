import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import matplotlib.patches as mpatches

plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.size'] = 10

def modelo_enfriamiento_primer_orden(t, Tm, T0, k):
    return Tm + (T0 - Tm) * np.exp(k * t)

def modelo_segundo_orden_raices_reales_positivas(x, C1, C2, m1, m2):
    return C1 * np.exp(m1 * x) + C2 * np.exp(m2 * x)

def modelo_segundo_orden_raices_reales_negativas(x, C1, C2, m1, m2):
    return C1 * np.exp(m1 * x) + C2 * np.exp(m2 * x)

def modelo_segundo_orden_raices_repetidas(x, C1, C2, m):
    return (C1 + C2 * x) * np.exp(m * x)

def modelo_segundo_orden_raices_complejas(x, C1, C2, alpha, beta, A):
    return np.exp(alpha * x) * (C1 * np.cos(beta * x) + C2 * np.sin(beta * x) + A)

x = np.linspace(0, 10, 500)
t_enfriamiento = np.linspace(0, 100, 500)

Tm = 25
T0 = 100
k = -0.03101
T_procesador = modelo_enfriamiento_primer_orden(t_enfriamiento, Tm, T0, k)

y_model1 = modelo_segundo_orden_raices_reales_positivas(x, 110, -70, 2, 3)
y_model2 = modelo_segundo_orden_raices_reales_negativas(x, 195, -75, -2, -5)
y_model3 = modelo_segundo_orden_raices_repetidas(x, 70, 218, -3)
y_model4 = modelo_segundo_orden_raices_repetidas(x, 50, 70, -1.5)
y_model5 = modelo_segundo_orden_raices_complejas(x, 10, 5, 1, 2, 3.75)

analisis = {
    'modelo1': {
        'titulo': 'Uso de CPU (Inestable)',
        'tipo': 'Sobreamortiguado',
        'descripcion': 'Raices reales positivas: m1=2, m2=3',
        'estabilidad': 'INESTABLE',
        'color_estabilidad': '#ff4444',
        'conclusion': 'Fuga de recursos o bucle infinito que satura la CPU exponencialmente.'
    },
    'modelo2': {
        'titulo': 'Solicitudes en Plataforma',
        'tipo': 'Sobreamortiguado',
        'descripcion': 'Raices reales negativas: m1=-2, m2=-5',
        'estabilidad': 'ESTABLE',
        'color_estabilidad': '#44aa44',
        'conclusion': 'Las solicitudes se drenan rapidamente hacia cero sin oscilaciones prejudiciales.'
    },
    'modelo3': {
        'titulo': 'Recuperacion de Servidor',
        'tipo': 'Criticamente Amortiguado',
        'descripcion': 'Raices repetidas: m=-3',
        'estabilidad': 'ESTABLE',
        'color_estabilidad': '#44aa44',
        'conclusion': 'Garantiza el retorno mas rapido a la estabilizacion de los recursos.'
    },
    'modelo4': {
        'titulo': 'Balanceador de Carga',
        'tipo': 'Criticamente Amortiguado',
        'descripcion': 'Raices repetidas: m=-1.5',
        'estabilidad': 'ESTABLE',
        'color_estabilidad': '#44aa44',
        'conclusion': 'El balanceador desconecta excedentes suavemente sin crear picos de latencia.'
    },
    'modelo5': {
        'titulo': 'Trafico de Red (Oscilatorio)',
        'tipo': 'Subamortiguado',
        'descripcion': 'Raices complejas: 1 +/- 2i',
        'estabilidad': 'INESTABLE',
        'color_estabilidad': '#ff4444',
        'conclusion': 'Colapso en la red por congestion ciclica. Oscilaciones divergentes.'
    }
}

fig = plt.figure(figsize=(16, 14))
fig.suptitle('Simulacion de Ecuaciones Diferenciales en Ingenieria de Software', 
             fontsize=16, fontweight='bold', y=0.98)

gs = fig.add_gridspec(4, 2, hspace=0.35, wspace=0.25, height_ratios=[1.2, 1, 1, 0.8])

ax1 = fig.add_subplot(gs[0, :])
ax1.plot(t_enfriamiento, T_procesador, 'r-', linewidth=2, label='Temperatura del Procesador')
ax1.axhline(Tm, color='gray', linestyle='--', linewidth=1.5, label=f'Temperatura Ambiente (Tm = {Tm}C)')
ax1.axhline(40, color='green', linestyle=':', linewidth=2, label='Temperatura de Reinicio Seguro (40C)')
ax1.axvline(np.log(0.2)/k, color='orange', linestyle='-.', linewidth=1.5, alpha=0.7, 
            label=f't = {abs(np.log(0.2)/k):.1f} min')
ax1.fill_between(t_enfriamiento, 0, T_procesador, alpha=0.1, color='red')
ax1.set_title('Modelo de Primer Orden: Ley de Enfriamiento de Newton (Procesador)', 
              fontsize=12, fontweight='bold')
ax1.set_xlabel('Tiempo t (minutos)')
ax1.set_ylabel('Temperatura T(t) (C)')
ax1.legend(loc='upper right', fontsize=9)
ax1.grid(True, alpha=0.3)
ax1.set_xlim([0, 100])
ax1.set_ylim([20, 105])

textstr = '\n'.join([
    f'Ecuacion: dT/dt = k(T - Tm)',
    f'T(0) = 100C, Tm = 25C, k = {k:.5f} min^-1',
    f'T(20) = {modelo_enfriamiento_primer_orden(20, Tm, T0, k):.2f}C',
    f'Tiempo para 40C: {abs(np.log(0.2)/k):.1f} minutos'
])
props = dict(boxstyle='round', facecolor='wheat', alpha=0.8)
ax1.text(0.02, 0.97, textstr, transform=ax1.transAxes, fontsize=9,
         verticalalignment='top', bbox=props)

modelos_info = [
    (ax1, None), 
]

for idx, (key, info) in enumerate(analisis.items()):
    if idx < 2:
        ax = fig.add_subplot(gs[1, idx])
    elif idx < 4:
        ax = fig.add_subplot(gs[2, idx-2])
    else:
        ax = fig.add_subplot(gs[3, 0])
    
    y_model = [y_model1, y_model2, y_model3, y_model4, y_model5][idx]
    color = ['blue', 'green', 'magenta', 'cyan', 'orange'][idx]
    
    ax.plot(x, y_model, color, linewidth=2, label='y(x)')
    ax.axhline(0, color='black', linestyle='-', linewidth=0.5, alpha=0.3)
    ax.set_title(f'Modelo 2do Orden: {info["titulo"]}', fontsize=11, fontweight='bold')
    ax.set_xlabel('Variable x')
    ax.set_ylabel('y(x)')
    ax.legend(loc='best', fontsize=9)
    ax.grid(True, alpha=0.3)
    
    stability_box = mpatches.FancyBboxPatch(
        (0.02, 0.02), 0.96, 0.15,
        boxstyle="round,pad=0.02", 
        facecolor=info['color_estabilidad'], alpha=0.2,
        transform=ax.transAxes
    )
    ax.add_patch(stability_box)
    
    if idx == 4:
        ax.set_ylim([-1000, 5000])
    elif idx == 0:
        ax.set_ylim([-200, 500])

    conclusion_text = f'{info["estabilidad"]}: {info["conclusion"]}'
    ax.text(0.5, 0.03, conclusion_text, transform=ax.transAxes, fontsize=8,
            ha='center', va='bottom', color=info['color_estabilidad'], fontweight='bold')

ax_resumen = fig.add_subplot(gs[3, 1])
ax_resumen.axis('off')

resumen_text = """
ECUACIONES DIFERENCIALES UTILIZADAS:

1. Primer Orden:   T(t) = 25 + 75e^(-0.03101t)

2. Uso CPU:         y'' - 5y' + 6y = 0
   Solucion:        y(x) = 110e^(2x) - 70e^(3x)

3. Solicitudes:     y'' + 7y' + 10y = 0
   Solucion:        y(x) = 195e^(-2x) - 75e^(-5x)

4. Recuperacion:    y'' + 6y' + 9y = 0
   Solucion:        y(x) = (70 + 218x)e^(-3x)

5. Balanceador:     4y'' + 12y' + 9y = 0
   Solucion:        y(x) = (50 + 70x)e^(-1.5x)

6. Trafico Red:     y'' - 2y' + 5y = 15e^x
   Solucion:        y(x) = e^x(10cos(2x) + 5sin(2x) + 3.75)
"""
ax_resumen.text(0.05, 0.95, resumen_text, transform=ax_resumen.transAxes,
                fontsize=9, verticalalignment='top', fontfamily='monospace',
                bbox=dict(boxstyle='round', facecolor='#f0f0f0', alpha=0.8))

plt.savefig('simulacion_completa_profesional.png', dpi=150, bbox_inches='tight', 
           facecolor='white', edgecolor='none')
plt.show()

print("=" * 70)
print("ANALISIS DE ESTABILIDAD DE LOS MODELOS")
print("=" * 70)

print("\nMODELO 1: ENFRIAMIENTO DE PROCESADOR (PRIMER ORDEN)")
print("-" * 50)
print(f"  Ecuacion: dT/dt = k(T - Tm)")
print(f"  T(0) = {T0}C, Tm = {Tm}C, k = {k:.5f} min^-1")
print(f"  T(20) = {modelo_enfriamiento_primer_orden(20, Tm, T0, k):.2f}C")
print(f"  T(40) = {modelo_enfriamiento_primer_orden(40, Tm, T0, k):.2f}C")
print(f"  Tiempo para 40C: {abs(np.log(0.2)/k):.1f} minutos")

print("\nMODELO 2: USO DE CPU (INESTABLE)")
print("-" * 50)
print(f"  Ecuacion: y'' - 5y' + 6y = 0")
print(f"  Raices caracteristicas: m1 = 2, m2 = 3")
print(f"  Tipo: Sobreamortiguado (raices reales positivas)")
print(f"  Estabilidad: INESTABLE")
print(f"  Solucion: y(x) = 110e^(2x) - 70e^(3x)")
print(f"  y(5) = {modelo_segundo_orden_raices_reales_positivas(5, 110, -70, 2, 3):.2f}")

print("\nMODELO 3: SOLICITUDES (ESTABLE)")
print("-" * 50)
print(f"  Ecuacion: y'' + 7y' + 10y = 0")
print(f"  Raices caracteristicas: m1 = -2, m2 = -5")
print(f"  Tipo: Sobreamortiguado (raices reales negativas)")
print(f"  Estabilidad: ESTABLE")
print(f"  Solucion: y(x) = 195e^(-2x) - 75e^(-5x)")
print(f"  y(5) = {modelo_segundo_orden_raices_reales_negativas(5, 195, -75, -2, -5):.2f}")

print("\nMODELO 4: RECUPERACION DE SERVIDOR (ESTABLE)")
print("-" * 50)
print(f"  Ecuacion: y'' + 6y' + 9y = 0")
print(f"  Raices caracteristicas: m1 = m2 = -3 (repetidas)")
print(f"  Tipo: Criticamente amortiguado")
print(f"  Estabilidad: ESTABLE")
print(f"  Solucion: y(x) = (70 + 218x)e^(-3x)")
print(f"  y(5) = {modelo_segundo_orden_raices_repetidas(5, 70, 218, -3):.2f}")

print("\nMODELO 5: BALANCEADOR DE CARGA (ESTABLE)")
print("-" * 50)
print(f"  Ecuacion: 4y'' + 12y' + 9y = 0")
print(f"  Raices caracteristicas: m1 = m2 = -1.5 (repetidas)")
print(f"  Tipo: Criticamente amortiguado")
print(f"  Estabilidad: ESTABLE")
print(f"  Solucion: y(x) = (50 + 70x)e^(-1.5x)")
print(f"  y(5) = {modelo_segundo_orden_raices_repetidas(5, 50, 70, -1.5):.2f}")

print("\nMODELO 6: TRAFICO DE RED (INESTABLE)")
print("-" * 50)
print(f"  Ecuacion: y'' - 2y' + 5y = 15e^x")
print(f"  Raices caracteristicas: m = 1 +/- 2i")
print(f"  Tipo: Subamortiguado (parte real positiva)")
print(f"  Estabilidad: INESTABLE")
print(f"  Solucion: y(x) = e^x(10cos(2x) + 5sin(2x) + 3.75)")
print(f"  y(5) = {modelo_segundo_orden_raices_complejas(5, 10, 5, 1, 2, 3.75):.2f}")

print("\n" + "=" * 70)
print("CONCLUSIONES")
print("=" * 70)
print("""
1. El modelo de enfriamiento predice que el procesador tarda ~52 minutos
   en alcanzar 40C para reinicio seguro.

2. El modelo de CPU (inestable) representa una fuga de recursos que
   debe ser detectada y prevenida en sistemas de produccion.

3. Los modelos de solicitudes, recuperacion y balanceador son ESTABLES
   y representan escenarios operativos normales.

4. El modelo de trafico de red es INESTABLE debido a congestion ciclica,
   requiere sistemas de control y regulacion de trafico.
""")
