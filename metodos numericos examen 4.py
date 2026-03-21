import pandas as pd
import numpy as np
from scipy.interpolate import lagrange
from scipy.stats import linregress

# Cargar el dataset operativo
df = pd.read_csv('registros_industriales_zulia.csv')

print("="*40)
print(" PARTE 1: REGRESION POLINOMIAL (Grado 2)")
print("="*40)
# Variables de la parte 1
x1 = df['Hora_Dia']
y1 = df['Potencia_KW']

# Ajuste cuadratico: np.polyfit retorna los coeficientes en orden (a, b, c)
coeficientes = np.polyfit(x1, y1, 2)
a, b, c = coeficientes

# Evaluacion en h = 14.5
h_eval = 14.5
potencia_14_5 = a * (h_eval**2) + b * h_eval + c

print(f"Coeficiente a: {a:.4f}")
print(f"Coeficiente b: {b:.4f}")
print(f"Coeficiente c: {c:.4f}")
print(f"Potencia estimada en h=14.5: {potencia_14_5:.2f} KW\n")


print("="*40)
print(" PARTE 2: INTERPOLACION DE LAGRANGE")
print("="*40)
# Extraccion de nodos en indices exactos
indices = [50, 150, 250, 350, 450]
nodos_x = df.loc[indices, 'Distancia_Km'].values
nodos_y = df.loc[indices, 'Presion_PSI'].values

# Construccion del polinomio de Lagrange
polinomio_lagrange = lagrange(nodos_x, nodos_y)

# Evaluacion en los puntos solicitados
distancias_eval = [15.0, 25.0, 35.0, 45.0]
for dist in distancias_eval:
    presion_estimada = polinomio_lagrange(dist)
    print(f"Presion a {dist} Km: {presion_estimada:.2f} PSI")
print()


print("="*40)
print(" PARTE 3: REGRESION LINEAL SIMPLE (> 3000 Ciclos)")
print("="*40)
# Filtrar registros
df_critico = df[df['Ciclos_Operacion'] > 3000]

x3 = df_critico['Ciclos_Operacion']
y3 = df_critico['Vibracion_mm_s']

# Calculo de regresion y correlacion
resultado_reg = linregress(x3, y3)
m = resultado_reg.slope
b_intercept = resultado_reg.intercept
R = resultado_reg.rvalue

# Evaluacion en C = 6500
ciclos_eval = 6500
vibracion_6500 = m * ciclos_eval + b_intercept

print(f"Pendiente (m): {m:.4f}")
print(f"Intercepto (b): {b_intercept:.4f}")
print(f"Coef. de Correlacion (R): {R:.4f}")
print(f"Vibracion proyectada a 6500 ciclos: {vibracion_6500:.2f} mm/s")