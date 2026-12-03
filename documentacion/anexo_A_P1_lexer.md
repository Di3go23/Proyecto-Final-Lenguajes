# Anexo A: insumos técnicos del lexer (P1)

El Anexo A del enunciado es la **ficha de análisis de la tarea** (fase Assess): subtareas con
semáforo, justificación, riesgos con mitigación y dos prompts de reconocimiento.
Este archivo reúne la parte técnica que corresponde al lexer. **No contiene reflexiones
personales**: las clasificaciones son una propuesta que el equipo debe aprobar, y lo marcado
como [PENDIENTE] solo lo puede completar el equipo.

## 1. Subtareas del lexer y semáforo propuesto

Criterio del enunciado: verde = la IA acelera sin restar aprendizaje; amarillo = útil pero exige
verificación; rojo = la IA solo se consulta o explica.

| Subtarea | Semáforo propuesto | Justificación técnica |
| --- | --- | --- |
| Lista de tokens y nombres | Rojo | Es un acuerdo del equipo (README, sección 2); la IA no debe cambiarlo. |
| Patrones de operadores y símbolos | Amarillo | Hay que entender cómo PLY ordena las reglas de cadena (por longitud) para justificar que `==` no se parta. |
| Palabras reservadas vs. `ID` | Amarillo | Error típico de la IA citado en el enunciado (ejercicio 1 de calibración): `t_ID` antes de las reservadas. |
| Comentarios `#` y `//` | Amarillo | Detalle de PLY: `#` debe escaparse por `re.VERBOSE`; `//` debe probarse antes que `DIV`. |
| Conteo de líneas y columnas | Amarillo | PLY no calcula columnas; hay que entender `lexpos`. La IA se equivocó en un valor esperado (DDR P1-03). |
| `t_error` y recuperación | Amarillo | Error típico citado en el enunciado: `t_error` que no avanza el índice. |
| Casos de prueba del lexer | Verde | Generar casos límite acelera el trabajo; los resultados se comprueban ejecutándolos. |
| Redacción de mensajes de error y README | Verde | El formato ya está fijado por el equipo. |

[PENDIENTE: el equipo aprueba o cambia estas clasificaciones.]

## 2. Riesgos del uso de IA en el lexer y mitigación

Los riesgos 1 a 3 se observaron realmente en la sesión del 3 de diciembre (ver el DDR).
El 4 y el 5 son riesgos conocidos de PLY que el código evita y las pruebas comprueban.

| # | Riesgo | Qué pasó / por qué importa | Mitigación aplicada |
| --- | --- | --- | --- |
| 1 | La IA supone un comportamiento de PLY que no existe | Supuso que todos los tokens tienen `tok.lexer`; el lexer se cayó con `AttributeError` (DDR P1-02). | Ejecutar el código en cuanto se escribe y comprobar contra el código fuente de `ply/lex.py`. |
| 2 | Las pruebas generadas por la IA tienen valores esperados incorrectos | Un valor esperado de columna estaba mal (DDR P1-03). | Ante un fallo, recontar a mano antes de cambiar el código. |
| 3 | La IA cambia la interfaz acordada | Romper los nombres de tokens rompe el parser de P2. | Una prueba compara `tokens` con la lista exacta del README (`test_nombres_oficiales_de_tokens`). |
| 4 | Palabras reservadas reconocidas como `ID`, o `ENDIF` partido en `END IF` | Defecto típico del enunciado. | Diccionario de reservadas dentro de `t_ID`; prueba `test_reservadas_no_se_confunden_con_id`. |
| 5 | `t_error` sin `skip(1)` | El lexer se queda en el mismo carácter para siempre. | `t.lexer.skip(1)`; pruebas con varios errores seguidos (`$$`). |

## 3. Datos técnicos para citar

- PLY 3.11, copiado sin modificar del wheel oficial de PyPI `ply-3.11-py2.py3-none-any.whl`
  (SHA-256 `096f9b8350b65ebd2fd1346b12452efe5b9607f7482813ffca50c22722a807ce`).
  Archivos: `__init__.py`, `lex.py`, `yacc.py`, `cpp.py`, `ctokens.py`, `ygen.py`.
- Python 3.12.10 en Windows 11. Las 33 pruebas también pasaron con Python 3.9, así que no se usa nada exclusivo de versiones nuevas.
- 40 tokens (23 reservadas y 17 de otro tipo). Tablas completas en `LEXER.md`.
- Pruebas: `codigo/test_lexer.py`, 33 pruebas, todas correctas al 3 de diciembre de 2026.

## 4. Prompts de reconocimiento (requisito del Anexo A)

El enunciado pide «una primera exploración con dos prompts de reconocimiento del problema
(qué sabe y qué no sabe la IA sobre PLY y sobre el dominio elegido)». En la sesión del 3 de
diciembre no se hizo ese ejercicio: el prompt usado fue de implementación.

[PENDIENTE: realizar y registrar los dos prompts de reconocimiento. Ideas de preguntas, sin respuesta registrada:
1) «¿En qué orden prueba PLY las reglas de tokens definidas como función y como cadena?»;
2) «¿Qué es Oregon Trail y qué recursos administra el jugador?».]
