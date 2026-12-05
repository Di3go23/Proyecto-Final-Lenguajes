# Prompt común de P1 (anexo de la bitácora)

Texto del prompt usado en las entradas P1-01 a P1-05 de `DDR_P1_lexer.md`.
Herramienta: Claude Code (app de escritorio de Claude, pestaña Code). Modelo: Claude Opus 5.5 (`claude-opus-5-5`).
Fecha: 3 de diciembre de 2026.

Copiado sin cambios del registro de la sesión. Las viñetas y los símbolos que se ven desordenados
(por ejemplo en los operadores) ya venían así en el mensaje que se envió.

~~~~text
Desarrollo de la Parte 1: Analizador Léxico (LEXER) – Proyecto UTP Trail
Actúa como un desarrollador especializado en compiladores, analizadores léxicos y sintácticos, Python y PLY (Python Lex-Yacc). Necesito que desarrolles mi responsabilidad individual dentro del Proyecto Final de Lenguajes Formales, Autómatas y Compiladores de la Universidad Tecnológica de Panamá.
Tu objetivo es implementar de forma completa, funcional, organizada y documentada la PARTE 1: LEXER (ANALIZADOR LÉXICO) del proyecto UTP Trail.
No quiero solamente una explicación ni ejemplos aislados. Necesito que trabajes directamente sobre el repositorio, desarrolles los archivos correspondientes, ejecutes pruebas y compruebes que todo funciona.
1. CONTEXTO DEL PROYECTO
Repositorio oficial de GitHub:
https://github.com/Shazam15/Proyecto-Final-Lenguajes
Documentos de referencia:

* Proyecto Final - LFAC - 2026.pdf
* UTP Trail – Plan de trabajo del Proyecto Final.pdf

Primero, revisa cuidadosamente ambos documentos y todo el contenido disponible del repositorio.
No empieces a programar sin entender la estructura del proyecto, los acuerdos del equipo y los nombres oficiales de los tokens.
¿Qué es UTP Trail?
UTP Trail es un lenguaje específico de dominio (DSL) para un mini-RPG de texto inspirado en Oregon Trail.
El jugador debe recorrer 30 kilómetros desde su casa hasta la Universidad Tecnológica de Panamá, administrando:

* Salud.
* Energía.
* Dinero.
* Comida.
* Kilómetros recorridos.
* Día de viaje.

El lenguaje se implementará utilizando exclusivamente PLY para el análisis léxico y sintáctico.
Mi responsabilidad es P1: Lexer y tokens.
2. ALCANCE DE MI RESPONSABILIDAD
Debes concentrarte exclusivamente en el analizador léxico y los archivos que corresponden a mi rol.
Mis responsabilidades son:

1. Diseñar y documentar la tabla completa de tokens.
2. Identificar las palabras reservadas.
3. Definir los operadores aritméticos, relacionales y lógicos.
4. Reconocer números enteros.
5. Reconocer cadenas de texto entre comillas dobles.
6. Reconocer identificadores y nombres de variables.
7. Reconocer comentarios.
8. Ignorar espacios, tabulaciones y saltos de línea, manteniendo correctamente el conteo de líneas.
9. Detectar caracteres no válidos.
10. Reportar errores léxicos con línea y columna.
11. Continuar el análisis después de encontrar caracteres inválidos.
12. Probar el lexer con programas válidos e inválidos.
13. Preparar la documentación e instrucciones necesarias para ejecutar el lexer.

IMPORTANTE: El lexer solamente identifica y clasifica tokens. No debe comprobar si las instrucciones están correctamente ordenadas ni validar condiciones semánticas. Esas responsabilidades corresponden al parser y al análisis semántico.
3. RESPETAR LOS TOKENS OFICIALES DEL EQUIPO
El README del repositorio establece los siguientes nombres. Debes respetarlos exactamente, ya que los demás integrantes desarrollarán sus módulos utilizando esta misma interfaz.
Palabras reservadas

* SET
* AVANZAR
* DESCANSAR
* COMER
* COMPRAR
* TRABAJAR
* EVENTO
* MOSTRAR
* ESTADO
* IF
* THEN
* ELSE
* ENDIF
* REPEAT
* TIMES
* ENDREPEAT
* BEGIN
* END
* AND
* OR
* NOT
* TRUE
* FALSE

Otros tokens

* ID
* NUMERO
* CADENA
* MAS
* MENOS
* POR
* DIV
* ASIGNAR
* IGUAL
* DISTINTO
* MAYOR
* MENOR
* MAYORIGUAL
* MENORIGUAL
* LPAREN
* RPAREN
* PUNTOYCOMA

No cambies estos nombres ni agregues nombres alternativos sin justificar previamente por qué son necesarios y consultar los acuerdos del equipo.
Consideraciones importantes

* Las palabras reservadas deben reconocerse en mayúsculas.
* Los nombres de variables deben reconocerse como ID.
* Los nombres de eventos TRANQUE, LLUVIA y PARCIAL deben reconocerse como ID, NO como palabras reservadas.
* Las variables del juego salud, energia, dinero, comida, km y dia también deben reconocerse como ID.
* TRUE y FALSE deben reconocerse como palabras reservadas.
* Los números enteros deben generar NUMERO.
* Las cadenas entre comillas dobles deben generar CADENA.

Implementa correctamente la identificación de palabras reservadas mediante una regla de identificadores y un diccionario de reservadas, evitando que una palabra reservada termine identificada como ID.
4. OPERADORES Y SÍMBOLOS
Implementa los siguientes patrones:
Aritméticos

* 
   * → MAS
* 
   * → MENOS
* 
   * → POR
* / → DIV

Relacionales

* == → IGUAL
* != → DISTINTO
* 
→ MAYOR
* < → MENOR
* 
= → MAYORIGUAL
* <= → MENORIGUAL

Asignación y agrupación

* = → ASIGNAR
* ( → LPAREN
* ) → RPAREN
* ; → PUNTOYCOMA

Operadores lógicos

* AND
* OR
* NOT

Presta especial atención a los operadores de dos caracteres, como ==, !=, >= y <=, para evitar que se reconozcan incorrectamente como dos tokens diferentes.
5. COMENTARIOS Y ESPACIOS
El lenguaje UTP Trail admite dos formas de comentarios:

* Comentarios con #.
* Comentarios con //.

Ambos representan comentarios de una sola línea y deben ignorarse completamente durante el análisis léxico.
Ejemplos:
Este es un comentario
// Este también es un comentario
SET porcion = 2; # comentario al final de la instrucción
El lexer debe ignorar:

* Espacios.
* Tabulaciones.
* Saltos de línea como tokens.

Sin embargo, debe actualizar correctamente el número de línea cada vez que encuentre un salto de línea.
Los comentarios tampoco deben interferir con el conteo de líneas.
6. IMPLEMENTACIÓN DEL ARCHIVO lexer.py
Desarrolla el archivo:
codigo/lexer.py
Utiliza exclusivamente PLY 3.11 para implementar el analizador léxico.
El código debe:

* Estar organizado y ser fácil de comprender.
* Tener nombres de funciones y variables claros.
* Incluir comentarios explicativos en español.
* Declarar correctamente la lista tokens.
* Definir todas las reglas léxicas necesarias.
* Reconocer palabras reservadas.
* Reconocer identificadores.
* Reconocer números y cadenas.
* Ignorar comentarios y espacios.
* Contabilizar correctamente las líneas.
* Permitir obtener la columna de cada token.
* Proporcionar una interfaz sencilla para que parser.py pueda utilizar el lexer posteriormente.

Implementa una función reutilizable para obtener la columna de un token a partir de su posición en el código fuente.
La columna debe comenzar en 1 y calcularse correctamente incluso cuando existan varias líneas.
No confundas el número de línea con la posición absoluta del carácter dentro del archivo.
7. MANEJO DE ERRORES LÉXICOS
Esta parte es especialmente importante.
Cuando el lexer encuentre un carácter que no pertenece al lenguaje, debe mostrar un mensaje comprensible que incluya:

* Tipo de error: léxico.
* Número de línea.
* Número de columna.
* Carácter inválido encontrado.

Ejemplo de salida esperada:
[Error léxico] línea 3, col 8: carácter no reconocido '@'
Después de detectar el error, el lexer debe avanzar al siguiente carácter y continuar analizando el resto del programa.
No debe detener toda la ejecución por encontrar un solo carácter inválido.
Ejemplo:
SET porcion = 2;
AVANZAR @ 5;
COMER 1;
En este caso, debe identificar el carácter @ como inválido y continuar reconociendo los tokens posteriores.
Evita errores comunes de PLY, especialmente implementar t_error sin avanzar la posición del lexer.
También comprueba que el conteo de líneas y columnas siga siendo correcto después de varios errores.
8. COMPATIBILIDAD CON EL PARSER
Mi compañero P2 desarrollará parser.py y utilizará los nombres de tokens definidos por el equipo.
Por eso:

* No modifiques los nombres oficiales.
* No implementes reglas gramaticales.
* No crees un parser alternativo.
* No introduzcas dependencias innecesarias.
* Expón una interfaz que permita al parser utilizar el lexer.
* Mantén disponibles los atributos value, lineno y lexpos de los tokens.
* Facilita la obtención de la columna para los mensajes de error.

Antes de finalizar, explica cómo debe importar y utilizar parser.py el lexer.
No modifiques el trabajo de P2 ni de los demás integrantes.
9. PRUEBAS OBLIGATORIAS
Crea pruebas suficientes para demostrar que el lexer reconoce correctamente todas las categorías de tokens.
Incluye casos para:
Prueba 1: Comandos básicos
SET porcion = 2;
AVANZAR 5;
DESCANSAR;
COMER 2;
COMPRAR 3;
TRABAJAR 2;
EVENTO TRANQUE;
MOSTRAR "Hola UTP";
ESTADO;
Prueba 2: Estructuras de control
IF energia < 50 THEN
DESCANSAR;
ELSE
TRABAJAR 2;
ENDIF
REPEAT 3 TIMES
AVANZAR 5;
ENDREPEAT
BEGIN
COMER 1;
DESCANSAR;
END
Prueba 3: Operadores
SET resultado = (5 + 3) * 2;
IF resultado >= 10 AND resultado != 15 THEN
MOSTRAR "Correcto";
ENDIF
Prueba 4: Booleanos e identificadores
SET activo = TRUE;
SET terminado = FALSE;
MOSTRAR salud;
MOSTRAR energia;
MOSTRAR dinero;
MOSTRAR comida;
MOSTRAR km;
MOSTRAR dia;
Prueba 5: Comentarios
Comentario inicial
SET porcion = 2; // Comentario al final
// Comentario completo
AVANZAR 5;
Prueba 6: Errores léxicos
SET porcion = 2;
AVANZAR @ 5;
COMER $;
MOSTRAR "Hola";
DESCANSAR;
Comprueba que los caracteres inválidos se reporten con sus respectivas líneas y columnas y que el análisis continúe.
Pruebas adicionales
Agrega casos para:

* Cadenas vacías.
* Cadenas con espacios.
* Identificadores con números.
* Operadores consecutivos.
* Varios errores léxicos en un mismo programa.
* Comentarios al final de una instrucción.
* Archivos con varias líneas en blanco.

No te limites a crear las pruebas: ejecútalas y comprueba los resultados.
10. MODO DEBUG
Mi parte debe permitir mostrar claramente la secuencia de tokens que genera el lexer.
La integración final del proyecto utilizará:
python3 main.py programa.dsl --debug
El modo debug general debe mostrar los tokens generados, el AST y los mensajes semánticos, según la integración que realizará P3.
No modifiques main.py si todavía pertenece al trabajo de otro integrante.
Mientras tanto, implementa una forma de probar el lexer de manera independiente, por ejemplo:
python3 lexer.py programa.dsl
o una opción --debug que permita visualizar:

* Tipo de token.
* Valor.
* Línea.
* Columna.

Ejemplo ilustrativo:
LexToken(SET,'SET',1,0)
LexToken(ID,'porcion',1,4)
LexToken(ASIGNAR,'=',1,12)
LexToken(NUMERO,2,1,14)
LexToken(PUNTOYCOMA,';',1,15)
La salida debe permitir verificar visualmente que los tokens se están generando correctamente.
11. ARCHIVOS Y ENTREGABLES DE MI PARTE
Trabaja respetando la estructura oficial del proyecto.
Mi responsabilidad incluye:
1. codigo/lexer.py
Implementación completa del analizador léxico.
2. codigo/README.md
Debe explicar:

* Qué es el lexer.
* Cómo está implementado.
* Qué tokens reconoce.
* Cómo se ejecuta.
* Cómo se realizan las pruebas.
* Cómo se utiliza desde parser.py.
* Versión de Python utilizada.
* Versión de PLY utilizada.

3. codigo/run
Prepara o adapta el script ejecutable según los acuerdos del proyecto, sin romper la ejecución general que realizará main.py.
4. codigo/ply/
Incluye PLY 3.11 de manera local, siguiendo el requisito del proyecto. No inventes una copia de la biblioteca: utiliza una distribución real y verifica que se pueda importar correctamente.
5. Documentación de tokens
Prepara una tabla completa que pueda incorporarse al informe técnico con estas columnas:

* Nombre del token.
* Descripción.
* Patrón o expresión regular.
* Ejemplo.

Incluye tablas separadas para palabras reservadas y operadores.
Puedes crear un documento Markdown independiente llamado LEXER.md para facilitar que el equipo incorpore esta información al informe.
6. Pruebas
Organiza las pruebas del lexer sin interferir con los archivos .dsl que está creando P5.
12. DOCUMENTACIÓN Y BITÁCORA
Mi responsabilidad también incluye contribuir a la documentación del uso de IA.
Prepara una plantilla de entrada para la bitácora DDR relacionada con el diseño del lexer.
Debe incluir:

* ID y fecha.
* Decisión tomada.
* Alternativas consideradas.
* Prompt utilizado.
* Herramienta y modelo de IA.
* Resumen de la respuesta.
* Criterio de decisión.
* Verificación mediante pruebas.
* Revisión de si la IA acertó o se equivocó.

IMPORTANTE: No inventes decisiones, resultados de pruebas ni errores de IA que no hayan ocurrido realmente. Deja los campos pendientes cuando no exista evidencia.
También prepara la información técnica que necesito para el Anexo A, relacionada con mi responsabilidad, sin inventar reflexiones personales.
13. RESTRICCIONES IMPORTANTES
Respeta estrictamente estas condiciones:

1. Utilizar Python 3.10 o superior.
2. Utilizar exclusivamente PLY 3.11 para el análisis léxico.
3. No utilizar Lark, SLY, ANTLR, Regex externas como sustituto de PLY ni otras bibliotecas de análisis.
4. No implementar el parser.
5. No implementar el AST.
6. No implementar el análisis semántico.
7. No implementar el intérprete.
8. No modificar archivos de otros integrantes sin autorización.
9. No cambiar los nombres oficiales de los tokens.
10. No agregar funcionalidades innecesarias.
11. No entregar código que no haya sido probado.
12. No eliminar archivos existentes sin justificación.

Antes de modificar el repositorio:

* Examina su estructura.
* Identifica los archivos existentes.
* Comprueba qué partes ya están desarrolladas.
* Identifica posibles conflictos con los acuerdos del equipo.

Si el repositorio tiene archivos de otros integrantes, respétalos.
Si necesitas realizar algún cambio fuera de mi responsabilidad para conseguir compatibilidad, explícame primero cuál es el cambio y por qué es necesario.
14. VERIFICACIÓN FINAL
Antes de considerar terminada mi parte, realiza una auditoría completa.
Comprueba:

* Que todos los tokens oficiales estén implementados.
* Que las palabras reservadas no se confundan con identificadores.
* Que TRANQUE, LLUVIA y PARCIAL sean ID.
* Que los operadores de dos caracteres se reconozcan correctamente.
* Que los comentarios se ignoren.
* Que los espacios no generen tokens.
* Que los saltos de línea se contabilicen correctamente.
* Que las columnas sean correctas.
* Que los errores léxicos no detengan el análisis.
* Que PLY funcione desde la carpeta local ply/.
* Que las pruebas válidas e inválidas produzcan los resultados esperados.
* Que parser.py pueda utilizar posteriormente el lexer.

Al finalizar, entrégame un resumen con:

1. Archivos creados y modificados.
2. Funcionalidades implementadas.
3. Tabla de tokens completa.
4. Pruebas ejecutadas y resultados reales.
5. Errores encontrados y correcciones realizadas.
6. Comandos para ejecutar el lexer.
7. Instrucciones para integrar mi parte con parser.py.
8. Aspectos pendientes que dependen de otros integrantes.
9. Decisiones que debo registrar en la bitácora.
10. Explicación de los fragmentos más importantes del código para poder defenderlos oralmente.

CRITERIO FINAL:
No quiero que simplemente generes un lexer que parezca funcionar. Quiero un analizador léxico correctamente implementado en PLY, compatible con los acuerdos de UTP Trail, probado con casos reales y suficientemente documentado para que pueda explicarlo durante la defensa del proyecto.
Prioriza la compatibilidad con el trabajo de mis compañeros, la claridad del código y el cumplimiento exacto de los documentos oficiales.
~~~~
