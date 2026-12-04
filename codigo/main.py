# -----------------------------------------------------------------------------
# main.py - Punto de entrada de UTP Trail (Parte 3, P3)
#
#     python3 main.py programa.dsl [--debug]
#     ./run programa.dsl [--debug]
#
# Flujo (sección 6.4.7 del enunciado):
#   1. lexer + parser  -> árbol (nodo Programa). Si hay errores léxicos o
#                         sintácticos, se reportan y el programa se detiene.
#   2. Primera pasada  -> semantica.analizar(arbol): revisa el árbol sin
#                         ejecutarlo y devuelve la lista de errores.
#   3. Segunda pasada  -> interprete.ejecutar(arbol): solo si la semántica no
#                         encontró errores. Recorre el MISMO árbol y simula.
#
# Con --debug se muestran además los tokens, el AST indentado y el resultado
# de la semántica.
#
# Interfaz que se espera de los otros módulos (propuesta de P3):
#   - semantica.analizar(arbol) -> lista de mensajes ya formateados
#     ("[Error semántico] línea L, col C: ..."), vacía si no hay errores.
#     No imprime nada: main.py imprime los mensajes.
#   - interprete.ejecutar(arbol) -> imprime la simulación de la partida.
#
# Códigos de salida: 0 sin errores, 1 con errores, 2 si no se pudo leer el archivo.
# -----------------------------------------------------------------------------

import argparse
import io
import sys
from contextlib import redirect_stdout
from pathlib import Path

from lexer import imprimir_tokens
from parser import analizar as analizar_sintaxis
from ast_nodos import formatear_ast


def titulo(texto):
    print(f"\n=== {texto} ===")


def importar_opcional(nombre):
    """Importa semantica.py o interprete.py.

    Devuelve None si el archivo todavía no existe, para poder probar el resto
    del flujo mientras P4 y P5 terminan su parte. Cualquier otro error al
    importar (por ejemplo, un error de sintaxis de Python dentro del módulo)
    no se oculta.
    """
    try:
        return __import__(nombre)
    except ModuleNotFoundError as error:
        if error.name != nombre:
            raise
        print(f"({nombre}.py todavía no existe: se omite este paso)")
        return None


def fase_sintactica(texto, debug):
    """Lexer + parser. Devuelve (arbol, errores_lexicos, errores_sintacticos).

    El lexer y el parser imprimen sus errores en el momento en que los
    encuentran. En modo --debug el lexer se ejecuta primero solo para mostrar
    la tabla de tokens (con sus errores intercalados); luego, al analizar, se
    silencia la salida para no repetir los errores léxicos y solo se
    imprimen los sintácticos.
    """
    if not debug:
        return analizar_sintaxis(texto)

    titulo("Tokens")
    imprimir_tokens(texto)
    titulo("Análisis sintáctico")
    with redirect_stdout(io.StringIO()):
        arbol, errores_lexicos, errores_sintacticos = analizar_sintaxis(texto)
    for error in errores_sintacticos:
        print(error)
    if not errores_sintacticos:
        print("Sin errores sintácticos")
    return arbol, errores_lexicos, errores_sintacticos


def main(argv=None):
    cli = argparse.ArgumentParser(description="Ejecuta un programa UTP Trail.")
    cli.add_argument("archivo", type=Path, help="archivo .dsl en UTF-8")
    cli.add_argument("--debug", action="store_true",
                     help="muestra los tokens, el AST y el resultado semántico")
    opciones = cli.parse_args(argv)

    try:
        # utf-8-sig ignora la marca BOM que agrega el Bloc de notas de Windows
        texto = opciones.archivo.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        print(f"[Error de lectura] {error}")
        return 2

    # --- 1. Lexer y parser ---------------------------------------------------
    arbol, errores_lexicos, errores_sintacticos = fase_sintactica(texto, opciones.debug)
    if errores_lexicos or errores_sintacticos:
        print(f"\n{len(errores_lexicos)} error(es) léxico(s), "
              f"{len(errores_sintacticos)} error(es) sintáctico(s). "
              f"El programa no se ejecuta.")
        return 1

    if opciones.debug:
        titulo("AST")
        print(formatear_ast(arbol))

    # --- 2. Primera pasada: semántica ----------------------------------------
    if opciones.debug:
        titulo("Semántica")
    semantica = importar_opcional("semantica")
    if semantica is None:
        print("(sin la semántica no se pasa a la simulación)")
        return 0
    errores_semanticos = semantica.analizar(arbol)
    for error in errores_semanticos:
        print(error)
    if errores_semanticos:
        print(f"\n{len(errores_semanticos)} error(es) semántico(s). El programa no se ejecuta.")
        return 1
    if opciones.debug:
        print("Sin errores semánticos")

    # --- 3. Segunda pasada: simulación ----------------------------------------
    if opciones.debug:
        titulo("Simulación")
    interprete = importar_opcional("interprete")
    if interprete is None:
        return 0
    interprete.ejecutar(arbol)
    return 0


if __name__ == "__main__":
    sys.exit(main())
