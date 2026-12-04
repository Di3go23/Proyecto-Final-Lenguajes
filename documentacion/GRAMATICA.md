# UTP Trail: gramática

Material para la sección 6.4.2 del informe técnico (gramática libre de contexto, precedencia y
asociatividad). Fuente: `codigo/parser.py` (P2).

La gramática es LALR(1) y PLY la construye **sin conflictos**: 87 estados, 0 conflictos
shift/reduce y 0 reduce/reduce. Se puede comprobar con:

```
cd codigo
python3 parser.py --tabla
```

## 1. Gramática en EBNF

Notación: `{ x }` = cero o más veces, `[ x ]` = opcional, `|` = alternativa.
Los terminales van en MAYÚSCULAS y son los tokens de `lexer.py`.

```
programa      = { sentencia } ;

sentencia     = comando PUNTOYCOMA
              | si
              | repetir
              | bloque ;

comando       = SET ID ASIGNAR expr
              | AVANZAR [ expr ]
              | DESCANSAR
              | COMER [ expr ]
              | COMPRAR [ expr ]
              | TRABAJAR [ expr ]
              | EVENTO [ ID ]
              | MOSTRAR [ expr ]
              | ESTADO ;

si            = IF expr THEN sentencia { sentencia }
                [ ELSE sentencia { sentencia } ]
                ENDIF ;

repetir       = REPEAT expr TIMES sentencia { sentencia } ENDREPEAT ;

bloque        = BEGIN sentencia { sentencia } END ;

expr          = expr ( OR | AND ) expr
              | expr ( IGUAL | DISTINTO | MAYOR | MENOR | MAYORIGUAL | MENORIGUAL ) expr
              | expr ( MAS | MENOS | POR | DIV ) expr
              | NOT expr
              | MENOS expr
              | LPAREN expr RPAREN
              | NUMERO | CADENA | TRUE | FALSE | ID ;
```

La regla `expr` es ambigua a propósito: la tabla de precedencia de la sección 2 decide el orden.
En `parser.py` las repeticiones `{ }` se escriben con recursión por la izquierda
(`sentencias : sentencias sentencia`) y los opcionales `[ ]` con una regla `vacio`.

**Recuperación de errores.** Además hay una regla que no forma parte del lenguaje:
`sentencia : error PUNTOYCOMA`. Cuando una instrucción está mal escrita, PLY reporta el error,
descarta tokens hasta el siguiente `;` y sigue, así que un programa puede mostrar varios errores.

## 2. Precedencia y asociatividad

De menor a mayor precedencia, tal como se declaran en `precedence` de PLY:

| Nivel | Operadores | Asociatividad | Ejemplo | Se lee como |
| --- | --- | --- | --- | --- |
| 1 (menor) | `OR` | `%left` | `a OR b OR c` | `(a OR b) OR c` |
| 2 | `AND` | `%left` | `a OR b AND c` | `a OR (b AND c)` |
| 3 | `NOT` | `%right` | `NOT a AND b` | `(NOT a) AND b` |
| 4 | `== != > < >= <=` | `%nonassoc` | `a < b < c` | error sintáctico |
| 5 | `+ -` | `%left` | `10 - 3 - 2` | `(10 - 3) - 2` |
| 6 | `* /` | `%left` | `2 + 3 * 4` | `2 + (3 * 4)` |
| 7 (mayor) | `-` unario (`UMENOS`) | `%right` | `-a * b` | `(-a) * b` |

Por qué así:

- **Aritmética:** se sigue la convención de las matemáticas, que es la que espera cualquier usuario.
- **`NOT` por debajo de las comparaciones:** `NOT km >= 30` se lee `NOT (km >= 30)`, que es lo que
  quiere decir quien lo escribe. Si `NOT` fuera más fuerte, se aplicaría solo a `km`, que es un número.
- **Comparaciones `%nonassoc`:** `1 < km < 30` compararía un booleano (`1 < km`) con un número.
  Es más claro rechazarlo en la sintaxis que dejarlo pasar a la semántica. Con paréntesis sí se permite:
  `(a <= b) == (c >= d)`.
- **`UMENOS`:** el `-` unario y el binario son el mismo token (`MENOS`). `UMENOS` es un nombre ficticio
  que se le asigna a la regla del unario con `%prec`, para que tenga la precedencia más alta.

**Evidencia:** si se quita la tabla de precedencia, PLY reporta **156 conflictos shift/reduce**.
Con la tabla quedan 0, y en `parser.out` aparecen 168 acciones descartadas por la precedencia
(líneas que empiezan con `!`). La prueba `test_sin_precedencia_hay_conflictos` lo comprueba.

## 3. El «else colgante»

En lenguajes donde el `IF` no tiene cierre (como C), `IF a THEN IF b THEN x ELSE y` es ambiguo:
el `ELSE` podría ser de cualquiera de los dos `IF`, y PLY reporta un conflicto shift/reduce.

En UTP Trail **no hay conflicto**, porque cada `IF` termina con `ENDIF`:

```
IF a THEN
  IF b THEN AVANZAR 1; ELSE COMER 1; ENDIF
ENDIF
```

Cuando el parser llega al `ELSE`, el único `IF` que sigue abierto es el interior, así que el `ELSE`
solo puede ser suyo. Lo comprueba la prueba `test_else_anidado_pertenece_al_if_interior`.

**Contraprueba:** en una copia de `parser.py` se quitó el `ENDIF` (`si : IF expr THEN sentencia [ELSE sentencia]`,
como en C) y PLY reportó `WARNING: 1 shift/reduce conflict`, en el `ELSE`. Al volver a poner `ENDIF`, el conflicto desaparece.

## 4. Decisiones que no son obvias

| Decisión | Por qué |
| --- | --- |
| Los argumentos de `AVANZAR`, `COMER`, `COMPRAR`, `TRABAJAR`, `MOSTRAR` y `EVENTO` son opcionales en la gramática | Así `AVANZAR;` llega a la semántica (P4), que da un mensaje claro: «falta el argumento». Un error sintáctico solo diría «no se esperaba ';'». |
| Las estructuras (`IF`, `REPEAT`, `BEGIN`) no llevan `;` al final | Ya terminan con su palabra de cierre; el `;` sería redundante. |
| Un bloque no puede estar vacío (`BEGIN END` es error) | Un bloque sin instrucciones casi siempre es un descuido. |
| Los paréntesis no crean un nodo en el AST | Solo sirven para agrupar; el árbol ya refleja el orden. |
| Cada nodo toma la línea y columna de un token concreto | El comando toma la de su palabra (`AVANZAR`); una operación, la de su operador. Así un error de tipos en `"hola" + 5` apunta al `+`. |

## 5. Mensajes de error

Formato: `[Error sintáctico] línea L, col C: mensaje`.

| Programa | Mensaje |
| --- | --- |
| `SET = 3;` | `[Error sintáctico] línea 1, col 5: no se esperaba '='` |
| `AVANZAR 5` y en la línea siguiente `DESCANSAR;` | `[Error sintáctico] línea 2, col 1: no se esperaba 'DESCANSAR' (¿falta un ';' al final de la instrucción anterior?)` |
| `BEGIN END` | `[Error sintáctico] línea 1, col 7: no se esperaba 'END' (¿falta un ';' antes, o el bloque está vacío?)` |
| `IF km > 5 THEN DESCANSAR;` sin `ENDIF` (una sola línea) | `[Error sintáctico] línea 1, col 26: el archivo terminó antes de tiempo (¿falta un ';', ENDIF, ENDREPEAT o END?)` |
| `IF 1 < km < 30 THEN ...` | `[Error sintáctico] línea 1, col 11: no se esperaba '<'` |

El programa `pruebas/parser/02_errores_sintacticos.dsl` tiene 4 errores y el parser los reporta todos
en una sola ejecución.
