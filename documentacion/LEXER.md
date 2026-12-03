# UTP Trail: especificación léxica

Material para la sección 6.4.1 del informe técnico (tokens, palabras reservadas,
operadores, literales y comentarios). Fuente: `codigo/lexer.py` (P1).

En total hay **40 tokens**: 23 palabras reservadas y 17 tokens de otro tipo.
Todos los nombres son los acordados en el README del equipo.

## 1. Palabras reservadas

Se escriben en **mayúsculas**. Todas se reconocen con la misma regla de identificador
(`[A-Za-z_][A-Za-z0-9_]*`) y después se buscan en el diccionario `reservadas`;
si la palabra está ahí, el token toma ese tipo. Las minúsculas (`set`, `endif`) son `ID`.

| Token | Descripción | Patrón | Ejemplo |
| --- | --- | --- | --- |
| `SET` | Declara o cambia una variable | `SET` | `SET porcion = 2;` |
| `AVANZAR` | Avanza kilómetros | `AVANZAR` | `AVANZAR 5;` |
| `DESCANSAR` | Recupera energía y pasa un día | `DESCANSAR` | `DESCANSAR;` |
| `COMER` | Consume comida y recupera salud | `COMER` | `COMER 2;` |
| `COMPRAR` | Compra comida con dinero | `COMPRAR` | `COMPRAR 3;` |
| `TRABAJAR` | Gana dinero gastando energía | `TRABAJAR` | `TRABAJAR 2;` |
| `EVENTO` | Dispara un evento del viaje | `EVENTO` | `EVENTO TRANQUE;` |
| `MOSTRAR` | Imprime un texto o una expresión | `MOSTRAR` | `MOSTRAR "Hola UTP";` |
| `ESTADO` | Imprime la línea de estado | `ESTADO` | `ESTADO;` |
| `IF` | Inicio de condicional | `IF` | `IF energia < 50 THEN` |
| `THEN` | Separa la condición del bloque | `THEN` | `IF x > 1 THEN` |
| `ELSE` | Rama alternativa | `ELSE` | `ELSE TRABAJAR 2;` |
| `ENDIF` | Cierre del condicional | `ENDIF` | `ENDIF` |
| `REPEAT` | Inicio de repetición | `REPEAT` | `REPEAT 3 TIMES` |
| `TIMES` | Separa el número de veces del cuerpo | `TIMES` | `REPEAT 3 TIMES` |
| `ENDREPEAT` | Cierre de la repetición | `ENDREPEAT` | `ENDREPEAT` |
| `BEGIN` | Inicio de bloque | `BEGIN` | `BEGIN COMER 1; END` |
| `END` | Cierre de bloque | `END` | `END` |
| `AND` | Conjunción lógica | `AND` | `x > 1 AND y < 5` |
| `OR` | Disyunción lógica | `OR` | `x > 1 OR y < 5` |
| `NOT` | Negación lógica | `NOT` | `NOT activo` |
| `TRUE` | Literal booleano verdadero | `TRUE` | `SET activo = TRUE;` |
| `FALSE` | Literal booleano falso | `FALSE` | `SET activo = FALSE;` |

**No son palabras reservadas** (llegan como `ID`):

- Nombres de eventos: `TRANQUE`, `LLUVIA`, `PARCIAL`. Un evento inexistente (`TERREMOTO`) es un error semántico, no léxico.
- Variables del juego: `salud`, `energia`, `dinero`, `comida`, `km`, `dia`.

## 2. Operadores

### Aritméticos

| Token | Descripción | Patrón (regex en PLY) | Ejemplo |
| --- | --- | --- | --- |
| `MAS` | Suma | `\+` | `5 + 3` |
| `MENOS` | Resta (y signo negativo, que interpreta el parser) | `-` | `10 - 2`, `-3` |
| `POR` | Multiplicación | `\*` | `(5 + 3) * 2` |
| `DIV` | División | `/` | `10 / 2` |

### Relacionales

| Token | Descripción | Patrón | Ejemplo |
| --- | --- | --- | --- |
| `IGUAL` | Igual a | `==` | `dia == 3` |
| `DISTINTO` | Distinto de | `!=` | `resultado != 15` |
| `MAYOR` | Mayor que | `>` | `km > 20` |
| `MENOR` | Menor que | `<` | `energia < 50` |
| `MAYORIGUAL` | Mayor o igual que | `>=` | `resultado >= 10` |
| `MENORIGUAL` | Menor o igual que | `<=` | `dinero <= 4` |

### Lógicos

Son palabras reservadas (ver la tabla 1): `AND`, `OR`, `NOT`.

### Asignación, agrupación y fin de instrucción

| Token | Descripción | Patrón | Ejemplo |
| --- | --- | --- | --- |
| `ASIGNAR` | Asignación | `=` | `SET x = 1;` |
| `LPAREN` | Paréntesis que abre | `\(` | `(5 + 3)` |
| `RPAREN` | Paréntesis que cierra | `\)` | `(5 + 3)` |
| `PUNTOYCOMA` | Fin de instrucción | `;` | `ESTADO;` |

**Operadores de dos caracteres.** En PLY las reglas escritas como cadena se ordenan de mayor a
menor longitud del patrón. Por eso `==`, `!=`, `>=` y `<=` se prueban antes que `=`, `>` y `<`,
y nunca se parten en dos tokens. El lexer toma siempre la coincidencia más larga:
`===` produce `IGUAL ASIGNAR` y `<>` produce `MENOR MAYOR` (el parser decide si eso es válido).
El `!` solo (sin `=`) no es un token: produce un error léxico.

## 3. Identificadores y literales

| Token | Descripción | Patrón | Ejemplo | Valor del token |
| --- | --- | --- | --- | --- |
| `ID` | Nombre de variable o de evento: letra o `_`, seguida de letras, dígitos o `_` | `[A-Za-z_][A-Za-z0-9_]*` | `porcion`, `dia2`, `TRANQUE` | El texto (`str`) |
| `NUMERO` | Entero sin signo | `\d+` | `0`, `5`, `30` | Un `int` (`"007"` → `7`) |
| `CADENA` | Texto entre comillas dobles, en una sola línea, puede ser vacío | `"[^"\n]*"` | `"Hola UTP"`, `""` | El texto **sin** las comillas |
| `TRUE` / `FALSE` | Literales booleanos | `TRUE`, `FALSE` | `SET activo = TRUE;` | `'TRUE'` / `'FALSE'` |

Reglas de los literales:

- No hay números negativos ni decimales en el lexer: `-3` es `MENOS NUMERO(3)`; `2.5` produce `NUMERO(2)`, un error léxico por `.` y `NUMERO(5)`.
- Las letras con tilde y la `ñ` no forman parte de los identificadores (`energía` da error en `í`); sí se permiten dentro de las cadenas.
- Las cadenas no tienen secuencias de escape: no pueden contener `"` ni saltos de línea.
- Un `ID` no empieza con dígito: `5km` produce `NUMERO(5) ID(km)`.

## 4. Elementos que se ignoran

| Elemento | Patrón | Ejemplo | Efecto |
| --- | --- | --- | --- |
| Comentario de línea con `#` | `\#[^\n]*` | `# Primer día` | Se descarta |
| Comentario de línea con `//` | `//[^\n]*` | `ESTADO; // fin` | Se descarta |
| Espacios, tabulaciones y `\r` | `t_ignore = ' \t\r'` | | Se descartan |
| Salto de línea | `\n+` | | Se descarta y suma 1 al número de línea por cada `\n` |

No hay comentarios de varias líneas. Dentro de una cadena, `#` y `//` son texto normal.
En el código, `#` va escapado (`\#`) porque PLY compila los patrones con `re.VERBOSE`, donde
un `#` sin escapar empieza un comentario de la expresión regular.

## 5. Errores léxicos

Formato (el mismo para los tres tipos de error del proyecto):

```
[Error léxico] línea L, col C: mensaje
```

| Caso | Ejemplo | Mensaje |
| --- | --- | --- |
| Carácter que no pertenece al lenguaje | `AVANZAR @ 5;` | `[Error léxico] línea 2, col 9: carácter no reconocido '@'` |
| Comilla sin cerrar antes del fin de línea | `MOSTRAR "hola` | `[Error léxico] línea 3, col 9: cadena sin cerrar (falta la comilla doble final)` |

Recuperación: con un carácter inválido, `t_error` reporta el error y llama a `lexer.skip(1)`
para seguir en el carácter siguiente. Con una cadena sin cerrar se reporta un solo error y se
descarta el resto de esa línea. En ambos casos el análisis continúa y se reportan todos los errores.

## 6. Orden de las reglas en PLY

1. Reglas definidas como **funciones**, en el orden en que aparecen en `lexer.py`:
   `t_COMENTARIO`, `t_CADENA`, `t_CADENA_SIN_CERRAR`, `t_NUMERO`, `t_ID`, `t_newline`.
2. Reglas definidas como **cadenas**, de mayor a menor longitud del patrón (operadores).

Por eso `//` se reconoce como comentario antes de que `/` pueda leerse como `DIV`.
