# -----------------------------------------------------------------------------
# lexer.py - Analizador léxico de UTP Trail (Parte 1, P1)
#
# Proyecto Final de Lenguajes Formales, Autómatas y Compiladores (1IL-143), UTP.
#
# El lexer SOLO identifica y clasifica tokens. No revisa el orden de las
# instrucciones (eso es trabajo del parser) ni el significado de los valores
# (eso es trabajo del análisis semántico).
#
# Se implementa con PLY 3.11, que va incluido en la carpeta local ply/.
#
# Uso independiente (muestra la secuencia de tokens):
#     python3 lexer.py programa.dsl
#
# Uso desde parser.py:
#     from lexer import tokens, construir_lexer, columna_token
# -----------------------------------------------------------------------------

import sys

import ply.lex as lex


# =============================================================================
# 1. Palabras reservadas
# =============================================================================
# Cada palabra reservada se escribe en MAYÚSCULAS en el programa fuente y su
# tipo de token tiene el mismo nombre. No se declaran como reglas t_ propias:
# la regla t_ID las busca en este diccionario (ver t_ID más abajo). Así una
# palabra como ENDIF nunca se parte en "END" + "IF" y una variable como
# "SETX" no se confunde con SET.
#
# Los nombres de eventos (TRANQUE, LLUVIA, PARCIAL) y las variables del juego
# (salud, energia, dinero, comida, km, dia) NO están aquí a propósito: llegan
# como ID y es la semántica quien decide si son válidos.
reservadas = {
    # Comandos del juego
    'SET':       'SET',
    'AVANZAR':   'AVANZAR',
    'DESCANSAR': 'DESCANSAR',
    'COMER':     'COMER',
    'COMPRAR':   'COMPRAR',
    'TRABAJAR':  'TRABAJAR',
    'EVENTO':    'EVENTO',
    'MOSTRAR':   'MOSTRAR',
    'ESTADO':    'ESTADO',
    # Control de flujo
    'IF':        'IF',
    'THEN':      'THEN',
    'ELSE':      'ELSE',
    'ENDIF':     'ENDIF',
    'REPEAT':    'REPEAT',
    'TIMES':     'TIMES',
    'ENDREPEAT': 'ENDREPEAT',
    'BEGIN':     'BEGIN',
    'END':       'END',
    # Operadores lógicos
    'AND':       'AND',
    'OR':        'OR',
    'NOT':       'NOT',
    # Literales booleanos
    'TRUE':      'TRUE',
    'FALSE':     'FALSE',
}


# =============================================================================
# 2. Lista de tokens (interfaz acordada por el equipo; NO cambiar los nombres)
# =============================================================================
# PLY exige una variable global llamada "tokens". El parser (yacc) también la
# importa para saber qué terminales existen.
tokens = list(reservadas.values()) + [
    'ID',           # nombres de variables y de eventos
    'NUMERO',       # enteros sin signo: 0, 5, 30
    'CADENA',       # texto entre comillas dobles: "Hola UTP"
    'MAS',          # +
    'MENOS',        # -
    'POR',          # *
    'DIV',          # /
    'ASIGNAR',      # =
    'IGUAL',        # ==
    'DISTINTO',     # !=
    'MAYOR',        # >
    'MENOR',        # <
    'MAYORIGUAL',   # >=
    'MENORIGUAL',   # <=
    'LPAREN',       # (
    'RPAREN',       # )
    'PUNTOYCOMA',   # ;
]


# =============================================================================
# 3. Operadores y símbolos (reglas definidas como cadenas)
# =============================================================================
# PLY ordena las reglas de tipo cadena de MAYOR a MENOR longitud de la
# expresión regular. Por eso '==' (2 caracteres) se prueba antes que '='
# (1 carácter) y '>=' antes que '>': los operadores de dos caracteres nunca
# se parten en dos tokens.
#
# Los caracteres especiales de las expresiones regulares (+ * ( ) /) se
# escapan con '\'.

# Relacionales de dos caracteres
t_IGUAL      = r'=='
t_DISTINTO   = r'!='
t_MAYORIGUAL = r'>='
t_MENORIGUAL = r'<='

# Relacionales de un carácter
t_MAYOR      = r'>'
t_MENOR      = r'<'

# Asignación
t_ASIGNAR    = r'='

# Aritméticos
t_MAS        = r'\+'
t_MENOS      = r'-'
t_POR        = r'\*'
t_DIV        = r'/'

# Agrupación y fin de instrucción
t_LPAREN     = r'\('
t_RPAREN     = r'\)'
t_PUNTOYCOMA = r';'


# =============================================================================
# 4. Caracteres que se ignoran
# =============================================================================
# Espacios, tabulaciones y '\r' (los archivos guardados en Windows terminan
# cada línea con "\r\n"). El salto de línea '\n' NO va aquí porque hace falta
# contarlo en t_newline.
t_ignore = ' \t\r'


# =============================================================================
# 5. Reglas definidas como funciones
# =============================================================================
# PLY prueba las funciones en el MISMO ORDEN en que aparecen en el archivo y
# siempre ANTES que las reglas de tipo cadena. Este orden importa:
#   - t_COMENTARIO va antes que todo, para que '//' no se lea como dos DIV.
#   - t_CADENA va antes que t_CADENA_SIN_CERRAR.

def t_COMENTARIO(t):
    r'(\#|//)[^\n]*'
    # Comentario de una línea con '#' o con '//', hasta el fin de la línea.
    # No devuelve nada, así que PLY lo descarta y no genera token.
    # El '\n' final no se consume: lo cuenta t_newline.
    # Nota: '#' va escapado porque PLY compila las expresiones con
    # re.VERBOSE, donde un '#' sin escapar inicia un comentario del regex.
    pass


def t_CADENA(t):
    r'"[^"\n]*"'
    # Texto entre comillas dobles, en una sola línea. Puede estar vacío ("").
    # El valor del token es el texto SIN las comillas.
    t.value = t.value[1:-1]
    return t


def t_CADENA_SIN_CERRAR(t):
    r'"[^"\n]*'
    # Una comilla que no se cierra antes del fin de línea. Se reporta un único
    # error léxico y se descarta el resto de la línea (no genera token).
    # Sin esta regla, t_error reportaría la comilla y luego el texto de
    # adentro se leería como si fueran IDs, lo que confunde al usuario.
    reportar_error(t.lexer, t.lexpos, 'cadena sin cerrar (falta la comilla doble final)')


def t_NUMERO(t):
    r'\d+'
    # Entero sin signo. El signo negativo (AVANZAR -3) llega como MENOS
    # seguido de NUMERO; la semántica decide si el argumento es válido.
    t.value = int(t.value)
    return t


def t_ID(t):
    r'[A-Za-z_][A-Za-z0-9_]*'
    # Identificador: letra o '_' seguida de letras, dígitos o '_'.
    # Si el lexema es una palabra reservada, el tipo cambia a esa palabra;
    # si no, queda como ID. Al reconocer la palabra COMPLETA primero, ENDIF
    # no se lee como END + IF y "SETX" o "endif" (minúsculas) quedan como ID.
    t.type = reservadas.get(t.value, 'ID')
    return t


def t_newline(t):
    r'\n+'
    # Los saltos de línea no generan tokens, pero actualizan el número de
    # línea. Se suman todos los '\n' consecutivos (líneas en blanco).
    t.lexer.lineno += len(t.value)


# =============================================================================
# 6. Manejo de errores léxicos
# =============================================================================

def columna(texto, lexpos):
    """Devuelve la columna (empezando en 1) de la posición absoluta lexpos.

    lexpos es la posición del carácter contando desde el inicio del archivo.
    La columna se obtiene restando la posición del último '\\n' anterior.
    Si no hay ningún '\\n' antes (primera línea), rfind devuelve -1 y la
    columna queda lexpos + 1.
    """
    ultimo_salto = texto.rfind('\n', 0, lexpos)
    return lexpos - ultimo_salto


def columna_token(tok, lexer=None):
    """Columna (desde 1) de un token producido por este lexer.

    PLY solo pone el atributo tok.lexer en los tokens hechos por funciones
    (ID, NUMERO, CADENA) y en el token que yacc entrega a p_error. Para los
    tokens de operadores hay que pasar el lexer que los produjo.
    """
    lexer = lexer or tok.lexer
    return columna(lexer.lexdata, tok.lexpos)


def reportar_error(lexer, lexpos, mensaje):
    """Imprime y guarda un error léxico con el formato acordado por el equipo:

        [Error léxico] línea L, col C: mensaje
    """
    col = columna(lexer.lexdata, lexpos)
    texto = f"[Error léxico] línea {lexer.lineno}, col {col}: {mensaje}"
    lexer.errores.append(texto)
    print(texto)


def t_error(t):
    # PLY llama a esta función cuando ningún patrón reconoce el carácter
    # actual. Se reporta el carácter y se AVANZA una posición con skip(1);
    # sin ese skip, PLY volvería a fallar en el mismo carácter.
    reportar_error(t.lexer, t.lexpos, f"carácter no reconocido '{t.value[0]}'")
    t.lexer.skip(1)


# =============================================================================
# 7. Interfaz para el resto del proyecto
# =============================================================================

def construir_lexer(**opciones):
    """Construye y devuelve un lexer nuevo de UTP Trail.

    Cada lexer empieza en la línea 1 y con su propia lista de errores
    (lexer.errores), así que conviene crear uno nuevo por cada archivo.
    Las opciones se pasan tal cual a ply.lex.lex().
    """
    nuevo = lex.lex(**opciones)
    nuevo.errores = []
    return nuevo


def tokenizar(texto):
    """Analiza todo el texto y devuelve (lista_de_tokens, lista_de_errores)."""
    lx = construir_lexer()
    lx.input(texto)
    lista = list(lx)  # un lexer de PLY es iterable: produce token() hasta None
    return lista, lx.errores


def imprimir_tokens(texto):
    """Imprime la secuencia de tokens en forma de tabla (modo debug).

    Los errores léxicos se imprimen en el momento en que aparecen, intercalados
    con la tabla. Devuelve la lista de errores encontrados.
    """
    lx = construir_lexer()
    lx.input(texto)
    print(f"{'TOKEN':<12} {'VALOR':<24} {'LINEA':>5} {'COL':>4} {'LEXPOS':>6}")
    print('-' * 55)
    cantidad = 0
    for tok in lx:
        cantidad += 1
        print(f"{tok.type:<12} {repr(tok.value):<24} {tok.lineno:>5} "
              f"{columna_token(tok, lx):>4} {tok.lexpos:>6}")
    print('-' * 55)
    print(f"{cantidad} tokens, {len(lx.errores)} errores léxicos")
    return lx.errores


def main(argumentos):
    """Prueba independiente del lexer: python3 lexer.py programa.dsl"""
    # '--debug' se acepta para que la orden sea la misma que con main.py;
    # este script siempre muestra los tokens.
    archivos = [a for a in argumentos if a != '--debug']
    if len(archivos) != 1:
        print("Uso: python3 lexer.py programa.dsl [--debug]")
        return 2
    try:
        # utf-8-sig ignora la marca BOM que agrega el Bloc de notas de Windows
        with open(archivos[0], encoding='utf-8-sig') as archivo:
            texto = archivo.read()
    except OSError as error:
        print(f"No se pudo leer '{archivos[0]}': {error}")
        return 2
    errores = imprimir_tokens(texto)
    return 1 if errores else 0


# Lexer listo para importar directamente (from lexer import lexer).
# Para analizar varios archivos es mejor llamar a construir_lexer() cada vez.
lexer = construir_lexer()


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
