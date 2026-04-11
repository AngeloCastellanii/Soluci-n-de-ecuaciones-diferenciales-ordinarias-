import pandas as pd
import numpy as np

# 1. Cargar el archivo CSV
nombre_archivo = 'telemetria_industrial_mcbo_31076151.csv'
df = pd.read_csv(nombre_archivo)

# Definir variables base
t = df['Tiempo_s'].values
h = t[1] - t[0]  # Paso de tiempo (0.5s)

def obtener_idx(tiempo):
    return int(tiempo / h)

# =========================================================
# VENTANA 1: DIFERENCIAS FINITAS EN EXTREMOS (TEMPERATURA)
# =========================================================
temp = df['Temp_C'].values
idx_0 = 0
idx_n = len(t) - 1

# Fórmulas de Diferenciación
prog_h = (temp[idx_0 + 1] - temp[idx_0]) / h
prog_h2 = (-temp[idx_0 + 2] + 4*temp[idx_0 + 1] - 3*temp[idx_0]) / (2*h)
reg_h = (temp[idx_n] - temp[idx_n - 1]) / h
reg_h2 = (3*temp[idx_n] - 4*temp[idx_n - 1] + temp[idx_n - 2]) / (2*h)

print("--- 1. DIFERENCIAS FINITAS EXTREMOS (Temp) ---")
print(f"Progresiva t=0, O(h):   {prog_h:.4f}")
print(f"Progresiva t=0, O(h2):  {prog_h2:.4f}")
print(f"Regresiva t=100, O(h):  {reg_h:.4f}")
print(f"Regresiva t=100, O(h2): {reg_h2:.4f}\n")

# =========================================================
# VENTANA 2: DIFERENCIAS CENTRALES (PRESIÓN)
# =========================================================
presion = df['Presion_bar'].values
i10, i40 = obtener_idx(10), obtener_idx(40)

def central_h2(y, i): return (y[i+1] - y[i-1]) / (2*h)
def central_h4(y, i): return (-y[i+2] + 8*y[i+1] - 8*y[i-1] + y[i-2]) / (12*h)

print("--- 2. DIFERENCIAS CENTRALES (Presión) ---")
print(f"Central t=10, O(h2): {central_h2(presion, i10):.4f}")
print(f"Central t=10, O(h4): {central_h4(presion, i10):.4f}")
print(f"Central t=40, O(h2): {central_h2(presion, i40):.4f}")
print(f"Central t=40, O(h4): {central_h4(presion, i40):.4f}\n")

# =========================================================
# VENTANA 3: TRAPECIOS (POTENCIA / ENERGÍA)
# =========================================================
potencia = df['Potencia_kW'].values

def regla_trapecio(y_segmento, paso):
    return (paso / 2) * (y_segmento[0] + 2 * np.sum(y_segmento[1:-1]) + y_segmento[-1])

# Segmentos de datos
y_0_20 = potencia[obtener_idx(0) : obtener_idx(20)+1]
y_40_80 = potencia[obtener_idx(40) : obtener_idx(80)+1]

print("--- 3. REGLA DE TRAPECIOS (Potencia) ---")
print(f"Paso h, Intervalo [0,20]:   {regla_trapecio(y_0_20, h):.4f}")
print(f"Paso h, Intervalo [40,80]:  {regla_trapecio(y_40_80, h):.4f}")
print(f"Paso 2h, Intervalo [0,20]:  {regla_trapecio(y_0_20[::2], 2*h):.4f}")
print(f"Paso 2h, Intervalo [40,80]: {regla_trapecio(y_40_80[::2], 2*h):.4f}\n")

# =========================================================
# VENTANA 4: SIMPSON (CAUDAL / VOLUMEN)
# =========================================================
caudal = df['Caudal_Ls'].values

def simpson_13(y, paso):
    return (paso / 3) * (y[0] + 4 * np.sum(y[1:-1:2]) + 2 * np.sum(y[2:-2:2]) + y[-1])

def simpson_38(y, paso):
    n = len(y) - 1
    suma = y[0] + y[-1]
    for j in range(1, n):
        suma += 2 * y[j] if j % 3 == 0 else 3 * y[j]
    return (3 * paso / 8) * suma

y_0_30 = caudal[obtener_idx(0) : obtener_idx(30)+1]
y_30_60 = caudal[obtener_idx(30) : obtener_idx(60)+1]

print("--- 4. REGLA DE SIMPSON (Caudal) ---")
print(f"Regla 1/3, Intervalo [0,30]:  {simpson_13(y_0_30, h):.4f}")
print(f"Regla 1/3, Intervalo [30,60]: {simpson_13(y_30_60, h):.4f}")
print(f"Regla 3/8, Intervalo [0,30]:  {simpson_38(y_0_30, h):.4f}")
print(f"Regla 3/8, Intervalo [30,60]: {simpson_38(y_30_60, h):.4f}")