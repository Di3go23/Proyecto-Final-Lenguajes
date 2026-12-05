# Respuestas a los prompts de reconocimiento (anexo del Anexo A)

Texto de las respuestas tal como P1 las trajo de un chat aparte, el 5 de diciembre de 2026.
No se corrigió nada: lo que se comprobó y los errores encontrados están en la sección A.4 de
[`anexo_A_analisis_tarea.md`](anexo_A_analisis_tarea.md).

## Respuesta a R1 (PLY)

~~~~text
Comprobé las afirmaciones contra PLY 3.11 real: descargué el wheel de PyPI, leí `lex.py` y `yacc.py` y ejecuté pruebas pequeñas con Python 3.13. Tu proyecto es 3.10 o superior, así que lo que sigue no es una prueba en tu versión exacta. Marco con "(probado)" lo que vi ejecutarse y con "(leído)" lo que solo leí en el código. Las pruebas están en `/tmp/plytests` y no son tu proyecto.
Qué regla de token aplica PLY

1. PLY compila todas las reglas en una sola expresión regular maestra, unidas con `|`, y gana la primera alternativa que casa, no la más larga. Seguridad: alta. Comprobación: en `lex.py`, `_form_master_re` hace `'|'.join(relist)`. Prueba: `3.5` con `t_NUM` definida antes que `t_FLOAT` produce `NUM 3`, error en `.` y `NUM 5` (probado).
2. Las reglas escritas como función van primero, en el orden en que aparecen en el archivo. Seguridad: alta. Comprobación: `lex.py` línea 721 ordena por `__code__.co_firstlineno`. Prueba: cambia el orden de `t_NUM` y `t_FLOAT` y el resultado cambia (probado).
3. Las reglas escritas como cadena van después de todas las funciones, ordenadas por la longitud del texto de la regex, de mayor a menor. Seguridad: alta. Comprobación: línea 725 de `lex.py`. Prueba: con `t_EQ='=='` y `t_ASSIGN='='`, `==` sale como `EQ` (probado). Una regla de cadena nunca le gana a una función, aunque su regex sea más larga.
4. La ordenación mide la longitud del texto de la regex, no cuánto casará. Seguridad: alta. Eso explica que `\d+\.\d+` (9 caracteres) gane a `\d+` (3) solo si ambas son cadenas. Si tienes dos reglas de cadena con la misma longitud de regex, el desempate depende del orden interno de `sort` sobre la lista que armó PLY. Ahí mi seguridad es baja y no confiaría en él.
5. Los `literals` solo se miran si ninguna regex casó, y `t_ignore` se aplica antes, carácter a carácter. Seguridad: media-alta (leído). Comprobación: `lex.py` líneas 312-316 y 367-376. Prueba: define un literal que también case una regex y mira cuál sale.
6. Una función de token que no devuelve nada descarta el token. Seguridad: alta (leído). Comprobación: líneas 352-356. Es el patrón de `t_newline` y de los comentarios.
7. Los nombres de tokens con `ignore_` (por ejemplo `t_ignore_COMMENT`) se descartan sin pasar por el parser. Seguridad: media. Comprobación: `lex.py` línea 511 busca `'ignore_'` en el nombre. No lo probé en ejecución.

Palabras reservadas

8. Lo habitual es una sola regla `t_ID` que consulta un diccionario `reserved` y cambia `t.type`. Seguridad: alta (probado: `if`, `else` e `ID` salen bien). Los tipos del diccionario tienen que estar también en `tokens`.
9. Definir cada palabra reservada como regla de cadena es una mala idea. Seguridad: alta. La función `t_ID` casa antes, y una cadena como `t_IF='if'` casaría el prefijo de `iffy` si ganara. Con el diccionario te evitas ambas cosas.
10. Decidir si tus palabras reservadas distinguen mayúsculas es cosa tuya. Seguridad: alta. Con `reserved.get(t.value.lower(), 'ID')` ignoras mayúsculas. Si el lenguaje debe ser sensible a ellas, usa `t.value` tal cual.

Errores léxicos y columnas

11. `t_error` recibe un token con `t.value` igual a todo el texto que queda desde la posición del error, no solo el carácter malo. Seguridad: alta. Por eso se usa `t.value[0]` en el mensaje y `t.lexer.skip(1)` para avanzar (probado).
12. Si `t_error` no avanza `lexpos`, PLY lanza `LexError("Scanning error. Illegal character ...")`. Seguridad: alta (probado). Si no defines `t_error`, PLY avisa "No t_error rule is defined" al construir el lexer y lanza `LexError` en el primer carácter ilegal, con `lexpos` apuntando a él (probado).
13. PLY no lleva la cuenta de líneas por su cuenta: `lexer.lineno` empieza en 1 y solo cambia si tú lo actualizas. Seguridad: alta. Haz `t.lexer.lineno += len(t.value)` en una regla de salto de línea. Con eso los tokens y `t_error` ven la línea correcta (probado).
14. PLY tampoco lleva columnas. Seguridad: alta. Se calculan con `lexer.lexdata` y `t.lexpos`: busca el último `\n` anterior con `rfind` y resta. En mi prueba dio columnas correctas para `else` y para los errores `$` y `@`. Para el parser, `p.lexpos(n)` y `p.lineno(n)` solo funcionan si activas `tracking=True` en `parse()`. Esto último es de lectura y de memoria, sin probar.
15. Los saltos de línea que consumen otras reglas, como un comentario de varias líneas o una cadena con `\n`, desajustan `lineno` si no los cuentas ahí también. Seguridad: alta. Es consecuencia lógica de la afirmación 13, pero no lo probé.

Conflictos del parser (yacc)

16. `yacc.yacc()` registra los conflictos si `debug=True`, que es el valor por defecto en 3.11. Seguridad: alta (leído y probado). Con `debug=True`, el aviso por `errorlog` es solo un contador (`5 shift/reduce conflicts`). El detalle va a `parser.out` (o al `debuglog` que pases). Con `debug=False` no vi ningún aviso de conflicto, aunque la gramática sí los tenía (probado). Si desactivas debug por velocidad, pierdes ese aviso.
17. En `parser.out`, cada conflicto aparece en su estado como `! shift/reduce conflict for PLUS resolved as shift`, y al final hay un bloque `Conflicts:` con el número de estado. Seguridad: alta (probado). Mi prueba tenía una gramática de `e PLUS e` sin precedencia y un `if-then-else` ambiguo, y salieron 5 conflictos shift/reduce, todos resueltos como shift.
18. Los conflictos reduce/reduce se avisan además por `errorlog` con detalle, y PLY elige la regla que aparece primero en el archivo. Seguridad: alta (probado: `x -> A` ganó a `y -> A` y PLY avisó que `y -> A` nunca se reduce).
19. `precedence` resuelve los conflictos shift/reduce de operadores. Seguridad: alta. Comprobación: añade `precedence = (('left','PLUS'),)` y mira que desaparezcan de `parser.out` (los conflictos de `if-then-else` siguen). En mi prueba t6/t7 no verifiqué el desaparecido; lo afirmo por la documentación de PLY y el código de `yacc.py`.
20. Cuando el parser llega al final con entrada incompleta (`1+`), llama a `p_error(None)`. Seguridad: alta (probado). Tu `p_error` debe manejar `None` antes de leer `p.value` o `p.lineno`.
21. El archivo `parsetab.py` y `parser.out` se regeneran solo si la gramática cambia, según una firma. Seguridad: media. Si ves tablas viejas, borra `parsetab.py` o usa `write_tables=False` mientras desarrollas. No probé el mecanismo de firma.

Lo que no sé o donde podría equivocarme

* Python 3.10+ en concreto. Lo probé en 3.13. PLY 3.11 importó sin avisos con `-W error`, pero no ejecuté la suite en 3.10, 3.11 o 3.12.
* Desempate entre cadenas de igual longitud (afirmación 4): no lo probé.
* Estados léxicos (`states`) y sus reglas `t_STATE_TOKEN`: solo vi de pasada que existen en `lex.py`. No las probé, y las dudas sobre `begin()` e `INITIAL` son mías.
* Reglas con `re.VERBOSE`: sé que PLY compila por defecto con ese flag, lo que afecta a espacios y `#` dentro de una regex. No lo comprobé.
* Modo `optimize=1`: no probé qué comprobaciones se saltan.
* Recuperación de errores del parser con el token especial `error`, `errok()` y `restart()`: lo conozco por documentación, pero no lo ejecuté.
* `tracking=True` y `lexspan`: los menciono en la 14, pero no los ejecuté.
* Mensajes de error exactos: pueden variar en otras versiones. Los citados salen de 3.11.
~~~~

## Respuesta a R2 (el dominio)

~~~~text
UTP Trail: qué sé, qué supongo y qué debe decidir el equipo

No diseño la gramática. Cuando una validación depende de cómo se interpreta la entrada, la dejo como "acción ya reconocida" y no propongo sintaxis.

1. Conocimiento general (con bastante seguridad)

Sobre Oregon Trail y el género

Es un juego de gestión de recursos con riesgo: el jugador decide ritmo y raciones, y los eventos aleatorios lo castigan o lo ayudan.
Tiene ciclo de día o turno, una distancia total que avanza, eventos por tabla ponderada, puntos de parada (tiendas, ríos) y una condición de derrota por varias causas.
Los juegos de este tipo funcionan por interacción entre recursos: comer poco ahorra dinero pero baja la salud, y descansar sube la energía pero gasta tiempo y comida. Si los recursos no se afectan entre sí, el juego se reduce a una sola decisión.
Un RPG de texto pequeño se implementa bien como máquina de estados con un estado de juego serializable y un generador aleatorio con semilla.
El balance de este género casi siempre se ajusta con simulaciones masivas, no a ojo.

Sobre el contexto panameño (nivel general, sin detalles verificados)

La UTP tiene su campus principal en la ciudad de Panamá.
Hay transporte público (Metro, buses), tráfico pesado en horas pico y una estación lluviosa marcada, de mayo a diciembre aproximadamente.
Eso da material temático: lluvia, tranque, calor, paros, falta de efectivo para el pasaje.
2. Lo que estoy suponiendo (no lo sé sobre sus reglas)
#	Suposición	Si es falsa…
S1	El juego es para un solo jugador y un solo personaje.	Hay que modelar un grupo, como en Oregon Trail.
S2	El tiempo avanza por turnos discretos (por ejemplo, un tramo por turno).	Cambia toda la economía de recursos.
S3	Los 30 km se recorren de forma lineal, sin bifurcaciones.	Hace falta un grafo de rutas.
S4	Las cuatro variables (salud, energía, dinero, comida) son numéricas y están acotadas.	Algunas pueden ser categóricas o ilimitadas.
S5	Hay una sola condición de victoria: llegar a la UTP.	Puede importar la hora de llegada, la puntuación o el estado al llegar.
S6	El tono es humorístico y realista, no un simulador serio.	Cambia el diseño de eventos.
S7	Hay aleatoriedad, pero reproducible con semilla.	Si no la quieren, el juego es determinista.
3. Mecánicas que propondría
Bucle de turno: mostrar estado, ofrecer acciones, aplicar costos, resolver un evento, comprobar fin de juego.
Acciones base: avanzar (con ritmo), descansar, comer, trabajar o conseguir dinero, comprar.
Ritmo de viaje: lento, normal o rápido. Rápido da más km, más desgaste de energía y más riesgo.
Medio de transporte como decisión: a pie, bus o taxi. Cambia el costo en dinero, el desgaste y la velocidad. Es la decisión central que mejor encaja con el tema.
Interdependencias: energía en cero daña la salud, hambre baja la energía, y sin dinero no se puede usar transporte.
Eventos ponderados por contexto: lluvia, tranque, bus lleno, encontrarse a un compañero, gasto imprevisto. Cada evento tiene peso, condiciones de aparición y efectos.
Puntos de parada: tienda, fonda o casa de un amigo, a ciertos km, para reponer recursos.
Fin de juego: derrota por salud en cero. Opcionalmente, derrota por llegar tarde si hay un límite de tiempo.
Puntuación: según recursos restantes y turnos usados. Es opcional.
4. Validaciones que propondría

Reglas de estado (invariantes)

Cada variable se mantiene dentro de su rango tras cada turno, aplicando el recorte de forma explícita.
El dinero no puede ser negativo, salvo que decidan permitir deuda.
Los km recorridos nunca superan 30 ni retroceden.
Exactamente un estado terminal: en curso, victoria o derrota. Nada se puede hacer después.

Reglas de acciones

Una acción ya reconocida solo es válida si hay recursos suficientes. Comprar sin dinero o comer sin comida se rechazan sin consumir turno.
Una acción rechazada no cambia el estado.

Reglas de eventos

Los pesos son no negativos y suman algo mayor que cero en cada contexto.
Ningún evento deja el estado fuera de rango.
Hay un tope de eventos negativos seguidos, para evitar muertes injustas.

Pruebas del sistema (más importantes que las anteriores)

Simulación masiva con una política tonta y otra razonable: medir la tasa de victoria. Por ejemplo, "avanzar siempre" no debería ganar casi nunca, y una política equilibrada debería ganar la mayoría de las veces.
Determinismo: con la misma semilla y las mismas decisiones, el resultado debe ser idéntico.
Alcanzabilidad: debe existir al menos una secuencia de decisiones que lleve a ganar desde el estado inicial.
Ausencia de bloqueos: ningún estado válido debe dejar sin acciones posibles.
Pruebas de propiedad (property-based): generar secuencias aleatorias de acciones y comprobar que los invariantes siempre se cumplen.
5. Preguntas que deben responder ustedes

Alcance y tono

¿Es un juego para entretener, para enseñar algo (finanzas, gestión del tiempo) o ambas cosas?
¿Quién es el jugador objetivo y cuánto debe durar una partida?
¿Quieren humor local y referencias reales, o un escenario genérico?

Mundo y tiempo
4. ¿Qué representa la unidad de tiempo: horas, días o semanas?
5. ¿El viaje ocurre en un solo día o en varios? Esto cambia la lógica de comida y energía.
6. ¿La ruta es fija o el jugador elige entre alternativas?
7. ¿Hay un límite de tiempo (clase o examen) que pueda hacer perder?

Recursos
8. ¿Cuáles son los valores iniciales y máximos de cada recurso?
9. ¿Qué pasa exactamente cuando cada recurso llega a cero? ¿Muerte, penalización o evento especial?
10. ¿Se permite deuda?
11. ¿La comida es un solo número o hay tipos?
12. ¿Hay inventario u objetos (paraguas, tarjeta de transporte), o solo las cuatro variables?

Reglas y dificultad
13. ¿Cuánto azar toleran? ¿Una partida perdida debe sentirse justa o está bien que sea cruel?
14. ¿Hay niveles de dificultad?
15. ¿Qué tasa de victoria objetivo quieren para un jugador promedio?
16. ¿Habrá rejugabilidad por semilla, guardado de partida o un modo diario?

Técnicas
17. ¿En qué lenguaje y plataforma se implementa y quién escribe las pruebas?
18. ¿Cómo se manejará el contenido (eventos, textos)? ¿En código o en datos externos que se puedan editar sin programar?
19. ¿Necesitan varios idiomas?

Fuera de mi alcance (necesitan datos reales)
20. Costos de pasaje, tiempos de viaje y rutas reales. No los conozco con la precisión necesaria y no los inventaría. Si quieren realismo, hay que recolectarlos.

Si me dan las respuestas a las preguntas 4, 5, 8 y 9, puedo concretar una tabla de números y eventos para empezar a simular. Esas cuatro son las que más condicionan todo lo demás.
~~~~
