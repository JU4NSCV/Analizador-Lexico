# Analizador Sintáctico LR (Bottom-Up)

## Descripción General
Este proyecto implementa un algoritmo de análisis sintáctico ascendente (LR) completamente dinámico en Python. A diferencia de un analizador estático, este programa es agnóstico: no contiene datos "quemados" (hardcoded). Lee la gramática, la tabla de acciones/GOTO y la cadena de entrada desde archivos externos de texto delimitados por comas, lo que permite validar cualquier gramática compatible sin modificar una sola línea de código.

## Estructura de Archivos
* **`tabla_lr.txt`**: Contiene la tabla ACCIÓN y GOTO.
* **`reglas.txt`**: Define las producciones de la gramática y la longitud del lado derecho ($|B|$).
* **`input.txt`**: La cadena de tokens a evaluar, finalizada con el símbolo `$`.
* **`salida_trazado.txt`**: Archivo autogenerado que muestra el log tabular y paso a paso del autómata.

---

## Flujo del Programa (Paso a Paso)

### 1. Lectura y Extracción de Datos
El programa inicia extrayendo los datos mediante una función utilitaria que limpia espacios e ignora líneas vacías.

```python
def leer_txt(ruta):
    with open(ruta, 'r', encoding='utf-8-sig') as f:
        return [[c.strip() for c in linea.split(',')] for linea in f if linea.strip()]
```

> [!NOTE]
> Se utiliza `utf-8-sig` para eliminar el carácter invisible BOM (Byte Order Mark) que algunos editores agregan al inicio del archivo, evitando errores de lectura en la primera celda (`ESTADO`).

### 2. Inicialización de Estructuras
Antes de entrar al ciclo, se preparan las estructuras de datos que controlan el autómata:

```python
pila = [0]       # La pila siempre inicia con el estado inicial 0
ae = 0           # Puntero de entrada (apunta al token actual)
paso = 1         # Contador para la tabla de salida
rows = []        # Lista para guardar el historial del trazado
```

### 3. El Ciclo Repetitivo (El Autómata)
El núcleo del programa es un bucle `while True` que evalúa constantemente el estado en la cima de la pila ($s$) y el token de entrada apuntado por `ae` ($a$).

#### A. Desplazamiento (Shift - `d`)
Si la tabla indica un desplazamiento (ej. `d5`), el analizador empuja el token actual a la pila, seguido del nuevo estado, y avanza el puntero de entrada.

```python
if accion.lower().startswith('d'):
    s_prime = int(re.sub(r'\D', '', accion)) # Extrae el número (ej. de 'd5' saca 5)
    registrar() # Guarda la línea para el .txt
    pila.extend([a, s_prime]) # Mete el símbolo y el estado a la pila
    ae += 1 # Avanza al siguiente token
```

#### B. Reducción (Reduce - `r`) y GOTO
Si la tabla indica una reducción (ej. `r2`), el algoritmo aplica una producción gramatical ($A \rightarrow B$).

1. **Desapilar**: Saca $2 \times |B|$ elementos de la pila (porque cada símbolo introducido fue acompañado de un estado).
2. **Buscar GOTO**: Revisa qué estado quedó en la nueva cima ($s'$) e inserta el No Terminal ($A$) junto con el estado indicado en la intersección `tabla[s'][A]`.

```python
elif accion.lower().startswith('r'):
    r_id = int(re.sub(r'\D', '', accion))
    regla = reglas[r_id]
    A_var, len_B = regla['A'], regla['len']
    
    # ... (registro en el historial) ...
    
    if len_B > 0: 
        del pila[-2 * len_B:] # Saca 2*|B| elementos de la cima
    
    # Evalúa el estado resultante y aplica el GOTO
    goto = tabla.get(int(pila[-1]), {}).get(A_var, '')
    pila.extend([A_var, int(float(goto)) if goto else 0])
```

#### C. Aceptación o Error
El ciclo termina cuando la acción en la tabla es `acep` (análisis exitoso) o cuando el cruce `tabla[s][a]` está vacío (error sintáctico, la cadena no pertenece al lenguaje).

---

## Puntos Clave para la Defensa
Cuando presentes el funcionamiento de este código ante el Ingeniero, te sugiero enfocar la defensa en la robustez arquitectónica de la solución. Estos son los argumentos centrales:

1. **Independencia de Datos (Cero Hardcoding)**
   El código no está amarrado a los tokens `id`, `+` o `*`. Al separar la lógica de negocio (el autómata en Python) de las reglas de negocio (los archivos `.txt`), el sistema es altamente escalable. Puedes demostrar esto abriendo el Antigravity IDE, cambiando rápidamente el `input.txt` a una gramática de paréntesis equilibrados, y ejecutando el script para mostrar cómo se adapta en tiempo real.

2. **Eficiencia en Memoria (Slicing)**
   En lugar de hacer un bucle `for` iterativo para hacer `pop()` elemento por elemento al reducir la pila, la implementación utiliza Slicing de Python (`del pila[-2 * len_B:]`). Esto realiza la eliminación en una sola operación a nivel de memoria (implementado en C internamente por Python).

3. **Tolerancia a Fallos de Formato**
   El algoritmo limpia los datos de entrada usando `.strip()` e ignora líneas vacías. Además, utiliza expresiones regulares (`re.sub(r'\D', '', accion)`) para extraer el número de la acción, por lo que si hay un error de tipeo en el archivo de texto (como escribir `d 5` con un espacio en lugar de `d5`), el analizador no colapsará y seguirá funcionando.