# anguilla_streamlit.py
import streamlit as st
from decimal import Decimal, getcontext
from itertools import combinations

getcontext().prec = 80

# -------------------------
# Lógica numérica
# -------------------------
def suma_digitos(s: str) -> int:
    return sum(int(ch) for ch in s if ch.isdigit())

def simplificar_suma(n: int) -> int:
    while n >= 10:
        n = sum(int(ch) for ch in str(n))
    return n

def invertir_ultimos2(n: int) -> int:
    s = str(n % 100).zfill(2)
    return int(s[::-1])

def obtener_decimales_13(total: int, divisor: int) -> str:
    dtotal = Decimal(total)
    ddiv = Decimal(divisor)
    div = dtotal / ddiv
    s = format(div, 'f')
    if '.' in s:
        frac = s.split('.',1)[1]
    else:
        frac = ''
    return frac[:13]

def calcular_triple(total: int, suma_fecha: int, simplif_fecha: int, divisores=(1110,1220,1330)):
    out = []
    for d in divisores:
        frac13 = obtener_decimales_13(total, d)
        suma_dec = sum(int(ch) for ch in frac13 if ch.isdigit())
        directo = suma_dec
        extremo = directo + suma_fecha
        extra = directo + simplif_fecha
        out.append({
            'divisor': d,
            'directo': directo,
            'extremo': extremo,
            'extra': extra,
            'decimales': frac13
        })
    return out

def agrupar_y_clasificar_global(resultados_ter, resultados_pri):
    todos = []
    for r in resultados_ter + resultados_pri:
        todos.extend([r['directo'], r['extremo'], r['extra']])
    counts = {}
    reps = {}
    for n in todos:
        base = n % 100
        inv = invertir_ultimos2(base)
        key = tuple(sorted((base, inv)))
        counts[key] = counts.get(key, 0) + 1
        reps[key] = key
    fuerza_map = {}
    for key, cnt in counts.items():
        if cnt >= 3:
            f = "Muy fuerte"
        elif cnt == 2:
            f = "Semi fuerte"
        else:
            f = "Débil"
        fuerza_map[key] = f
    return counts, fuerza_map, reps

# -------------------------
# Streamlit App
# -------------------------
st.set_page_config(page_title="🎱 Calculadora Anguilla", layout="wide")

st.title("🎱 Calculadora Anguilla")
st.write("Calculadora Anguilla - TERCERAS y PRIMERAS, con fuerza global y combinaciones de palés")

# Fecha
fecha = st.text_input("Fecha (ej. 11/11/2025):", value="11/11/2025")
suma_fecha = suma_digitos(fecha)
simplif_fecha = simplificar_suma(suma_fecha)
st.write(f"Suma fecha = {suma_fecha}   (Simplificada = {simplif_fecha})")

# -------------------------
# Secciones
# -------------------------
def section_input(name):
    st.subheader(name.upper())
    col1, col2, col3, col4 = st.columns(4)
    with col1: n1 = st.number_input(f"{name} 1", min_value=0, max_value=99, value=0, step=1)
    with col2: n2 = st.number_input(f"{name} 2", min_value=0, max_value=99, value=0, step=1)
    with col3: n3 = st.number_input(f"{name} 3", min_value=0, max_value=99, value=0, step=1)
    with col4: n4 = st.number_input(f"{name} 4", min_value=0, max_value=99, value=0, step=1)
    return [n1, n2, n3, n4]

nums_ter = section_input("TERCERAS")
nums_pri = section_input("PRIMERAS")

# -------------------------
# Cálculo
# -------------------------
total_ter = sum(nums_ter)
total_pri = sum(nums_pri)

res_ter = calcular_triple(total_ter, suma_fecha, simplif_fecha)
res_pri = calcular_triple(total_pri, suma_fecha, simplif_fecha)

counts, fuerza_map, reps = agrupar_y_clasificar_global(res_ter, res_pri)

# -------------------------
# Mostrar resultados
# -------------------------
st.subheader("Resultados TERCERAS")
for r in res_ter:
    st.write(f"Div: {r['divisor']} | Directo: {r['directo']:02d} | Extremo: {r['extremo']:02d} | Extra: {r['extra']:02d} | Decimales: {r['decimales']}")

st.subheader("Resultados PRIMERAS")
for r in res_pri:
    st.write(f"Div: {r['divisor']} | Directo: {r['directo']:02d} | Extremo: {r['extremo']:02d} | Extra: {r['extra']:02d} | Decimales: {r['decimales']}")

# -------------------------
# Fuerza global
# -------------------------
st.subheader("Fuerza Global")
order = ["Muy fuerte","Semi fuerte","Débil"]
for o in order:
    items = [f"{a:02d}/{b:02d} (x{counts[(a,b)]})" for (a,b), f in sorted(fuerza_map.items()) if f==o]
    prefix = "🔴" if o=="Muy fuerte" else ("🟠" if o=="Semi fuerte" else "🟢")
    st.write(f"{prefix} {o}: " + (", ".join(items) if items else "(ninguno)"))

# -------------------------
# Combinar Palés
# -------------------------
st.subheader("Combinar Palés")
seleccionadas = st.multiselect("Selecciona fuerzas a incluir:", ["Débil","Semi fuerte","Muy fuerte"], default=["Débil","Semi fuerte","Muy fuerte"])

# Build candidate numbers
nums_present = set()
for r in res_ter + res_pri:
    nums_present.update([r['directo'] % 100, r['extremo'] % 100, r['extra'] % 100])

# ensure inverse included
augmented = set(nums_present)
for n in list(nums_present):
    augmented.add(invertir_ultimos2(n))

candidates = []
for n in sorted(augmented):
    key = tuple(sorted((n, invertir_ultimos2(n))))
    if key in fuerza_map and fuerza_map[key] in seleccionadas:
        candidates.append(n)

if len(candidates) < 2:
    st.info("No hay suficientes números del tipo seleccionado para combinar.")
else:
    pares = list(combinations(candidates, 2))
    st.write("Combinaciones posibles:")
    for a,b in pares:
        st.write(f"{a:02d} - {b:02d}")
