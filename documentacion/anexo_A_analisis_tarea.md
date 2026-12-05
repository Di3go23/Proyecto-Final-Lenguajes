# Anexo A: ficha de análisis de la tarea

Responsable: P1 (Diego Arredondo). Para copiar en `informe_tecnico.docx`.

Fase *Assess* del marco ASPIRE: en qué subtareas la IA ayuda a aprender y en cuáles lo
sustituiría. La ficha se redactó el **sábado 5 de diciembre de 2026**, después de programar, a
partir del plan que el equipo fijó el 1 y 2 de diciembre (`README.md`, commit `4f4d1ad`), de la
sección C.4 del Anexo C y de lo que quedó registrado en la bitácora.

## A.1 Subtareas del proyecto y semáforo

**Verde:** la IA puede acelerar sin restar aprendizaje. **Amarillo:** útil, pero exige
verificación. **Rojo:** la IA solo se consulta o explica; decide el equipo.

| Subtarea | Semáforo | Justificación | Cómo se usa la IA |
| --- | --- | --- | --- |
| Elección del sistema y alcance del DSL | Rojo | De esta decisión depende todo lo demás y hay que poder justificarla. | Puede resumir el enunciado, pero no elige. |
| Nombres de tokens y nodos del AST (la interfaz) | Rojo | Es el acuerdo que permite programar en paralelo; un cambio rompe el trabajo de otros. | No puede cambiarlo. |
| Diseño de la gramática y resolución de ambigüedades | Rojo | Es el contenido central del curso y se pregunta en la defensa. | Puede proponer alternativas y explicar conflictos; la elección es del equipo. |
| Validaciones semánticas del dominio | Rojo | Las reglas del juego (límites, eventos válidos) son del equipo. | Se consulta; no define las reglas. |
| Patrones del lexer y reglas `p_` | Amarillo | Un patrón puede parecer correcto y fallar en casos límite. | Genera borradores que se entienden, se modifican y se prueban. |
| Tabla de precedencia | Amarillo | Se puede comprobar de forma objetiva. | La sugiere; se verifica con `parser.py --tabla` y pruebas de agrupación. |
| Manejo de errores (línea, columna, recuperación) | Amarillo | Depende de detalles de PLY que la IA puede suponer mal. | Borradores comprobados con programas con varios errores. |
| Simulación del sistema ¹ | Amarillo | El código es sencillo, pero debe respetar las reglas del juego. | Borradores comprobados jugando los programas de prueba. |
| Casos de prueba y casos límite | Verde | Cada caso se comprueba al ejecutarlo. | Propone y amplía casos. |
| Mensajes de error, README y redacción técnica | Verde | El formato ya lo fijó el equipo. | Pule la redacción. |
| Reflexiones individuales | Prohibido | Regla del enunciado. | No se usa. |

¹ No figura en C.4; se clasificó al redactar esta ficha porque el enunciado la nombra como subtarea.

**Lo que pasó realmente.** Como dice la sección C.6 del Anexo C, el lexer, el parser y la
integración de la Parte 3 se hicieron con borradores completos de Claude Code, también en
subtareas marcadas en rojo, como el diseño de la gramática. Se compensó con pruebas
automáticas, contrapruebas y una entrada de bitácora por cada decisión.

## A.2 Detalle del lexer

| Subtarea | Semáforo | Justificación técnica |
| --- | --- | --- |
| Lista de tokens y nombres | Rojo | Acuerdo del equipo (README, sección 2). |
| Patrones de operadores y símbolos | Amarillo | Hay que entender que PLY ordena las reglas de cadena por longitud para explicar que `==` no se parta. |
| Palabras reservadas e `ID` | Amarillo | Defecto típico que cita el enunciado; ver la contraprueba de la entrada P1-01. |
| Comentarios `#` y `//` | Amarillo | `#` debe escaparse por `re.VERBOSE`; `//` debe probarse antes que `DIV`. |
| Líneas y columnas | Amarillo | PLY no calcula columnas; hay que entender `lexpos`. |
| `t_error` y recuperación | Amarillo | Defecto típico que cita el enunciado: `t_error` que no avanza. |
| Casos de prueba del lexer | Verde | Se comprueban al ejecutarlos. |
| Mensajes de error y README | Verde | El formato ya está fijado. |

## A.3 Riesgos del uso de IA y mitigación

| # | Riesgo | Evidencia en este proyecto | Mitigación |
| --- | --- | --- | --- |
| 1 | Entregar código que ningún integrante puede explicar | Hubo más borradores completos de la IA de lo planificado (C.6). | Regla del equipo: no entra código que su dueño no pueda explicar; cada uno lee el código de los demás y se ensaya la defensa con preguntas cruzadas. |
| 2 | La IA concluye algo sin haberlo comprobado | Reportó «sin conflictos» porque construyó el parser con `debug=False` (P2-06). | Verificar con la salida real de PLY y con una contraprueba que sí deba fallar. |
| 3 | La IA supone un comportamiento de PLY que no existe | Supuso que todos los tokens traen `tok.lexer`; el lexer se cayó (P1-02). | Ejecutar el código en cuanto se escribe y contrastar con `ply/lex.py`. |
| 4 | Las pruebas o explicaciones de la IA son incorrectas | Un valor esperado de columna estaba mal (P1-03) y una explicación sobre las reservadas era imprecisa (P1-01). | Recontar a mano y reproducir la alternativa descartada. |
| 5 | Se rompe la interfaz acordada | La Parte 3 llegó con otros nombres de tokens y nodos y hubo que adaptarla (C.6). | Tokens y nodos fijados en el README; una prueba compara la lista de tokens. |

## A.4 Prompts de reconocimiento

Exploración de qué sabe y qué no sabe la IA sobre PLY y sobre el dominio.

### Prompt R1: PLY

~~~~text
Trabajo en un proyecto universitario de compiladores: un lenguaje de dominio específico hecho con
PLY 3.11 y Python 3.10 o superior. Quiero saber qué sabes y qué no sabes de PLY.
Explica cómo decide PLY qué regla de token aplicar (reglas escritas como función y como cadena),
cómo conviene manejar las palabras reservadas, los errores léxicos y las columnas, y cómo informa
los conflictos shift/reduce.
Restricciones: no escribas mi proyecto y no uses otra biblioteca.
Formato: una lista de afirmaciones; en cada una indica tu seguridad (alta, media o baja) y cómo
puedo comprobarla en el código de PLY o con una prueba. Termina con lo que no sabes o en lo que
podrías equivocarte.
~~~~

### Prompt R2: el dominio

~~~~text
Mi equipo diseña UTP Trail, un mini-RPG de texto inspirado en Oregon Trail: un estudiante viaja
30 km desde su casa hasta la Universidad Tecnológica de Panamá y administra salud, energía,
dinero y comida.
Quiero saber qué sabes y qué no sabes de este dominio. Di qué mecánicas y qué validaciones
propondrías, separa el conocimiento general de lo que estás suponiendo sobre nuestras reglas y
lista las preguntas que debemos responder nosotros.
Restricción: no diseñes la gramática.
~~~~

### Respuesta a R1 (PLY)

| Campo | Contenido |
| --- | --- |
| Fecha | 5 dic 2026, en un chat aparte |
| Herramienta y modelo | Claude, en una conversación nueva · modelo Claude Sonnet 5.5 |
| Texto completo | [`respuestas_reconocimiento.md`](respuestas_reconocimiento.md) |

**Resumen.** 21 afirmaciones con nivel de seguridad y forma de comprobarlas: orden de las reglas de
token, palabras reservadas mediante un diccionario en `t_ID`, comportamiento de `t_error`, líneas
y columnas, y cómo PLY informa los conflictos. Declaró lo que no había probado: Python 3.10, el
desempate entre cadenas de igual longitud, estados léxicos, `re.VERBOSE`, `optimize=1`, la
recuperación con el token `error` y `tracking`.

**Comprobación** (5 dic, con Claude Code sobre `codigo/ply/`, Python 3.12.10; programas pequeños
aparte del proyecto):

| Afirmación | Resultado |
| --- | --- |
| 1 a 3: gana la primera alternativa; funciones por orden; cadenas por longitud de la regex | Correcto. `3.5` produce `NUM 3`, error en `.` y `NUM 5`; orden en `lex.py`, líneas 719 a 725. |
| 4: `\d+\.\d+` tiene 9 caracteres | **Incorrecto: tiene 8.** La conclusión (es más larga que `\d+`) sí vale. |
| 4: desempate entre cadenas de igual longitud (la IA declaró seguridad baja) | Resuelto: con `lex.lex()` sin `module`, gana la que se definió primero. |
| 5 y 7: `literals` y reglas `t_ignore_` | Correcto. |
| 8 y 9: reservadas con diccionario y no con reglas de cadena | Correcto; coincide con la contraprueba de la entrada P1-01. |
| 11 y 12: `t.value` trae el resto del texto; si `t_error` no avanza, hay `LexError` | Correcto: `LexError: Scanning error. Illegal character '@'`. |
| 14: PLY no calcula columnas | Correcto. |
| 14: `p.lineno(n)` y `p.lexpos(n)` solo funcionan con `tracking=True` | **Incorrecto en parte.** Sin `tracking` funcionan para los tokens; solo devuelven 0 en los no terminales (probado en Python 3.12 y 3.9). |
| 16 a 18: avisos de conflictos y formato de `parser.out`; en reduce/reduce gana la primera regla | Correcto. Con `debug=False` no hay aviso (coincide con la entrada P2-06). |
| 19: `precedence` quita el conflicto del operador y no el del `ELSE` (la IA no lo había probado) | Correcto: de 2 conflictos queda 1, el del `ELSE`. |
| 20: `p_error(None)` al final de una entrada incompleta | Correcto. |
| 21: las tablas no se regeneran si la gramática no cambia | Correcto en ese caso; no se probó el cambio de firma. |

Las afirmaciones 6, 10, 13 y 15 no se probaron por separado (6 y 13 las cubren las pruebas del lexer).

**Qué sabe y qué no.** Acertó en casi todo lo que había ejecutado. Los dos errores encontrados
estaban en una cuenta no comprobada (4) y en algo que ella misma marcó como no probado (14).

### Respuesta a R2 (el dominio)

| Campo | Contenido |
| --- | --- |
| Fecha | 5 dic 2026, en un chat aparte |
| Herramienta y modelo | Claude, en una conversación nueva · modelo Claude Sonnet 5.5 |
| Texto completo | [`respuestas_reconocimiento.md`](respuestas_reconocimiento.md) |

**Resumen.** Separó el conocimiento general (juegos de gestión de recursos y contexto de Panamá,
que advierte no haber verificado) de siete suposiciones (S1 a S7); propuso mecánicas,
validaciones y pruebas, y dejó una lista de preguntas para el equipo. Declaró que no conoce
costos de pasaje, tiempos ni rutas reales. Respetó la restricción de no diseñar la gramática.

**Comparación con UTP Trail** (README del equipo, `interprete.py` y programas de prueba):

| Lo que dijo la IA | En UTP Trail |
| --- | --- |
| S1, S3 y S5: un jugador, ruta lineal de 30 km, una sola victoria | Coincide. |
| S2: tiempo por turnos | Solo en parte: no hay turnos; cada comando aplica su efecto y el día cambia con `DESCANSAR` y `EVENTO TRANQUE`. |
| S4: cuatro variables numéricas y acotadas | Solo en parte: salud y energía van de 0 a 100; dinero y comida no tienen máximo. |
| S7: aleatoriedad con semilla | **No:** el equipo decidió que no hay aleatoriedad. |
| Ritmo, medio de transporte, puntos de parada, eventos ponderados y puntuación | No se adoptan: el alcance acordado es mínimo (9 comandos y 3 eventos fijos). |
| El dinero no es negativo y los km no pasan de 30 | Ya se cumple: `COMPRAR` sin dinero da error y los km se topan en 30. |
| Una acción rechazada no cambia el estado | Se cumple, pero además la partida se detiene en ese error. |
| Nada se puede hacer después de ganar o perder | Ya se cumple. |
| Debe existir al menos una secuencia ganadora | Se cumple: `01_basico`, `03_condicional` y `04_repeticion` ganan; `05_derrota` pierde. |
| Energía en cero debería dañar la salud | **No ocurre:** tras `TRABAJAR 30;` la energía queda en 0, se cobran $150 y `AVANZAR 5;` sigue funcionando. Las reglas del equipo no definen ningún efecto. |

**Qué sabe y qué no.** Conoce el género, pero no las reglas del equipo: varias suposiciones no
coinciden y algunas preguntas (lenguaje, valores iniciales) ya estaban resueltas en el README,
que el prompt no incluyó. Las reglas del dominio las tiene que dar el equipo, por eso esa
subtarea está en rojo.

## A.5 Acuerdos éticos del grupo

1. Declarar siempre el uso de IA.
2. No incorporar código de otros equipos ni de repositorios sin citar la fuente.
3. Redactar la reflexión individual de forma personal.
4. No aceptar ninguna sugerencia que el equipo no pueda explicar.

| Rol | Nombre | Firma |
| --- | --- | --- |
| P1 | Diego Arredondo | |
| P2 | Samuel Díaz | |
| P3 | | |
| P4 | | |
| P5 | | |

## A.6 Datos técnicos del lexer

- PLY 3.11, copiado sin modificar del wheel oficial de PyPI `ply-3.11-py2.py3-none-any.whl`
  (SHA-256 `096f9b8350b65ebd2fd1346b12452efe5b9607f7482813ffca50c22722a807ce`).
- 40 tokens (23 reservadas y 17 de otro tipo). Tablas completas en `LEXER.md`.
- `codigo/test_lexer.py`: 33 pruebas. El 5 de diciembre, con las cinco partes unidas, pasaron las
  96 pruebas del proyecto (Python 3.12.10, Windows 11).
