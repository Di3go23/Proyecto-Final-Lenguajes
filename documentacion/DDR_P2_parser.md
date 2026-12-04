# Bitácora DDR: entradas de P2 (parser)

Borradores para copiar en `bitacora_ddr.docx`. Están basados en lo que pasó realmente
en la sesión de trabajo con IA del **3 de diciembre de 2026**.

- Todos los campos los redactó la IA con lo que pasó en la sesión. Las alternativas, cifras y pruebas
  citadas se pueden repetir. Antes de pasarlos al Word, P2 los lee y ajusta lo que no refleje su criterio,
  porque en la defensa tiene que poder explicar cada uno.
- Los ID son provisionales (`P2-xx`): cambiarlos por el correlativo general del equipo.
- Las pruebas citadas se ejecutan con `python3 -m unittest test_parser -v` en `codigo/`.
- La entrada P2-06 es un caso donde **la IA se equivocó**. El enunciado pide al menos dos en todo el equipo.

**Datos comunes del uso de IA**

| Campo | Valor |
| --- | --- |
| Herramienta | Claude Code (app de escritorio de Claude, pestaña Code) |
| Modelo | Claude Opus 5.5 (`claude-opus-5-5`) |
| Prompt | «Ya el lexer está en el repo, haz la P2». El contexto previo de la conversación incluía el enunciado, el README del equipo (tokens y nodos acordados) y el reparto de roles. |

---

## P2-01 · Precedencia con una regla ambigua y la tabla `precedence`

| Campo | Contenido |
| --- | --- |
| ID y fecha | P2-01 · 3 dic 2026 |
| Decisión | Escribir todas las operaciones binarias en una sola regla `expr : expr OP expr` y resolver la ambigüedad con la tabla `precedence` de PLY: `OR < AND < NOT < comparaciones < + - < * / < UMENOS`. |
| Alternativas consideradas | 1. Gramática estratificada sin ambigüedad (`expr`, `termino`, `factor`, un no terminal por nivel), sin tabla `precedence`. 2. Regla ambigua + `precedence` (elegida). |
| Uso de IA | La IA propuso la alternativa 2 y el orden de los niveles. |
| Criterio de decisión | Con 7 niveles, la alternativa 1 necesita 7 no terminales y muchas reglas de paso; la tabla deja la precedencia en un solo lugar, fácil de leer y de defender. Además, es la forma que muestra la documentación de PLY y el enunciado pide declarar la precedencia «tal como se declara en PLY». |
| Verificación | Sin la tabla, PLY reporta 156 conflictos shift/reduce; con la tabla, 0 (`python3 parser.py --tabla`). Pruebas: `2 + 3 * 4` → `2 + (3 * 4)`; `10 - 3 - 2` → `(10 - 3) - 2`; `-a * b` → `(-a) * b` (`TestPrecedencia`). |
| Revisión | La IA acertó: la precedencia elegida coincide con la convención matemática y todas las pruebas de `TestPrecedencia` pasan. P2 aceptó la propuesta sin cambios. |

## P2-02 · `NOT` por debajo de las comparaciones y comparaciones `%nonassoc`

| Campo | Contenido |
| --- | --- |
| ID y fecha | P2-02 · 3 dic 2026 |
| Decisión | `NOT` tiene menos precedencia que las comparaciones, y las comparaciones son `%nonassoc`. |
| Alternativas consideradas | 1. `NOT` con la precedencia más alta, como el menos unario. 2. `NOT` entre `AND` y las comparaciones (elegida). Para las comparaciones: `%left` (permite `a < b < c`) o `%nonassoc` (elegida, lo rechaza). |
| Uso de IA | Propuesta de la IA, con la justificación de que `NOT km >= 30` debe leerse `NOT (km >= 30)`. |
| Criterio de decisión | Con la alternativa 1, `NOT km >= 30` aplicaría `NOT` a un número. `a < b < c` compararía un booleano con un número, así que es mejor rechazarlo en la sintaxis. Con paréntesis la comparación sigue siendo posible, así que no se pierde expresividad. |
| Verificación | `NOT x != y` → `NOT (x != y)`; `NOT a AND b` → `(NOT a) AND b`; `1 < km < 30` da error en la columna del segundo `<`; `(a <= b) == (c >= d)` es válido (pruebas `test_not`, `test_comparaciones_encadenadas_son_error`, `test_comparaciones_con_parentesis_si`). |
| Revisión | La IA acertó y P2 aceptó la propuesta sin cambios. Queda para la semántica (P4) revisar que una comparación como `"hola" < 5` tenga tipos compatibles: la sintaxis solo garantiza que no se encadenen. |

## P2-03 · El «else colgante» no genera conflicto gracias a `ENDIF`

| Campo | Contenido |
| --- | --- |
| ID y fecha | P2-03 · 3 dic 2026 |
| Decisión | Mantener `ENDIF` obligatorio. No hace falta `%nonassoc` ni reescribir reglas para el `ELSE`. |
| Alternativas consideradas | 1. `IF` sin cierre, como en C, resolviendo el conflicto shift/reduce con precedencia (el `ELSE` se une al `IF` más cercano). 2. `IF … ENDIF` con cierre obligatorio (elegida; ya estaba en el README del equipo). |
| Uso de IA | La IA señaló que, con `ENDIF`, el conflicto del ejercicio 2 de calibración no aparece en esta gramática. |
| Criterio de decisión | Con un cierre obligatorio, el lenguaje no es ambiguo y el programa se lee mejor: cada bloque tiene un cierre visible. Además, el `ENDIF` permite varias instrucciones en cada rama sin tener que usar `BEGIN … END`. |
| Verificación | `python3 parser.py --tabla` reporta 0 conflictos. En `IF a THEN IF b THEN AVANZAR 1; ELSE COMER 1; ENDIF ENDIF` el `ELSE` queda en el `IF` interior (`test_else_anidado_pertenece_al_if_interior`). Contraprueba: en una copia de `parser.py` se cambiaron las reglas a `si : IF expr THEN sentencia [ELSE sentencia]` (sin `ENDIF`, como en C) y PLY reportó `WARNING: 1 shift/reduce conflict` (`shift/reduce conflict for ELSE ... resolved as shift`). Es exactamente el conflicto del else colgante, y desaparece al volver a poner `ENDIF`. |
| Revisión | La IA acertó. La contraprueba confirma que el `ENDIF` es lo que elimina el conflicto, y sirve para mostrarlo en la defensa. P2 aceptó la decisión sin cambios. |

## P2-04 · Recuperación de errores con `sentencia : error PUNTOYCOMA`

| Campo | Contenido |
| --- | --- |
| ID y fecha | P2-04 · 3 dic 2026 |
| Decisión | Agregar la regla `sentencia : error PUNTOYCOMA`. `p_error` imprime el mensaje con línea y columna, y PLY descarta tokens hasta el siguiente `;`. `analizar()` siempre devuelve un `Programa`, aunque el error llegue al final del archivo. |
| Alternativas consideradas | 1. Detener el análisis en el primer error. 2. Recuperarse en cada `;` (elegida). 3. Recuperarse también en `ENDIF`, `ENDREPEAT` y `END`. |
| Uso de IA | La IA propuso la alternativa 2 y las pistas de los mensajes («¿falta un ';'…?»). |
| Criterio de decisión | El enunciado exige reportar varios errores por ejecución. El `;` está al final de casi todas las instrucciones, así que es el punto de sincronización más simple. La alternativa 3 agrega reglas y no mejora los mensajes de los programas de prueba. |
| Verificación | `pruebas/parser/02_errores_sintacticos.dsl` tiene 4 errores y se reportan los 4 en una ejecución. Un error dentro de un `IF` no rompe el `IF` (`test_error_dentro_de_un_bloque`). |
| Revisión | Limitación conocida: PLY no reporta un segundo error hasta haber desplazado 3 tokens correctos después del primero, así que dos errores en instrucciones seguidas se muestran como uno. Se comprobó: con `SET = 1;` y `SET = 2;` en líneas seguidas solo sale el error de la línea 1; si hay una instrucción correcta entre ellas, salen los dos. Se acepta porque es un comportamiento de PLY y el enunciado solo pide una «recuperación básica». La IA acertó en la estrategia; P2 la aceptó sin cambios. |

## P2-05 · Argumentos opcionales en la gramática (la semántica exige el argumento)

| Campo | Contenido |
| --- | --- |
| ID y fecha | P2-05 · 3 dic 2026 |
| Decisión | `AVANZAR`, `COMER`, `COMPRAR`, `TRABAJAR`, `MOSTRAR` y `EVENTO` aceptan el argumento como opcional (`argumento : expr \| vacio`). El nodo queda con `argumento = None` y la semántica (P4) reporta el error. |
| Alternativas consideradas | 1. Argumento obligatorio en la gramática: `AVANZAR;` sería un error sintáctico. 2. Opcional en la gramática y obligatorio en la semántica (elegida). |
| Uso de IA | Lo propuso la IA, para cumplir la validación 3 del README («argumento obligatorio» como error semántico). |
| Criterio de decisión | El mensaje semántico puede decir exactamente qué falta («AVANZAR necesita la cantidad de km»); el sintáctico solo diría «no se esperaba ';'». No agrega conflictos. La condición es que P4 implemente esa validación en `semantica.py`: si no lo hace, `AVANZAR;` pasaría sin ningún error. |
| Verificación | `AVANZAR;`, `COMER;`, `EVENTO;` y `MOSTRAR;` se aceptan sin errores sintácticos y dejan `None` (`test_argumento_omitido_lo_decide_la_semantica`). |
| Revisión | La IA acertó y P2 aceptó la propuesta. Acción pendiente: avisar a P4 de que estos nodos pueden llegar con `argumento = None` (o `nombre = None` en `Evento`). |

## P2-06 · La IA midió mal los conflictos (la IA se equivocó)

| Campo | Contenido |
| --- | --- |
| ID y fecha | P2-06 · 3 dic 2026 |
| Decisión | Construir el parser siempre con `debug=True` (descartando el detalle con `NullLogger`), para que PLY reporte los conflictos en la consola. |
| Alternativas consideradas | 1. `debug=False`, lo que tenía la primera versión de la IA. 2. `debug=True` con un registro que oculta los mensajes informativos (elegida). |
| Uso de IA | Para demostrar que la tabla de precedencia era necesaria, la IA construyó el parser sin la tabla y con `debug=False`, y concluyó «sin conflictos» tanto con la tabla como sin ella. |
| Cómo se detectó el error | El resultado contradecía la teoría: una regla `expr : expr MAS expr` sin precedencia tiene que ser ambigua. Al revisar `ply/yacc.py` se vio que PLY 3.11 solo cuenta y reporta los conflictos dentro de `if debug:`. Con `debug=True` aparecieron los 156 conflictos. |
| Verificación | Las pruebas `test_gramatica_sin_conflictos` y `test_sin_precedencia_hay_conflictos` leen el registro de PLY y fallarían si el reporte se volviera a apagar. |
| Revisión | La IA se equivocó: con `debug=False` un conflicto nuevo habría pasado sin aviso. Además, su primer intento de quitar la tabla dejó la regla del menos unario sin `UMENOS` y PLY no pudo construir el parser; hubo que dejar solo `('right', 'UMENOS')`. Lección: un «sin conflictos» hay que comprobarlo con la salida real de PLY y con una contraprueba que sí debería fallar; la ausencia de mensajes no demuestra nada. |
