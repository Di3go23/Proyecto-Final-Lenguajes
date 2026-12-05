# Anexo C: plan de diseño

Responsable: P2 (Samuel Díaz). Para copiar en `informe_tecnico.docx`.

Este anexo documenta el plan tal como el equipo lo fijó entre el **martes 1 y el miércoles 2 de diciembre
de 2026**, antes de programar. La evidencia es el `README.md` del repositorio (commit `4f4d1ad`, miércoles 2,
9:30), que ya tenía el lenguaje, los tokens, los nodos del AST, los roles y el calendario. Se redactó el
sábado 5. La última sección compara el plan con lo que pasó realmente.

## C.1 Sistema elegido y justificación

Elegimos el sistema **«Reglas de activación para un juego RPG»** y diseñamos **UTP Trail**, un juego de texto
inspirado en Oregon Trail: un estudiante viaja 30 km desde su casa hasta la UTP administrando salud, energía,
dinero y comida. El dominio cumple lo que pide el enunciado: tiene más de ocho comandos naturales (avanzar,
descansar, comer, comprar, trabajar…), necesita expresiones y control de flujo para decidir qué hacer según
el estado (`IF energia < 50 THEN DESCANSAR;`), y su estado se puede mostrar después de cada comando, lo que da una
simulación fácil de seguir. Lo mantuvimos **lo más simple posible**: sin aleatoriedad, sin gráficos y sin partidas
guardadas, para que el esfuerzo se concentrara en el lexer, el parser y la semántica.

## C.2 Tabla preliminar de tokens

| Categoría | Tokens |
| --- | --- |
| Comandos (9) | `SET AVANZAR DESCANSAR COMER COMPRAR TRABAJAR EVENTO MOSTRAR ESTADO` |
| Control de flujo | `IF THEN ELSE ENDIF REPEAT TIMES ENDREPEAT BEGIN END` |
| Lógicos y booleanos | `AND OR NOT TRUE FALSE` |
| Aritméticos | `MAS (+)`, `MENOS (-)`, `POR (*)`, `DIV (/)` |
| Relacionales | `IGUAL (==)`, `DISTINTO (!=)`, `MAYOR (>)`, `MENOR (<)`, `MAYORIGUAL (>=)`, `MENORIGUAL (<=)` |
| Asignación y símbolos | `ASIGNAR (=)`, `LPAREN (()`, `RPAREN ())`, `PUNTOYCOMA (;)` |
| Literales y nombres | `NUMERO` (entero), `CADENA` (entre comillas dobles), `ID` (variables y nombres de eventos) |
| Se ignoran | espacios, tabulaciones, comentarios `#` y `//` hasta el fin de la línea |

En total, 40 tokens: 23 palabras reservadas y 17 de otro tipo. Las palabras reservadas van en mayúsculas.
Los nombres de eventos (`TRANQUE`, `LLUVIA`, `PARCIAL`) y las variables del juego (`salud`, `energia`, `dinero`,
`comida`, `km`, `dia`) llegan como `ID`: la semántica decide si son válidos.

## C.3 Gramática preliminar (EBNF) con precedencia

```
programa   = { sentencia } ;
sentencia  = comando ";" | si | repetir | bloque ;
comando    = SET ID "=" expr | AVANZAR expr | DESCANSAR | COMER expr | COMPRAR expr
           | TRABAJAR expr | EVENTO ID | MOSTRAR expr | ESTADO ;
si         = IF expr THEN sentencia { sentencia } [ ELSE sentencia { sentencia } ] ENDIF ;
repetir    = REPEAT expr TIMES sentencia { sentencia } ENDREPEAT ;
bloque     = BEGIN sentencia { sentencia } END ;
expr       = expr op_binario expr | NOT expr | "-" expr | "(" expr ")"
           | NUMERO | CADENA | TRUE | FALSE | ID ;
```

**Precedencia y asociatividad**, de menor a mayor, tal como se declaran en PLY:

```
%left OR  <  %left AND  <  %right NOT  <  %nonassoc == != > < >= <=  <  %left + -  <  %left * /  <  %right UMENOS
```

El `ENDIF` obligatorio se eligió desde el plan para que el `ELSE` no quedara ambiguo (else colgante).
La gramática final está en `GRAMATICA.md`; respecto de este borrador solo cambió que los argumentos de los
comandos pasaron a ser opcionales en la sintaxis (ver C.6).

## C.4 Estrategia de uso de IA

Se deriva de la fase A (Anexo A) y del criterio del enunciado. La regla general, escrita en el README del equipo,
fue: **ningún código generado con IA entra si su dueño no lo puede explicar, y cada uso que influye en una
decisión se registra en la bitácora.**

| Subtarea | Semáforo | Cómo se usa la IA |
| --- | --- | --- |
| Elección del sistema y alcance del DSL | Rojo | Decisión del equipo. La IA puede resumir el enunciado, pero no elige. |
| Nombres de tokens y nodos del AST (la interfaz) | Rojo | Acuerdo del equipo, congelado el miércoles 2. La IA no puede cambiarlo. |
| Diseño de la gramática y resolución de ambigüedades | Rojo | La IA puede proponer alternativas y explicar conflictos; la elección y su justificación son del equipo. |
| Validaciones semánticas del dominio | Rojo | Las reglas del juego (límites, eventos válidos) las define el equipo. |
| Patrones del lexer y reglas `p_` | Amarillo | La IA puede generar borradores, que se entienden, se modifican y se prueban antes de aceptarlos. |
| Tabla de precedencia | Amarillo | La IA puede sugerirla; se verifica con `parser.py --tabla` y con pruebas de agrupación. |
| Manejo de errores (línea, columna, recuperación) | Amarillo | Borradores de la IA, comprobados con programas que tienen varios errores. |
| Casos de prueba y casos límite | Verde | La IA acelera el trabajo; cada caso se ejecuta para confirmar su resultado. |
| Mensajes de error, README y redacción técnica | Verde | La IA pule la redacción; el formato ya lo fijó el equipo. |
| Reflexiones individuales | Prohibido | Cada integrante escribe la suya sin IA (regla del enunciado). |

## C.5 Estructura de la bitácora (DDR)

- **Identificadores:** cada rol numera sus entradas (`P1-01`, `P2-01`…). Al pasar todo a `bitacora_ddr.docx` se
  agrega un correlativo general (`DDR-01`, `DDR-02`…) en orden de fecha.
- **Quién registra:** cada integrante registra las decisiones de su propia parte, porque es quien las defiende.
- **Cuándo:** el mismo día en que se toma la decisión, en un archivo `documentacion/DDR_P<n>_<parte>.md` del repo.
- **Consolidación:** P1 junta todas las entradas en el Word el sábado 5.
- **Campos:** ID y fecha, decisión, alternativas consideradas (al menos dos), uso de IA (prompt, herramienta y
  resumen de la respuesta), criterio de decisión, verificación y revisión (¿la IA acertó?).
- **Meta:** al menos 2 entradas por integrante y al menos 2 en todo el equipo donde la IA se equivocó.

## C.6 Reparto de trabajo y calendario interno

| Rol | Integrante | Código | Documentos |
| --- | --- | --- | --- |
| P1 · Lexer y tokens + Bitácora e IA | Diego Arredondo | `lexer.py`, `run`, `ply/`, README de `codigo/` | Especificación léxica, Anexo A, bitácora y declaración de IA consolidadas |
| P2 · Gramática y precedencia | Samuel Díaz | `parser.py` | Gramática EBNF, Anexo C |
| P3 · AST y recorrido | [PENDIENTE: nombre] | `ast_nodos.py`, `main.py`, `--debug` | Sección del AST, Anexo D (opcional) |
| P4 · Semántica | [PENDIENTE: nombre] | `semantica.py` | Sección de validaciones, Anexo B, armado del informe |
| P5 · Simulación y pruebas | [PENDIENTE: nombre] | `interprete.py`, 10 programas `.dsl` | Sección de pruebas, edición del video |

**Plan contra lo que pasó realmente:**

| Día | Hito planificado | Qué pasó |
| --- | --- | --- |
| Mar 1 | Arranque: plan, roles y repo | Cumplido. El repo y el README con el plan se publicaron el miércoles 2 a las 9:30. |
| Mié 2 | Lenguaje congelado; `lexer.py` imprime tokens | El lenguaje y la interfaz se congelaron en el README. El lexer se subió el jueves 3 a las 13:52 (PR 1): **medio día de atraso**. |
| Jue 3 | Parser, AST, semántica e intérprete | Cumplido el mismo jueves: parser (PR 2), AST y `main.py` (PR 3), semántica (PR 4) e intérprete con los 10 programas (PR 5). |
| Vie 4 | Integración y código congelado (10 pm) | **Adelantado:** las cinco partes funcionaron juntas desde la noche del jueves. El PR 5 se unió el sábado 5. |
| Sáb 5 | Documentos y grabación | En curso. |
| Dom 6 | Video y entrega a las 8 pm | Pendiente. |

**Cambios respecto del plan:**

1. **Argumentos opcionales en la sintaxis:** `AVANZAR;` es válido para el parser y la semántica reporta que
   falta el argumento, como pedía la validación 3 del README (DDR P2-05).
2. **Versión provisional de `ast_nodos.py`:** P2 la escribió junto con el parser, con los nombres acordados,
   porque el parser la necesitaba antes de que existiera la parte de P3.
3. **Adaptación de la Parte 3:** P3 entregó su parte por archivo, con otros nombres de tokens y nodos, porque no tenía
   los módulos del equipo. Se adaptó a la interfaz del README y se conservó su diseño (`documentacion/AST.md`, sección 5).
   De esa integración salió la interfaz `semantica.analizar(arbol)` / `interprete.ejecutar(arbol)`, que se agregó al README.
4. **Más IA de lo planificado en las partes 1 a 3:** el lexer, el parser y la integración de la Parte 3 se hicieron
   con borradores completos de Claude Code (Claude Opus 5.5), también en subtareas marcadas en rojo, como el
   diseño de la gramática. Se compensó con pruebas automáticas, contrapruebas (por ejemplo, quitar la tabla de
   precedencia o el `ENDIF` para ver aparecer los conflictos) y una entrada de bitácora por cada decisión, con su
   alternativa y su verificación. [PENDIENTE: P4 y P5 confirman cómo usaron la IA en su parte.]
