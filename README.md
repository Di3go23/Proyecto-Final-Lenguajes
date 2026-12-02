# UTP Trail

Proyecto Final de Lenguajes Formales, Autómatas y Compiladores (1IL-143), UTP, 2do semestre 2026.

UTP Trail es un lenguaje específico de dominio (DSL) para un mini-RPG de texto inspirado en Oregon Trail. Un estudiante viaja 30 km desde su casa hasta la UTP y administra su salud, energía, dinero y comida. El analizador se construye solo con PLY: lexer, parser, AST, validación semántica y simulación.

- **Sistema del enunciado:** «Reglas de activación para un juego RPG».
- **Entrega interna:** domingo 6 de diciembre, 8 pm, en Teams.
- **Plazo oficial:** lunes 7 de diciembre, 11:59 pm. Ese día es solo colchón.

---

## 1. El lenguaje

La versión es lo más simple posible: 9 comandos, las 3 estructuras obligatorias y 4 validaciones semánticas. No hay aleatoriedad, gráficos ni partidas guardadas.

**Estado inicial:** Día 1, Km 0/30, Salud 100, Energía 100, Dinero $20, Comida 10.
**Se gana** al llegar a 30 km. **Se pierde** si la salud llega a 0.

| Comando | Ejemplo | Efecto |
| --- | --- | --- |
| `SET` | `SET porcion = 2;` | Declara o cambia una variable |
| `AVANZAR` | `AVANZAR 5;` | Km +5, Energía −2 por km, Comida −1 |
| `DESCANSAR` | `DESCANSAR;` | Energía +30 (máx. 100), Día +1 |
| `COMER` | `COMER 2;` | Comida −2, Salud +5 por unidad (máx. 100) |
| `COMPRAR` | `COMPRAR 3;` | Comida +3, Dinero −$2 por unidad |
| `TRABAJAR` | `TRABAJAR 2;` | Dinero +$5 por hora, Energía −5 por hora |
| `EVENTO` | `EVENTO TRANQUE;` | TRANQUE: Día +1 · LLUVIA: Salud −10 · PARCIAL: Energía −20 |
| `MOSTRAR` | `MOSTRAR "Hola UTP";` | Imprime un texto o una expresión |
| `ESTADO` | `ESTADO;` | Imprime la línea de estado completa |

- **Estructuras:** `IF … THEN … ELSE … ENDIF`, `REPEAT n TIMES … ENDREPEAT`, `BEGIN … END`.
- **Expresiones:** `+ - * /` y paréntesis; `== != > < >= <=`; `AND OR NOT`.
- **Literales:** enteros, cadenas entre comillas dobles, `TRUE` y `FALSE`.
- **Comentarios:** `#` y `//` (hasta el fin de la línea).
- **Variables del juego**, ya declaradas y de solo lectura en expresiones: `salud`, `energia`, `dinero`, `comida`, `km`, `dia`.
- **Nombres de eventos** (`TRANQUE`, `LLUVIA`, `PARCIAL`): llegan como `ID`, no como palabras reservadas. Un evento inexistente es un error semántico.

**Validaciones semánticas:**

1. Variable no declarada (`MOSTRAR gasolina;` sin un `SET` previo).
2. Tipos incompatibles (`"hola" + 5`, o una condición de `IF` que no es booleana).
3. Argumento obligatorio y positivo (`AVANZAR;`, `AVANZAR -3;`, `REPEAT 0 TIMES`).
4. Límites del juego (`SET salud = 150;`, `EVENTO TERREMOTO;`).

**Formato de todos los errores:**

```
[Error léxico|sintáctico|semántico] línea L, col C: mensaje claro
```

El análisis no se detiene en el primer error: reporta todos los que encuentre.

**Programa de ejemplo:**

```
# Primer día rumbo a la UTP
SET porcion = 2;
COMPRAR 3;
REPEAT 3 TIMES
  AVANZAR 5;
ENDREPEAT
COMER porcion;
IF energia < 50 THEN
  DESCANSAR;
ELSE
  BEGIN
    TRABAJAR 2;
    EVENTO TRANQUE;
  END
ENDIF
ESTADO;  // muestra el estado final
```

---

## 2. Acuerdos de interfaz (se congelan el miércoles 2)

Estos nombres permiten que cada persona programe en paralelo sin esperar a las demás. **No se cambian sin avisar al grupo.**

**Tokens** (`lexer.py`):

- Reservadas: `SET AVANZAR DESCANSAR COMER COMPRAR TRABAJAR EVENTO MOSTRAR ESTADO IF THEN ELSE ENDIF REPEAT TIMES ENDREPEAT BEGIN END AND OR NOT TRUE FALSE`
- Otros: `ID NUMERO CADENA MAS MENOS POR DIV ASIGNAR IGUAL DISTINTO MAYOR MENOR MAYORIGUAL MENORIGUAL LPAREN RPAREN PUNTOYCOMA`

**Nodos del AST** (`ast_nodos.py`): todos guardan `linea` y `columna`.

- Programa y bloques: `Programa`, `Bloque`
- Comandos: `Asignar`, `Avanzar`, `Descansar`, `Comer`, `Comprar`, `Trabajar`, `Evento`, `Mostrar`, `Estado`
- Control de flujo: `Si`, `Repetir`
- Expresiones: `BinOp`, `UnOp`, `Numero`, `Cadena`, `Booleano`, `Variable`

**Flujo de `main.py`:** leer el archivo → lexer → parser (devuelve `Programa`) → `semantica.py` recorre el árbol → si no hay errores, `interprete.py` lo recorre otra vez y simula.

---

## 3. Roles y responsabilidades

Cada persona programa su parte, la documenta, la presenta en el video y la defiende. En la defensa, cualquiera puede ser preguntado sobre cualquier parte.

| Persona | Rol | Código | Documentos | En el video | Reflexión (pregunta) |
| --- | --- | --- | --- | --- | --- |
| P1: _(Diego Arredondo)_ | Lexer y tokens + Bitácora e IA | `lexer.py`, `README.md` de `codigo/`, `run`, carpeta `ply/` | Tablas de tokens del informe; Anexo A; consolidar `bitacora_ddr.docx` y `declaracion_ia.docx` | El lenguaje, los tokens con `--debug` y una decisión tomada con IA | 1. ¿Qué prompts funcionaron y cuáles no? |
| P2: _(Samuel Díaz)_ | Gramática y precedencia | `parser.py`: reglas, precedencia, else colgante, recuperación de errores | GLC en EBNF del informe; Anexo C | La gramática y un conflicto resuelto | 2. ¿En qué momento la IA se equivocó y cómo lo detectaste? |
| P3: _(nombre)_ | AST y recorrido | `ast_nodos.py`, armado del AST en el parser, `main.py`, `--debug` | Sección del AST con captura; Anexo D con ANTLR (opcional) | El árbol impreso y las dos pasadas | 5. ¿Qué decisión de diseño tomarías distinto hoy? |
| P4: _(nombre)_ | Semántica | `semantica.py`: tabla de símbolos, 4 validaciones, mensajes de error | Sección de validaciones; Anexo B; armar `informe_tecnico.docx` | Las validaciones y los errores con línea y columna | 3. ¿Qué sugerencia de la IA cambiaste o rechazaste, y por qué? |
| P5: _(nombre)_ | Simulación y pruebas | `interprete.py` y los 10 programas `.dsl` | Sección de pruebas con capturas; editar y subir el video; `video.txt` | Una partida simulada y los programas inválidos | 4. ¿Qué aprendiste que no habrías aprendido si la IA lo hacía todo? |

**Lo que hacen todos:**

- Escribir al menos 2 entradas de la bitácora (DDR) sobre sus propias decisiones, el mismo día en que las toman.
- Escribir su reflexión de 1 página en primera persona, **sin IA**.
- Leer el código de los demás antes del sábado.
- Firmar la declaración de IA y llenar la autoevaluación (porcentaje de cada compañero y 3 líneas de justificación).

---

## 4. Cronograma

| Día | Hito | P1 · Lexer | P2 · Parser | P3 · AST | P4 · Semántica | P5 · Simulación |
| --- | --- | --- | --- | --- | --- | --- |
| Mar 1 (noche) | Arranque | Reunión de todos: aprobar el plan, asignar nombres y crear el repo | | | | |
| Mié 2 | Lenguaje congelado | Tabla de tokens; `lexer.py` imprime tokens | EBNF y precedencia; Anexo C | `ast_nodos.py` | Tabla de símbolos y lista de validaciones; Anexo B | Los 10 programas `.dsl` |
| Jue 3 | Núcleo programado | `README`, `run`, `ply/`; Anexo A | `parser.py` completo y sin conflictos | AST en las reglas + `--debug` | `semantica.py` | `interprete.py` |
| Vie 4 | Integración | Errores léxicos con línea y columna | Recuperación de errores | `main.py` une las dos pasadas | Pulir los mensajes | Correr las 10 pruebas y tomar capturas |
| Sáb 5 | Documentos y grabación | DDR y declaración de IA | Sección GLC | Sección AST; Anexo D (opcional) | Armar el informe (recibe secciones a las 4 pm) | Sección de pruebas y guion del video |
| Dom 6 | Entrega | Armar el .zip y subirlo a las 8 pm | Probar el .zip en otra compu | Probar el .zip en otra compu | Cerrar el informe | Editar y subir el video (mediodía) |

**Fechas límite para todos:**

- **Viernes 4, 10 pm:** se congela el código.
- **Sábado 5, 9 pm:** cada uno entrega su reflexión, sus entradas del DDR y su segmento de video grabado.
- **Domingo 6:** ensayo de defensa de 30 min con preguntas cruzadas.

---

## 5. Estructura del repositorio

Sigue la estructura exacta que pide el enunciado para el .zip:

```
.
├── README.md               ← este archivo (organización del equipo)
├── informe_tecnico.docx    ← secciones 1 a 6 + anexos A, B, C (y D)
├── bitacora_ddr.docx       ← mínimo 6 entradas
├── declaracion_ia.docx     ← firmada por los 5
├── video.txt               ← enlace al video (7 a 15 min)
├── codigo/
│   ├── lexer.py
│   ├── parser.py
│   ├── ast_nodos.py
│   ├── semantica.py
│   ├── interprete.py
│   ├── main.py
│   ├── run
│   ├── README.md           ← instrucciones de ejecución y versión de Python
│   └── ply/                ← copia local de PLY 3.11
├── pruebas/
│   ├── validos/            ← 5 programas .dsl correctos
│   └── invalidos/          ← 5 programas con errores léxicos, sintácticos y semánticos
├── reflexiones/            ← una página por integrante
└── anexo_D_antlr/          ← extensión opcional
```

**Cómo se ejecuta** (requiere Python 3.10 o superior; no hace falta instalar nada porque PLY va incluido):

```
cd codigo
python3 main.py ../pruebas/validos/01_basico.dsl
python3 main.py ../pruebas/validos/01_basico.dsl --debug   # tokens, AST y mensajes semánticos
./run ../pruebas/validos/01_basico.dsl
```

---

## 6. Cómo contribuir al repo

**Ramas.** Cada persona trabaja en su propia rama y nunca directo en `main`:

| Rama | Dueño |
| --- | --- |
| `p1-lexer` | P1 |
| `p2-parser` | P2 |
| `p3-ast` | P3 |
| `p4-semantica` | P4 |
| `p5-simulacion` | P5 |

**Flujo de trabajo:**

1. Antes de empezar, actualiza tu rama con lo último de `main` (`git pull origin main`).
2. Haz commits pequeños y frecuentes, con mensajes en español que digan qué cambió. Ejemplo: `lexer: agrega tokens de comparación`.
3. Cuando una parte funcione, sube tu rama y abre un pull request hacia `main`.
4. **Otra persona revisa el pull request antes de unirlo.** Esta revisión cruzada sirve para preparar la defensa. Orden sugerido: P1 revisa a P2, P2 a P3, P3 a P4, P4 a P5 y P5 a P1.
5. Después del viernes a las 10 pm solo se unen correcciones de errores.

**Reglas:**

- Antes de abrir un pull request, corre los 10 programas de `pruebas/` y confirma que no rompiste nada.
- No subas archivos generados: `__pycache__/`, `parser.out`, `parsetab.py` y `.DS_Store`.
- Los archivos Word (informe, bitácora, reflexiones) se editan en OneDrive o Teams, porque Git no puede combinar cambios en Word. Al repo solo se sube la versión final el domingo.
- Ningún código generado con IA entra si su dueño no lo puede explicar. Cada uso de IA que influya en una decisión queda registrado en la bitácora.
- No se copian gramáticas ni código de otros equipos o repositorios sin citar la fuente.

**Entradas de la bitácora (DDR):** cada entrada lleva ID y fecha, la decisión, al menos dos alternativas, el uso de IA (prompt, herramienta y resumen de la respuesta), el criterio de decisión, cómo se verificó y si la IA acertó. Al menos 2 entradas del equipo deben ser casos donde la IA se equivocó.

**Comunicación:** revisión de 10 min por WhatsApp todas las noches a las 9 pm: qué terminé, qué sigue y qué me bloquea.

---

## 7. Video (≈ 11 min)

Cada persona graba su parte el sábado (pantalla y cámara, en Teams o Zoom). P5 une los segmentos el domingo y sube el video a YouTube como «no listado», porque Teams no acepta archivos de más de 20 MB.

1. **P1 (2 min):** qué es UTP Trail, los comandos y los tokens con `--debug`.
2. **P2 (2 min):** la gramática, la precedencia y el else colgante.
3. **P3 (2 min):** el AST impreso y por qué hay dos pasadas.
4. **P4 (2 min):** las 4 validaciones, con programas inválidos.
5. **P5 (2 min):** una partida completa y la recuperación de varios errores.
6. **P1 (1 min):** una decisión tomada con ayuda de IA y cómo se verificó.

---

## 8. Checklist de entrega (domingo 6)

- [ ] `codigo/` corre con `python3 main.py programa.dsl` y con `./run programa.dsl`
- [ ] `--debug` muestra los tokens, el AST y los mensajes semánticos
- [ ] 5 programas válidos y 5 inválidos, con su salida capturada en el informe
- [ ] Carpeta `ply/` incluida y `codigo/README.md` con la versión de Python
- [ ] `informe_tecnico.docx` con los anexos A, B y C y la captura de un AST
- [ ] `bitacora_ddr.docx` con al menos 6 entradas (2 donde la IA se equivocó)
- [ ] 5 reflexiones en `reflexiones/`
- [ ] `declaracion_ia.docx` firmada por los 5
- [ ] `video.txt` con el enlace, probado en una ventana de incógnito
- [ ] El .zip se llama `lab_final_LFAC_<grupo>.zip` y se probó en otra computadora
