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

**Funciones que llama `main.py`** (propuesta de P3, integrada el jueves 3):

- `semantica.analizar(arbol)`: devuelve la lista de mensajes `[Error semántico] línea L, col C: …`, vacía si no hay errores. No imprime nada.
- `interprete.ejecutar(arbol)`: imprime la simulación.

Los campos de cada nodo están en `codigo/ast_nodos.py` y en `documentacion/AST.md`.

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

## 6. Cómo contribuir al repo (fork + pull request)

El repositorio original es de **Samuel Díaz (P2)** y es público, así que nadie necesita invitación ni permisos. Cada integrante trabaja en una copia propia (un *fork*) y envía sus cambios con un *pull request* (PR). Solo el dueño une los PR a `main`, después de que otra persona los revise.

- **Repo original:** `https://github.com/Shazam15/Proyecto-Final-Lenguajes`
- **Tu fork:** `https://github.com/<tu-usuario>/Proyecto-Final-Lenguajes`

### 6.1 Configuración inicial (una sola vez, hoy miércoles 2)

1. **Ten listo Git y GitHub.** Crea una cuenta en GitHub si no tienes e instala Git. Después configura tu nombre y correo (son los que aparecen en tus commits):
   ```
   git config --global user.name "Tu Nombre"
   git config --global user.email "tu-correo@ejemplo.com"
   ```
2. **Haz el fork.** Abre el repo original en GitHub, pulsa **Fork** (arriba a la derecha) y luego **Create fork**. Ahora tienes tu propia copia en `github.com/<tu-usuario>/Proyecto-Final-Lenguajes`.
3. **Clona tu fork** en tu computadora:
   ```
   git clone https://github.com/<tu-usuario>/Proyecto-Final-Lenguajes.git
   cd Proyecto-Final-Lenguajes
   ```
4. **Conecta tu copia con el original.** Así puedes traer los cambios de los demás. `origin` es tu fork y `upstream` es el repo de Samuel:
   ```
   git remote add upstream https://github.com/Shazam15/Proyecto-Final-Lenguajes.git
   git remote -v
   ```
   Deben aparecer 4 líneas: dos de `origin` y dos de `upstream`.

### 6.2 Cada vez que vas a trabajar

1. **Trae lo último del repo original** a tu `main`:
   ```
   git checkout main
   git pull upstream main
   git push origin main
   ```
   Desde la web también puedes pulsar **Sync fork** en la página de tu fork y luego hacer `git pull` en tu computadora.
2. **Entra a tu rama de trabajo.** Nunca trabajes directo en `main`.
   - La primera vez, la creas: `git checkout -b p1-lexer`
   - Las siguientes veces, entras y la actualizas: `git checkout p1-lexer` y luego `git merge main`

   Usa el nombre de rama de tu rol: `p1-lexer`, `p2-parser`, `p3-ast`, `p4-semantica` o `p5-simulacion`.
3. **Trabaja y guarda tus cambios** con commits pequeños y frecuentes. Escribe mensajes en español que digan qué cambió:
   ```
   git add codigo/lexer.py
   git commit -m "lexer: agrega tokens de comparación"
   ```
4. **Sube tu rama a tu fork:**
   ```
   git push origin p1-lexer
   ```

### 6.3 Abrir el pull request

1. Entra a tu fork en GitHub. Aparece un aviso amarillo con el botón **Compare & pull request**; púlsalo. Si no aparece, ve a la pestaña **Pull requests**, luego **New pull request** y después **compare across forks**.
2. Revisa que la dirección sea correcta:
   - **base:** `Shazam15/Proyecto-Final-Lenguajes`, rama `main`
   - **head:** `<tu-usuario>/Proyecto-Final-Lenguajes`, tu rama (`p1-lexer`)
3. Escribe un título corto (`Lexer con tokens y errores léxicos`). En la descripción pon:
   - qué hace el cambio;
   - cómo lo probaste (qué programas de `pruebas/` corriste);
   - el ID de la entrada del DDR relacionada, si la hay.
4. Pulsa **Create pull request** y avisa por WhatsApp a quien te revisa.

### 6.4 Revisión y unión

1. **Revisa el compañero asignado:** P1 revisa a P2, P2 a P3, P3 a P4, P4 a P5 y P5 a P1. En el PR abre **Files changed**, lee el código y deja comentarios. Si está bien, escribe un comentario con «Revisado, se puede unir». Esta revisión también sirve para preparar la defensa.
2. **Si te piden cambios**, corrígelos en la misma rama, haz commit y vuelve a subir con `git push origin p1-lexer`. El PR se actualiza solo; no abras otro.
3. **Samuel une el PR** con **Merge pull request** cuando ya tenga el «Revisado». Sus propios PR los revisa P1 antes de unirlos.
4. **Después de la unión**, todos actualizan su `main` (paso 1 de 6.2) para tener el código nuevo.

### 6.5 Si GitHub dice que hay conflictos

Hay un conflicto cuando otra persona cambió las mismas líneas que tú. Para resolverlo, en tu computadora:

1. `git checkout p1-lexer` y luego `git pull upstream main`
2. Abre los archivos que Git marque como conflicto. Busca los bloques entre `<<<<<<<` y `>>>>>>>`, deja la versión correcta y borra las marcas.
3. `git add <archivo>`, luego `git commit -m "resuelve conflicto con main"` y luego `git push origin p1-lexer`

Si no estás seguro de qué versión dejar, pregúntale en el grupo a quien escribió la otra parte antes de borrar nada.

### 6.6 Reglas

- Haz un PR por cada parte que funcione; no esperes al viernes para enviar todo junto.
- Antes de abrir un PR, corre los 10 programas de `pruebas/` y confirma que no rompiste nada.
- Después del viernes a las 10 pm solo se unen PR que corrigen errores.
- No subas archivos generados: `__pycache__/`, `parser.out`, `parsetab.py` y `.DS_Store`. El `.gitignore` del repo ya los excluye.
- Los archivos Word (informe, bitácora, reflexiones) se editan en OneDrive o Teams, porque Git no puede combinar cambios en Word. Samuel sube la versión final el domingo.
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
