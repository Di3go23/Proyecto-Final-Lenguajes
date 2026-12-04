# -----------------------------------------------------------------------------
# parser.py - Analizador sintáctico de UTP Trail (Parte 2, P2)
#
# Proyecto Final de Lenguajes Formales, Autómatas y Compiladores (1IL-143), UTP.
#
# El parser recibe los tokens de lexer.py, revisa que estén en un orden válido
# según la gramática y construye el árbol de sintaxis abstracta (AST) con los
# nodos de ast_nodos.py. NO revisa el significado (variables no declaradas,
# tipos, límites del juego): eso lo hace semantica.py sobre el árbol.
#
# Se implementa con PLY 3.11 (yacc), que genera un parser LALR(1).
#
# Uso independiente:
#     python3 parser.py programa.dsl            muestra el AST o los errores
#     python3 parser.py --tabla                 escribe parser.out (estados y
#                                               conflictos de PLY) y los cuenta
#
# Uso desde main.py:
#     from parser import analizar
#     arbol, errores_lexicos, errores_sintacticos = analizar(texto)
# -----------------------------------------------------------------------------

import os
import sys

import ply.yacc as yacc

from lexer import tokens, construir_lexer, columna   # PLY necesita "tokens"
from ast_nodos import (
    Nodo, Programa, Bloque,
    Asignar, Avanzar, Descansar, Comer, Comprar, Trabajar, Evento, Mostrar, Estado,
    Si, Repetir,
    BinOp, UnOp, Numero, Cadena, Booleano, Variable,
)


# =============================================================================
# 1. Precedencia y asociatividad
# =============================================================================
# De MENOR a MAYOR precedencia (PLY lee la tabla de arriba hacia abajo).
#
#   OR  <  AND  <  NOT  <  comparaciones  <  + -  <  * /  <  - unario
#
# - OR y AND son asociativos por la izquierda: a OR b OR c = (a OR b) OR c.
# - NOT va por debajo de las comparaciones para que "NOT x != y" se lea
#   NOT (x != y), y por encima de AND para que "NOT a AND b" sea (NOT a) AND b.
# - Las comparaciones son %nonassoc: "a < b < c" es un error sintáctico, porque
#   compararía un booleano con un número. Con paréntesis sí se permite:
#   (a <= b) == (c >= d).
# - + - y * / son asociativos por la izquierda: 10 - 3 - 2 = (10 - 3) - 2 = 5.
# - UMENOS no es un token: es un nombre ficticio que se usa con %prec en la
#   regla del menos unario, para que "-a * b" sea (-a) * b.
precedence = (
    ('left', 'OR'),
    ('left', 'AND'),
    ('right', 'NOT'),
    ('nonassoc', 'IGUAL', 'DISTINTO', 'MAYOR', 'MENOR', 'MAYORIGUAL', 'MENORIGUAL'),
    ('left', 'MAS', 'MENOS'),
    ('left', 'POR', 'DIV'),
    ('right', 'UMENOS'),
)

start = 'programa'


# =============================================================================
# 2. Utilidades
# =============================================================================

def _pos(p, i):
    """Línea y columna del símbolo terminal p[i], listas para pasar a un nodo.

    Solo funciona con terminales (tokens): PLY no guarda la posición de los
    no terminales a menos que se active tracking, así que cada nodo toma la
    posición de un token concreto (la palabra del comando, el operador, etc.).
    """
    return {'linea': p.lineno(i), 'columna': columna(p.lexer.lexdata, p.lexpos(i))}


# =============================================================================
# 3. Programa y listas de sentencias
# =============================================================================

def p_programa(p):
    '''programa : sentencias'''
    p[0] = Programa(p[1], linea=1, columna=1)


def p_programa_vacio(p):
    '''programa : vacio'''
    # Un archivo vacío o con solo comentarios es un programa válido sin
    # sentencias.
    p[0] = Programa([], linea=1, columna=1)


def p_sentencias_una(p):
    '''sentencias : sentencia'''
    # Caso base: siempre se devuelve una LISTA. Una sentencia con error
    # sintáctico llega como None y no se agrega.
    p[0] = [p[1]] if p[1] is not None else []


def p_sentencias_mas(p):
    '''sentencias : sentencias sentencia'''
    # Recursión por la izquierda: PLY (LALR) la procesa sin llenar la pila,
    # a diferencia de la recursión por la derecha.
    if p[2] is not None:
        p[1].append(p[2])
    p[0] = p[1]


def p_sentencia_comando(p):
    '''sentencia : comando PUNTOYCOMA'''
    p[0] = p[1]


def p_sentencia_estructura(p):
    '''sentencia : si
                 | repetir
                 | bloque'''
    # Las estructuras terminan con su propia palabra de cierre (ENDIF,
    # ENDREPEAT, END), así que no llevan ';'.
    p[0] = p[1]


def p_sentencia_error(p):
    '''sentencia : error PUNTOYCOMA'''
    # Recuperación de errores: si una instrucción está mal escrita, PLY llama
    # a p_error, descarta tokens hasta el siguiente ';' y sigue analizando.
    # Así se pueden reportar varios errores en una sola ejecución.
    p[0] = None


def p_vacio(p):
    '''vacio :'''
    p[0] = None


# =============================================================================
# 4. Comandos (los 9 comandos del juego)
# =============================================================================

def p_comando_set(p):
    '''comando : SET ID ASIGNAR expr'''
    p[0] = Asignar(p[2], p[4], **_pos(p, 1))


def p_comando_avanzar(p):
    '''comando : AVANZAR argumento'''
    p[0] = Avanzar(p[2], **_pos(p, 1))


def p_comando_descansar(p):
    '''comando : DESCANSAR'''
    p[0] = Descansar(**_pos(p, 1))


def p_comando_comer(p):
    '''comando : COMER argumento'''
    p[0] = Comer(p[2], **_pos(p, 1))


def p_comando_comprar(p):
    '''comando : COMPRAR argumento'''
    p[0] = Comprar(p[2], **_pos(p, 1))


def p_comando_trabajar(p):
    '''comando : TRABAJAR argumento'''
    p[0] = Trabajar(p[2], **_pos(p, 1))


def p_comando_evento(p):
    '''comando : EVENTO nombre_evento'''
    p[0] = Evento(p[2], **_pos(p, 1))


def p_comando_mostrar(p):
    '''comando : MOSTRAR argumento'''
    p[0] = Mostrar(p[2], **_pos(p, 1))


def p_comando_estado(p):
    '''comando : ESTADO'''
    p[0] = Estado(**_pos(p, 1))


def p_argumento(p):
    '''argumento : expr
                 | vacio'''
    # El argumento es OPCIONAL en la gramática a propósito: "AVANZAR;" es
    # sintácticamente válido y queda con argumento = None. La semántica
    # (P4) reporta "argumento obligatorio" con un mensaje más claro que un
    # error sintáctico genérico. No genera conflictos: si después del comando
    # viene ';' se reduce "vacio"; si viene el inicio de una expresión, se
    # desplaza.
    p[0] = p[1]


def p_nombre_evento(p):
    '''nombre_evento : ID
                     | vacio'''
    # TRANQUE, LLUVIA y PARCIAL llegan como ID. Si el evento existe o no lo
    # decide la semántica.
    p[0] = p[1]


# =============================================================================
# 5. Estructuras de control
# =============================================================================
# El "else colgante" NO produce conflicto en este lenguaje: cada IF se cierra
# con ENDIF, así que en IF a THEN IF b THEN x; ELSE y; ENDIF ENDIF el ELSE
# solo puede pertenecer al IF que todavía no se ha cerrado (el interior).

def p_si(p):
    '''si : IF expr THEN sentencias ENDIF'''
    p[0] = Si(p[2], p[4], [], **_pos(p, 1))


def p_si_sino(p):
    '''si : IF expr THEN sentencias ELSE sentencias ENDIF'''
    p[0] = Si(p[2], p[4], p[6], **_pos(p, 1))


def p_repetir(p):
    '''repetir : REPEAT expr TIMES sentencias ENDREPEAT'''
    p[0] = Repetir(p[2], p[4], **_pos(p, 1))


def p_bloque(p):
    '''bloque : BEGIN sentencias END'''
    p[0] = Bloque(p[2], **_pos(p, 1))


# =============================================================================
# 6. Expresiones
# =============================================================================
# Una sola regla ambigua para todas las operaciones binarias; la tabla
# "precedence" resuelve los conflictos shift/reduce que genera.

def p_expr_binaria(p):
    '''expr : expr OR expr
            | expr AND expr
            | expr IGUAL expr
            | expr DISTINTO expr
            | expr MAYOR expr
            | expr MENOR expr
            | expr MAYORIGUAL expr
            | expr MENORIGUAL expr
            | expr MAS expr
            | expr MENOS expr
            | expr POR expr
            | expr DIV expr'''
    # El nodo toma la posición del operador, para que un error de tipos
    # ("hola" + 5) apunte justo al '+'.
    p[0] = BinOp(p[2], p[1], p[3], **_pos(p, 2))


def p_expr_not(p):
    '''expr : NOT expr'''
    p[0] = UnOp('NOT', p[2], **_pos(p, 1))


def p_expr_negativo(p):
    '''expr : MENOS expr %prec UMENOS'''
    p[0] = UnOp('-', p[2], **_pos(p, 1))


def p_expr_parentesis(p):
    '''expr : LPAREN expr RPAREN'''
    # Los paréntesis solo agrupan: no crean un nodo propio.
    p[0] = p[2]


def p_expr_numero(p):
    '''expr : NUMERO'''
    p[0] = Numero(p[1], **_pos(p, 1))


def p_expr_cadena(p):
    '''expr : CADENA'''
    p[0] = Cadena(p[1], **_pos(p, 1))


def p_expr_booleano(p):
    '''expr : TRUE
            | FALSE'''
    p[0] = Booleano(p[1] == 'TRUE', **_pos(p, 1))


def p_expr_variable(p):
    '''expr : ID'''
    p[0] = Variable(p[1], **_pos(p, 1))


# =============================================================================
# 7. Errores sintácticos
# =============================================================================

# Palabras con las que empieza una instrucción. Si una de ellas aparece donde
# no se esperaba, lo más común es que falte el ';' de la instrucción anterior.
_INICIO_DE_INSTRUCCION = {
    'SET', 'AVANZAR', 'DESCANSAR', 'COMER', 'COMPRAR', 'TRABAJAR',
    'EVENTO', 'MOSTRAR', 'ESTADO', 'IF', 'REPEAT', 'BEGIN',
}

# Palabras que cierran una estructura. Aparecen fuera de lugar cuando a la
# última instrucción le falta el ';' o cuando el bloque no tiene instrucciones.
_CIERRE_DE_BLOQUE = {'ELSE', 'ENDIF', 'ENDREPEAT', 'END'}

# Estado del análisis en curso: lo prepara analizar() antes de cada archivo.
_errores = []
_lexer_actual = None


def _texto_token(tok):
    """Cómo se muestra el token en el mensaje de error."""
    if tok.type == 'CADENA':
        return f'"{tok.value}"'
    return str(tok.value)


def _reportar(mensaje):
    _errores.append(mensaje)
    print(mensaje)


def p_error(tok):
    # PLY llama a esta función con el token que no encaja en ninguna regla.
    # Después de reportarlo, la regla "sentencia : error PUNTOYCOMA" se encarga
    # de saltar hasta el siguiente ';' y seguir.
    if tok is None:
        # Se acabó el archivo con algo abierto: un IF sin ENDIF, un REPEAT
        # sin ENDREPEAT, un BEGIN sin END o una instrucción sin ';'.
        texto = _lexer_actual.lexdata if _lexer_actual else ''
        linea = texto.count('\n') + 1
        _reportar(f"[Error sintáctico] línea {linea}, col {columna(texto, len(texto))}: "
                  f"el archivo terminó antes de tiempo (¿falta un ';', ENDIF, "
                  f"ENDREPEAT o END?)")
        return

    col = columna(tok.lexer.lexdata, tok.lexpos)
    mensaje = f"[Error sintáctico] línea {tok.lineno}, col {col}: no se esperaba '{_texto_token(tok)}'"
    if tok.type in _INICIO_DE_INSTRUCCION:
        mensaje += " (¿falta un ';' al final de la instrucción anterior?)"
    elif tok.type in _CIERRE_DE_BLOQUE:
        mensaje += " (¿falta un ';' antes, o el bloque está vacío?)"
    _reportar(mensaje)


# =============================================================================
# 8. Interfaz para el resto del proyecto
# =============================================================================

_CARPETA = os.path.dirname(os.path.abspath(__file__))


class _AvisosPLY(yacc.PlyLogger):
    """Registro de PLY que muestra advertencias y errores, pero no los
    mensajes informativos ("Generating LALR tables"), que PLY manda con
    debug() e info()."""
    def debug(self, *args, **kwargs):
        pass

    info = debug


def construir_parser(escribir_parser_out=False, registro=None):
    """Construye el parser LALR(1) a partir de las reglas p_ de este archivo.

    - write_tables=False evita que PLY escriba parsetab.py: las tablas se
      generan en memoria cada vez (tarda milisegundos con esta gramática).
    - debug=True siempre, porque PLY solo cuenta y reporta los conflictos
      shift/reduce y reduce/reduce en modo debug. Si alguien agrega una regla
      que crea un conflicto, el aviso sale en la consola al construir.
    - Con escribir_parser_out=True se guarda parser.out con todos los estados
      del autómata LALR; si no, ese detalle se descarta (NullLogger).
    """
    opciones = {}
    if not escribir_parser_out:
        opciones['debuglog'] = yacc.NullLogger()
    return yacc.yacc(module=sys.modules[__name__], debug=True,
                     write_tables=False, outputdir=_CARPETA,
                     debugfile='parser.out',
                     errorlog=registro or _AvisosPLY(sys.stderr), **opciones)


def analizar(texto):
    """Analiza un programa completo.

    Devuelve (arbol, errores_lexicos, errores_sintacticos):
      - arbol: nodo Programa con todas las sentencias reconocidas. Si hubo
        errores, contiene solo las que se pudieron recuperar (puede quedar
        vacío). Con errores NO se debe pasar a la semántica.
      - errores_lexicos / errores_sintacticos: listas de mensajes, ya impresos
        con el formato del equipo.
    """
    global _errores, _lexer_actual
    _errores = []
    _lexer_actual = construir_lexer()   # lexer nuevo: empieza en la línea 1
    arbol = parser.parse(texto, lexer=_lexer_actual)
    if arbol is None:
        # PLY devuelve None cuando el error llega al final del archivo y no
        # hay un ';' donde recuperarse. Se devuelve un programa vacío para que
        # quien llame siempre reciba un Programa.
        arbol = Programa([], linea=1, columna=1)
    return arbol, list(_lexer_actual.errores), list(_errores)


parser = construir_parser()


# =============================================================================
# 9. Prueba independiente: python3 parser.py programa.dsl
# =============================================================================
# La impresión del árbol para --debug es trabajo de P3 (main.py). Esta versión
# simple solo sirve para probar el parser mientras main.py no existe.

def _imprimir(nodo, nivel=0):
    sangria = '  ' * nivel
    if isinstance(nodo, list):
        for hijo in nodo:
            _imprimir(hijo, nivel)
        return
    campos = {k: v for k, v in vars(nodo).items() if k not in ('linea', 'columna')}
    simples = {k: v for k, v in campos.items() if not isinstance(v, (list, Nodo))}
    hijos = {k: v for k, v in campos.items() if k not in simples}
    detalle = ', '.join(f'{k}={v!r}' for k, v in simples.items())
    print(f"{sangria}{type(nodo).__name__}({detalle})  [{nodo.linea}:{nodo.columna}]")
    for nombre, valor in hijos.items():
        print(f"{sangria}  .{nombre}")
        _imprimir(valor, nivel + 2)


def main(argumentos):
    if argumentos == ['--tabla']:
        construir_parser(escribir_parser_out=True)
        with open(os.path.join(_CARPETA, 'parser.out'), encoding='utf-8') as f:
            contenido = f.read()
        estados = contenido.count('\nstate ')
        descartadas = sum(1 for linea in contenido.splitlines() if linea.strip().startswith('! '))
        conflictos = contenido.count('conflict')
        print(f"parser.out escrito en {_CARPETA}")
        print(f"Estados del autómata LALR(1): {estados}")
        print(f"Acciones descartadas gracias a la tabla de precedencia: {descartadas}")
        print(f"Conflictos sin resolver: {conflictos}")
        return 0

    if len(argumentos) != 1:
        print("Uso: python3 parser.py programa.dsl   |   python3 parser.py --tabla")
        return 2
    try:
        with open(argumentos[0], encoding='utf-8-sig') as archivo:
            texto = archivo.read()
    except OSError as error:
        print(f"No se pudo leer '{argumentos[0]}': {error}")
        return 2

    arbol, errores_lexicos, errores_sintacticos = analizar(texto)
    if errores_lexicos or errores_sintacticos:
        print(f"\n{len(errores_lexicos)} errores léxicos, "
              f"{len(errores_sintacticos)} errores sintácticos")
        return 1
    _imprimir(arbol)
    print(f"\nSintaxis correcta: {len(arbol.sentencias)} sentencias")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
