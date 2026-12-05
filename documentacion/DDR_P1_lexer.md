# Bitácora DDR: entradas de P1 (lexer)

Borradores para copiar en `bitacora_ddr.docx`. Están basados en lo que pasó realmente
en la sesión de trabajo con IA del **3 de diciembre de 2026** y en la revisión del **5 de diciembre**.

- El 5 de diciembre P1 revisó los puntos abiertos y se ejecutaron las contrapruebas de P1-01, P1-04 y P1-05
  sobre copias del lexer (con Claude Code, modelo Claude Sonnet 5.5). `lexer.py` no cambió.
- Los ID son provisionales (`P1-xx`): cambiarlos por el correlativo general del equipo.
- Las salidas de las pruebas citadas se pueden repetir con `python -m unittest test_lexer -v` en `codigo/`.

**Datos comunes del uso de IA**

| Campo | Valor |
| --- | --- |
| Herramienta | Claude Code (app de escritorio de Claude, pestaña Code) |
| Modelo | Claude Opus 5.5 (`claude-opus-5-5`) |
| Prompt | Un solo prompt largo de P1: «Desarrollo de la Parte 1: Analizador Léxico (LEXER) – Proyecto UTP Trail». Pide implementar `lexer.py` con PLY 3.11 respetando los 40 tokens del README, comentarios `#` y `//`, errores léxicos con línea y columna sin detener el análisis, pruebas obligatorias, modo debug, `README.md`, `run`, `ply/` y esta documentación. Texto completo en [`prompt_P1_lexer.md`](prompt_P1_lexer.md). |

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
| Alternativas consideradas | 1. Una regla por palabra reservada, como cadena (`t_SET = r'SET'`) o como función. 2. Diccionario consultado desde `t_ID` (elegida). |
| Prompt utilizado | El prompt común (sección 3 pide expresamente «una regla de identificadores y un diccionario de reservadas»). |
| Herramienta y modelo | Claude Code · Claude Opus 5.5 |
| Resumen de la respuesta de la IA | Implementó el diccionario y explicó en los comentarios que, con reglas de cadena por palabra, `ENDIF` se podría leer como `END` + `IF` y `SETX` como `SET` + `X`, porque PLY no exige que la palabra termine ahí. |
| Criterio de decisión | `t_ID` lee la palabra completa antes de decidir su tipo, y no hay que cuidar el orden de 23 reglas. |
| Verificación | `test_reservadas_no_se_confunden_con_id`: `ENDIF ENDREPEAT END IF SETX ENDIFX endif set True NOTA ORDEN` produce `ENDIF ENDREPEAT END IF` y luego siete `ID`. `test_eventos_y_variables_son_id`: `TRANQUE LLUVIA PARCIAL TERREMOTO salud …` son todos `ID`. Ambas pasan. Contraprueba de la alternativa 1 (5 dic) con la entrada `END IF ENDIF SETX SET`: con las reservadas como cadenas y `t_ID` como función, **las cinco palabras salen como `ID`**; con las reservadas como funciones antes de `t_ID` y `t_END` antes que `t_ENDIF`, sale `END IF END IF SET ID(X) SET`. |
| Revisión | La decisión fue correcta, pero **la explicación de la IA fue imprecisa**: dijo que con reglas de cadena `ENDIF` se leería como `END` + `IF`. La contraprueba mostró que con cadenas el fallo es otro (todo sale como `ID`, porque PLY prueba las funciones primero) y que `ENDIF` solo se parte cuando las reglas son funciones y `END` va antes. |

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
| Criterio de decisión | Se mantiene la regla: da un mensaje más claro y no genera tokens falsos, sin cambiar la lista de tokens acordada. |
| Verificación | `test_6_errores_lexicos` (errores en línea 2, col 9 y línea 3, col 7; los 15 tokens válidos siguen saliendo) y `test_varios_errores_en_un_programa` (6 errores en 5 líneas; la línea 6 se lee bien). Contraprueba (5 dic) con `MOSTRAR "Hola UTP;` y `ESTADO;`: con la regla, 1 error «cadena sin cerrar» y 3 tokens; sin ella, 1 error «carácter no reconocido '"'» y 6 tokens, con `Hola` y `UTP` leídos como `ID`. |
| Revisión | La IA acertó: la contraprueba confirma que sin la regla aparecen identificadores falsos. Costo aceptado: se descarta el resto de esa línea, incluido su `;`. |

## P1-05 · Los números negativos los arma el parser, no el lexer

| Campo | Contenido |
| --- | --- |
| ID y fecha | P1-05 · 3 dic 2026 (contraprueba el 5 dic) |
| Decisión | `NUMERO` es un entero sin signo (`\d+`). `-3` llega como `MENOS NUMERO`. |
| Alternativas consideradas | 1. El lexer reconoce el signo (`-?\d+`). 2. El lexer entrega `MENOS NUMERO` y el parser decide si es resta o signo (elegida). |
| Prompt utilizado | El prompt común. |
| Herramienta y modelo | Claude Code · Claude Opus 5.5 (contraprueba: Claude Sonnet 5.5) |
| Resumen de la respuesta de la IA | Implementó `t_NUMERO` sin signo y dejó la validación «argumento positivo» a la semántica. |
| Criterio de decisión | El lexer no sabe si un `-` es resta o signo: eso depende del contexto, que solo conoce el parser. |
| Verificación | Contraprueba: en una copia del lexer con `-?\d+`, `SET x = 5-3;` produce `NUMERO(5) NUMERO(-3)`, sin `MENOS`, y la resta se pierde. Con la regla elegida produce `NUMERO(5) MENOS NUMERO(3)`. Prueba `test_negativo_es_menos_mas_numero`. Con el proyecto completo, `AVANZAR -3;` da `[Error semántico] línea 1, col 9: el argumento de AVANZAR debe ser positivo (se recibió -3)`. |
| Revisión | La IA acertó: la alternativa 1 rompe la resta escrita sin espacios. |

### Otros detalles del lexer (sin entrada propia)

- El valor de `CADENA` es el texto **sin comillas**.
- `t_ignore` incluye `\r` para aceptar archivos con saltos de línea de Windows (`test_saltos_de_linea_windows`).
- Las letras con tilde no se aceptan en los identificadores (`energía` da error léxico en `í`).
- `#` va escapado como `\#` porque PLY compila con `re.VERBOSE` (lo avisa el propio PLY en `lex.py`, líneas 767 y 791).
