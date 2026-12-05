# UTP Trail: código

Intérprete del DSL **UTP Trail**, hecho con PLY (Python Lex-Yacc).

| Requisito | Versión |
| --- | --- |
| Python | 3.10 o superior (probado con **Python 3.12.10** en Windows 11) |
| PLY | **3.11**, copia local en `ply/` (no hay que instalar nada) |

> Esta versión del README cubre el **lexer** (P1), el **parser** (P2) y el **AST con `main.py`** (P3).
> Las secciones de semántica e intérprete las completan sus responsables cuando integren su parte.

## Cómo se ejecuta

Desde la carpeta `codigo/`:

```
python3 main.py ../pruebas/validos/01_basico.dsl
python3 main.py ../pruebas/validos/01_basico.dsl --debug
./run ../pruebas/validos/01_basico.dsl
```

En Windows se usa `python` en lugar de `python3`, y `./run` funciona desde Git Bash.
Mientras `semantica.py` o `interprete.py` no existan, `main.py` avisa y se detiene en ese paso.

### Probar solo el lexer

```
python3 lexer.py ../pruebas/lexer/01_comandos_basicos.dsl
```

Muestra la tabla de tokens (tipo, valor, línea, columna y posición absoluta) y los errores léxicos.
Termina con código 0 si no hubo errores léxicos, 1 si los hubo y 2 si no se pudo leer el archivo.

```
TOKEN        VALOR                    LINEA  COL LEXPOS
-------------------------------------------------------
SET          'SET'                        1    1      0
ID           'porcion'                    1    5      4
ASIGNAR      '='                          1   13     12
NUMERO       2                            1   15     14
PUNTOYCOMA   ';'                          1   16     15
```

## El lexer (`lexer.py`)

El lexer lee el texto del programa y lo convierte en una secuencia de tokens.
Solo clasifica: no revisa el orden de las instrucciones (eso lo hace el parser)
ni si los valores tienen sentido (eso lo hace la semántica).

- **Palabras reservadas:** se reconocen con una sola regla `t_ID` y el diccionario `reservadas`.
  Así `ENDIF` nunca se parte en `END` + `IF`, y `SETX` o `endif` quedan como `ID`.
- **Eventos y variables del juego** (`TRANQUE`, `LLUVIA`, `PARCIAL`, `salud`, `energia`, …)
  llegan como `ID`. La semántica decide si son válidos.
- **Operadores de dos caracteres** (`==`, `!=`, `>=`, `<=`): son reglas de cadena, y PLY las
  ordena de mayor a menor longitud, así que se prueban antes que `=`, `>` y `<`.
- **Números:** enteros sin signo; el valor del token es un `int`. `-3` llega como `MENOS NUMERO`.
- **Cadenas:** entre comillas dobles, en una sola línea; el valor del token es el texto sin comillas.
- **Comentarios:** `#` y `//` hasta el fin de la línea; no generan tokens.
- **Espacios, tabulaciones y `\r`:** se ignoran. Cada `\n` suma 1 al número de línea.
- **Columnas:** empiezan en 1 y se calculan con `columna(texto, lexpos)`. Una tabulación cuenta como 1 columna.
- **Errores léxicos:** se imprimen con el formato del equipo y el análisis sigue:
  ```
  [Error léxico] línea 2, col 9: carácter no reconocido '@'
  [Error léxico] línea 3, col 9: cadena sin cerrar (falta la comilla doble final)
  ```

La tabla completa de tokens, con patrones y ejemplos, está en
[`../documentacion/LEXER.md`](../documentacion/LEXER.md).

## Cómo usar el lexer desde `parser.py`

```python
import ply.yacc as yacc
from lexer import tokens, construir_lexer, columna_token   # PLY necesita "tokens"

# ... reglas p_ y precedence ...

def p_error(tok):
    if tok is None:
        print("[Error sintáctico] fin de archivo inesperado")
        return
    # yacc agrega tok.lexer al token de error, así que columna_token funciona aquí
    print(f"[Error sintáctico] línea {tok.lineno}, col {columna_token(tok)}: "
          f"token inesperado '{tok.value}'")

parser = yacc.yacc()

lexer = construir_lexer()            # un lexer nuevo por archivo: empieza en la línea 1
arbol = parser.parse(texto, lexer=lexer)
if lexer.errores:                    # lista con los errores léxicos encontrados
    ...
```

Lo que ofrece `lexer.py`:

| Nombre | Qué es |
| --- | --- |
| `tokens` | Lista de los 40 nombres de tokens acordados por el equipo |
| `reservadas` | Diccionario palabra → tipo de token |
| `construir_lexer()` | Crea un lexer nuevo con `lexer.errores = []` |
| `lexer` | Un lexer ya construido, por si se prefiere `from lexer import lexer` |
| `columna(texto, lexpos)` | Columna (desde 1) de una posición absoluta |
| `columna_token(tok, lexer=None)` | Columna de un token. Para los tokens de operadores fuera de `p_error`, pasar el lexer |
| `tokenizar(texto)` | Devuelve `(lista_de_tokens, lista_de_errores)` |
| `imprimir_tokens(texto)` | Imprime la tabla de tokens (para el `--debug` de `main.py`) y devuelve los errores |

Cada token conserva los atributos de PLY: `type`, `value`, `lineno` y `lexpos`.
Dentro de una regla `p_`, la línea de un token (terminal) es `p.lineno(i)` y su posición `p.lexpos(i)`;
la columna se obtiene con `columna(p.lexer.lexdata, p.lexpos(i))`.

## Pruebas del lexer

Los programas de prueba del lexer están en `../pruebas/lexer/`, separados de los programas
válidos e inválidos de `pruebas/validos` y `pruebas/invalidos`.
Las pruebas automáticas usan solo `unittest` (biblioteca estándar):

```
cd codigo
python3 -m unittest test_lexer -v
```

Comprueban los nombres oficiales de los tokens, los 6 programas obligatorios (tipo, valor,
línea y columna de cada token), los casos límite (cadenas vacías, operadores consecutivos,
líneas en blanco, saltos de línea de Windows, varios errores en un programa) y la interfaz
que usa el parser.

## El parser (`parser.py`)

El parser recibe los tokens del lexer, revisa que estén en un orden válido y construye el AST
con los nodos de `ast_nodos.py`. No revisa el significado (variables, tipos, límites): eso es de la semántica.

```
python3 parser.py ../pruebas/parser/01_valido_completo.dsl     # muestra el árbol
python3 parser.py ../pruebas/parser/02_errores_sintacticos.dsl # muestra los 4 errores
python3 parser.py --tabla                                      # escribe parser.out y cuenta conflictos
python3 -m unittest test_parser -v                             # pruebas automáticas
```

- **Gramática LALR(1) sin conflictos:** 87 estados, 0 shift/reduce, 0 reduce/reduce.
- **Precedencia** (de menor a mayor): `OR` < `AND` < `NOT` < comparaciones (`%nonassoc`) < `+ -` < `* /` < `-` unario.
- **Else colgante:** no hay conflicto, porque cada `IF` se cierra con `ENDIF`.
- **Argumentos opcionales:** `AVANZAR;` es válido para el parser y deja `argumento = None`; la semántica reporta que falta.
- **Errores:** `[Error sintáctico] línea L, col C: no se esperaba 'X'`, con una pista cuando probablemente falta un `;`.
  El parser se recupera en el siguiente `;` y reporta varios errores por ejecución.

La gramática en EBNF y la justificación de cada decisión están en
[`../documentacion/GRAMATICA.md`](../documentacion/GRAMATICA.md).

### Cómo usar el parser desde `main.py`

```python
from parser import analizar

arbol, errores_lexicos, errores_sintacticos = analizar(texto)
if errores_lexicos or errores_sintacticos:
    ...   # ya se imprimieron; no pasar a la semántica
else:
    ...   # arbol es un nodo Programa: primera pasada (semántica), segunda (simulación)
```

`analizar()` crea un lexer nuevo en cada llamada y **siempre** devuelve un `Programa`
(vacío si el error no permitió recuperar nada).

## El AST y `main.py`

`main.py` une todas las fases: lexer y parser → árbol (`Programa`) → **primera pasada**, la semántica →
**segunda pasada**, la simulación, solo si la semántica no encontró errores. Las dos pasadas reciben el
mismo árbol. Con `--debug` muestra la tabla de tokens, el árbol indentado y el resultado de la semántica.

```
python3 main.py ../pruebas/ast/01_ejemplo_readme.dsl --debug
python3 -m unittest test_main -v
```

Códigos de salida: 0 sin errores, 1 con errores (léxicos, sintácticos o semánticos), 2 si no se pudo leer el archivo.

**Lo que `main.py` espera de los otros módulos:**

| Módulo | Función | Qué hace |
| --- | --- | --- |
| `semantica.py` (P4) | `analizar(arbol)` | Devuelve la lista de mensajes `[Error semántico] línea L, col C: …`, vacía si no hay errores. No imprime. |
| `interprete.py` (P5) | `ejecutar(arbol)` | Imprime la simulación de la partida. |

Los nodos del árbol, sus campos y la impresión `formatear_ast` están en `ast_nodos.py`;
la explicación completa, en [`../documentacion/AST.md`](../documentacion/AST.md).

## Archivos

| Archivo | Responsable | Contenido |
| --- | --- | --- |
| `lexer.py` | P1 | Analizador léxico |
| `test_lexer.py` | P1 | Pruebas automáticas del lexer |
| `run` | P1 | Script ejecutable |
| `ply/` | P1 | PLY 3.11 sin modificar, tomado del wheel oficial de PyPI (`ply-3.11-py2.py3-none-any.whl`) |
| `.gitattributes` | P1 | Mantiene `run` con saltos de línea LF para que bash lo pueda ejecutar |
| `parser.py` | P2 | Gramática, precedencia, construcción del AST y recuperación de errores |
| `test_parser.py` | P2 | Pruebas automáticas del parser |
| `ast_nodos.py` | P3 | Nodos del AST y `formatear_ast` para `--debug` |
| `main.py` | P3 | Punto de entrada: une las fases y hace las dos pasadas |
| `test_main.py` | P3 | Pruebas de la impresión del AST y de `main.py` |
| `semantica.py` | P4 | Validaciones semánticas |
| `interprete.py` | P5 | Simulación |
