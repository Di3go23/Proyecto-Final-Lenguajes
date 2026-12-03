# Bitácora DDR: entradas de P1 (lexer)

Borradores para copiar en `bitacora_ddr.docx`. Están basados en lo que pasó realmente
en la sesión de trabajo con IA del **3 de diciembre de 2026**.

- Lo marcado como **[PENDIENTE]** lo tiene que completar o confirmar P1. No se inventó nada.
- Los ID son provisionales (`P1-xx`): cambiarlos por el correlativo general del equipo.
- Las salidas de las pruebas citadas se pueden repetir con `python -m unittest test_lexer -v` en `codigo/`.

**Datos comunes del uso de IA**

| Campo | Valor |
| --- | --- |
| Herramienta | Claude Code (app de escritorio de Claude, pestaña Code) |
| Modelo | Claude Opus 5.5 (`claude-opus-5-5`) |
| Prompt | Un solo prompt largo de P1: «Desarrollo de la Parte 1: Analizador Léxico (LEXER) – Proyecto UTP Trail». Pide implementar `lexer.py` con PLY 3.11 respetando los 40 tokens del README, comentarios `#` y `//`, errores léxicos con línea y columna sin detener el análisis, pruebas obligatorias, modo debug, `README.md`, `run`, `ply/` y esta documentación. [PENDIENTE: pegar el texto completo del prompt o adjuntarlo como anexo] |

---

## Plantilla vacía

| Campo | Contenido |
| --- | --- |
| ID y fecha | |
| Decisión | |
| Alternativas consideradas | 1. … 2. … |
| Prompt utilizado | |
| Herramienta y modelo | |
| Resumen de la respuesta de la IA | |
| Criterio de decisión | |
| Verificación (prueba, salida) | |
| Revisión: ¿la IA acertó o se equivocó? | |

---

## P1-01 · Palabras reservadas mediante `t_ID` y un diccionario

| Campo | Contenido |
| --- | --- |
| ID y fecha | P1-01 · 3 dic 2026 |
| Decisión | Las 23 palabras reservadas no tienen regla propia: `t_ID` reconoce la palabra completa y la busca en el diccionario `reservadas`; si no está, queda como `ID`. |
| Alternativas consideradas | 1. Una regla de cadena por palabra (`t_SET = r'SET'`, …). 2. Diccionario consultado desde `t_ID` (elegida). |
| Prompt utilizado | El prompt común (sección 3 pide expresamente «una regla de identificadores y un diccionario de reservadas»). |
| Herramienta y modelo | Claude Code · Claude Opus 5.5 |
| Resumen de la respuesta de la IA | Implementó el diccionario y explicó en los comentarios que, con reglas de cadena por palabra, `ENDIF` se podría leer como `END` + `IF` y `SETX` como `SET` + `X`, porque PLY no exige que la palabra termine ahí. |
| Criterio de decisión | Patrón recomendado en la documentación de PLY; evita depender del orden de las reglas. [PENDIENTE: P1 confirma el criterio con sus palabras] |
| Verificación | `test_reservadas_no_se_confunden_con_id`: `ENDIF ENDREPEAT END IF SETX ENDIFX endif set True NOTA ORDEN` produce `ENDIF ENDREPEAT END IF` y luego siete `ID`. `test_eventos_y_variables_son_id`: `TRANQUE LLUVIA PARCIAL TERREMOTO salud …` son todos `ID`. Ambas pasan. |
| Revisión | Acertó. [PENDIENTE: P1 revisa si quiere probar la alternativa 1 para mostrar el defecto en la defensa] |

## P1-02 · La IA supuso que todos los tokens traen `tok.lexer` (error de la IA)

| Campo | Contenido |
| --- | --- |
| ID y fecha | P1-02 · 3 dic 2026 |
| Decisión | `columna_token(tok, lexer=None)` recibe el lexer como parámetro opcional; `imprimir_tokens` calcula la columna con el lexer que está usando. |
| Alternativas consideradas | 1. Pasar el lexer como parámetro opcional (elegida). 2. Convertir todas las reglas de operadores en funciones para que PLY les ponga `tok.lexer`. 3. Que el parser calcule siempre la columna con `columna(lexer.lexdata, tok.lexpos)`. |
| Prompt utilizado | El prompt común. |
| Herramienta y modelo | Claude Code · Claude Opus 5.5 |
| Resumen de la respuesta de la IA | La primera versión de `columna_token` usaba `tok.lexer.lexdata` para cualquier token. |
| Criterio de decisión | En `ply/lex.py` (líneas 333-346) se ve que PLY solo asigna `tok.lexer` cuando la regla es una función; las reglas de cadena (operadores) devuelven el token antes. En `ply/yacc.py` (líneas 600-601) yacc sí agrega `tok.lexer` al token que pasa a `p_error`. La alternativa 1 no cambia la forma de las reglas y sigue funcionando en `p_error`. |
| Verificación | Al ejecutar `python lexer.py` con un programa de prueba, el programa se cayó en el tercer token (`ASIGNAR`) con `AttributeError: 'LexToken' object has no attribute 'lexer'`. Después de la corrección: `test_columna_token_con_y_sin_atributo_lexer` pasa, y un parser de prueba con yacc imprimió `[Error sintáctico] línea 2, col 12: token inesperado ';'` usando `columna_token` en `p_error`. |
| Revisión | **La IA se equivocó**: supuso un atributo que PLY no garantiza. Se detectó al ejecutar el lexer la primera vez, no leyendo el código. |

## P1-03 · Valor esperado mal calculado en una prueba (error de la IA)

| Campo | Contenido |
| --- | --- |
| ID y fecha | P1-03 · 3 dic 2026 |
| Decisión | Se corrigió la prueba `test_columna`, no la función `columna`. |
| Alternativas consideradas | 1. Cambiar la función para que pase la prueba. 2. Recontar a mano las posiciones y corregir la prueba (elegida). |
| Prompt utilizado | El prompt común. |
| Herramienta y modelo | Claude Code · Claude Opus 5.5 |
| Resumen de la respuesta de la IA | Escribió que en `'abc\nde\n\nfgh'` la posición 10 es la `g` (columna 2). |
| Criterio de decisión | Recuento a mano: a0 b1 c2 \n3 d4 e5 \n6 \n7 f8 g9 h10. La posición 10 es la `h` (columna 3), así que la función estaba bien y el valor esperado no. |
| Verificación | La primera ejecución dio `33 pruebas, 1 fallo: AssertionError: 3 != 2`. Con la prueba corregida (posición 8 → col 1, posición 9 → col 2): `Ran 33 tests … OK`. |
| Revisión | **La IA se equivocó** en el valor esperado de su propia prueba. Lección: una prueba que falla no siempre indica un error del código; hay que revisar las dos cosas. |

## P1-04 · Errores léxicos: formato, recuperación y cadena sin cerrar

| Campo | Contenido |
| --- | --- |
| ID y fecha | P1-04 · 3 dic 2026 |
| Decisión | `t_error` imprime `[Error léxico] línea L, col C: carácter no reconocido 'x'`, lo guarda en `lexer.errores` y avanza con `skip(1)`. Además, una regla `t_CADENA_SIN_CERRAR` reporta un solo error para una comilla sin cerrar y descarta el resto de la línea. |
| Alternativas consideradas | 1. Solo `t_error`: la comilla sin cerrar se reporta como carácter inválido y el texto de adentro se lee como `ID`. 2. Regla específica para la cadena sin cerrar (elegida). 3. Detener el análisis en el primer error (prohibido por el enunciado). |
| Prompt utilizado | El prompt común (sección 7). |
| Herramienta y modelo | Claude Code · Claude Opus 5.5 |
| Resumen de la respuesta de la IA | Propuso la regla de cadena sin cerrar para no generar tokens falsos con el texto de adentro. No crea un token nuevo: la función no devuelve nada. |
| Criterio de decisión | Mensajes más claros para el usuario sin cambiar la lista de tokens acordada. [PENDIENTE: P1 confirma o la quita] |
| Verificación | `test_6_errores_lexicos` (errores en línea 2, col 9 y línea 3, col 7; los 15 tokens válidos siguen saliendo) y `test_varios_errores_en_un_programa` (6 errores en 5 líneas; la línea 6 se lee bien). |
| Revisión | [PENDIENTE: P1 decide si la IA acertó con la regla extra] |

## P1-05 · Otras decisiones menores (para decidir si merecen entrada propia)

Todas están implementadas y probadas; P1 debe confirmar si las acepta. [PENDIENTE]

- El valor de `CADENA` es el texto **sin comillas** (el AST de P3 lo recibe limpio).
- `t_ignore` incluye `\r` para aceptar archivos con saltos de línea de Windows (`test_saltos_de_linea_windows`).
- El lexer no reconoce negativos: `-3` es `MENOS NUMERO`, y la validación «argumento positivo» queda para P4.
- Las letras con tilde no se aceptan en los identificadores (`energía` da error léxico en `í`).
- `#` escapado como `\#` porque PLY compila con `re.VERBOSE` (lo avisa el propio PLY en `lex.py`, líneas 767 y 791).
