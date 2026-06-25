import csv, re

def leer_txt(ruta):
    # Lee un archivo .txt delimitado por comas, ignorando vacíos y limpiando espacios
    with open(ruta, 'r', encoding='utf-8-sig') as f:
        return [list(map(str.strip, r)) for r in csv.reader(f) if any(r)]

def main():
    # 1. Cargar tabla LR desde .txt (Maneja columnas sin nombre para los GOTO)
    filas_tabla = leer_txt('tabla_lr.txt')
    headers = [h if h else f"GOTO_{i}" for i, h in enumerate(filas_tabla[0])]
    
    tabla = {}
    for r in filas_tabla[1:]:
        if not re.fullmatch(r'-?\d+', r[0]): continue
        # Crea diccionario por estado y filtra celdas vacías
        tabla[int(r[0])] = {headers[i]: r[i] for i in range(1, len(r)) if i < len(r) and r[i]}

    # 2. Cargar reglas desde .txt (Condensado en una sola línea)
    reglas = {int(r[0]): {'A': r[1], 'B': r[2], 'len': int(r[3])} for r in leer_txt('reglas.txt')[1:]}

    # 3. Cargar tokens de entrada desde .txt (Soporta comas o espacios)
    with open('input.txt', 'r', encoding='utf-8-sig') as f:
        tokens = [t.strip() for t in f.read().replace(',', ' ').split() if t.strip()]
    if not tokens or tokens[-1] != '$': tokens.append('$')

    # Inicialización del algoritmo
    pila, ae, paso, rows = [0], 0, 1, []

    # 4. Bucle principal LR
    while True:
        s, a = int(pila[-1]), tokens[ae]
        accion = tabla.get(s, {}).get(a, 'error')
        if not accion or accion.lower() == 'nan': accion = 'error'
        
        s_prime = A_var = A_B = len_B = '-'
        
        # Función anidada para guardar historial
        def registrar():
            rows.append([paso, " ".join(map(str, pila)), " ".join(tokens[ae:]), accion, ae, s, a, s_prime, A_var, A_B, len_B])

        if accion.lower().startswith('d'): # Desplazar
            s_prime = int(re.sub(r'\D', '', accion))
            registrar()
            pila.extend([a, s_prime])
            ae += 1

        elif accion.lower().startswith('r'): # Reducir
            r_id = int(re.sub(r'\D', '', accion))
            regla = reglas[r_id]
            A_var, len_B, A_B = regla['A'], regla['len'], f"{regla['A']} -> {regla['B']}"
            
            s_prime = int(pila[-2 * len_B - 1]) if len_B > 0 else int(pila[-1])
            registrar()
            
            if len_B > 0: del pila[-2 * len_B:] # Reducción
            
            goto = tabla.get(int(pila[-1]), {}).get(A_var, '')
            pila.extend([A_var, int(float(goto))])

        elif accion.lower().startswith('acep'): # Aceptar
            registrar()
            print(">> Análisis sintáctico completado con éxito.")
            break
            
        else: # Error
            registrar()
            print(f">> Error en PASO {paso}: Sin acción para Estado={s}, Símbolo='{a}'.")
            break
        
        paso += 1

    # 5. Formatear y escribir salida de manera tabulada
    out_h = ["Num", "Pila", "Entrada", "Accion", "ae", "S", "a", "s'", "A", "A->B", "|B|"]
    widths = [max(len(str(item)) for item in col) for col in zip(*([out_h] + rows))]
    
    with open('salida_trazado.txt', 'w', encoding='utf-8') as f:
        f.write(" | ".join(str(h).ljust(w) for h, w in zip(out_h, widths)) + "\n")
        f.write("-" * (sum(widths) + 3 * (len(out_h) - 1)) + "\n")
        for r in rows:
            f.write(" | ".join(str(item).ljust(w) for item, w in zip(r, widths)) + "\n")

if __name__ == '__main__':
    main()