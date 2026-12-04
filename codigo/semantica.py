# -----------------------------------------------------------------------------
# semantica.py - Analizador semántico de UTP Trail (Parte 4, P4)
#
# Proyecto Final de Lenguajes Formales, Autómatas y Compiladores (1IL-143), UTP.
#
# Recorre el AST producido por parser.py antes de la simulación y detecta
# errores que la gramática no puede expresar:
#   1. Variable no declarada.
#   2. Tipos incompatibles (por ejemplo, "hola" + 5 o condición no booleana).
#   3. Argumento obligatorio y positivo (AVANZAR;, AVANZAR -3;, REPEAT 0 TIMES).
#   4. Límites del juego (SET salud = 150;, EVENTO TERREMOTO;).
#
# Interfaz usada por main.py:
#   analizar(arbol) -> lista de mensajes "[Error semántico] línea L, col C: ..."
#                      (vacía si no hay errores). No imprime nada y no modifica
#                      el árbol.
#
# Uso independiente:
#   python3 semantica.py programa.dsl
# -----------------------------------------------------------------------------

import sys

from ast_nodos import (
    Programa, Bloque,
    Asignar, Avanzar, Descansar, Comer, Comprar, Trabajar, Evento, Mostrar, Estado,
    Si, Repetir,
    BinOp, UnOp, Numero, Cadena, Booleano, Variable,
)


# Tipos manejados por el lenguaje
TIPO_NUMERO = 'numero'
TIPO_TEXTO = 'texto'
TIPO_BOOLEANO = 'booleano'
TIPO_DESCONOCIDO = 'desconocido'

# Variables predefinidas del estado del juego (todas numéricas) y sus límites
VARIABLES_JUEGO = {
    'salud': (0, 100),
    'energia': (0, 100),
    'dinero': (0, None),
    'comida': (0, None),
    'km': (0, 30),
    'dia': (1, None),
}

# Eventos válidos del comando EVENTO
EVENTOS_VALIDOS = {'TRANQUE', 'LLUVIA', 'PARCIAL'}

# Nombres legibles de los comandos que exigen un argumento numérico positivo
_COMANDOS_POSITIVOS = {
    Avanzar: 'AVANZAR',
    Comer: 'COMER',
    Comprar: 'COMPRAR',
    Trabajar: 'TRABAJAR',
}


class AnalizadorSemantico:
    """Recorre el AST validando tabla de símbolos, tipos, argumentos y límites."""

    def __init__(self):
        # Tabla de símbolos: nombre -> tipo ('numero' | 'texto' | 'booleano' | 'desconocido')
        self.tabla_simbolos = {nombre: TIPO_NUMERO for nombre in VARIABLES_JUEGO}
        self.errores = []

    def _reportar(self, nodo, mensaje):
        self.errores.append(
            f"[Error semántico] línea {nodo.linea}, col {nodo.columna}: {mensaje}"
        )

    # -------------------------------------------------------------------------
    # Evaluación estática auxiliar (para constantes en argumentos y límites)
    # -------------------------------------------------------------------------

    def _evaluar_entero_constante(self, nodo):
        """Si la expresión se puede calcular estáticamente como entero, lo devuelve; si no, None."""
        if isinstance(nodo, Numero):
            return nodo.valor
        if isinstance(nodo, UnOp) and nodo.op == '-':
            val = self._evaluar_entero_constante(nodo.expr)
            return -val if val is not None else None
        if isinstance(nodo, BinOp) and nodo.op in ('+', '-', '*', '/'):
            izq = self._evaluar_entero_constante(nodo.izq)
            der = self._evaluar_entero_constante(nodo.der)
            if izq is None or der is None:
                return None
            if nodo.op == '+':
                return izq + der
            if nodo.op == '-':
                return izq - der
            if nodo.op == '*':
                return izq * der
            if nodo.op == '/':
                return izq // der if der != 0 else None
        return None

    # -------------------------------------------------------------------------
    # Recorrido de sentencias
    # -------------------------------------------------------------------------

    def analizar(self, arbol):
        """Analiza el nodo raíz Programa y devuelve la lista de errores."""
        self.tabla_simbolos = {nombre: TIPO_NUMERO for nombre in VARIABLES_JUEGO}
        self.errores = []
        if isinstance(arbol, Programa):
            self._visitar_lista(arbol.sentencias)
        return list(self.errores)

    def _visitar_lista(self, sentencias):
        for sentencia in sentencias:
            self._visitar_sentencia(sentencia)

    def _visitar_sentencia(self, nodo):
        if isinstance(nodo, Bloque):
            self._visitar_lista(nodo.sentencias)
        elif isinstance(nodo, Asignar):
            self._visitar_asignar(nodo)
        elif type(nodo) in _COMANDOS_POSITIVOS:
            self._visitar_comando_positivo(nodo, _COMANDOS_POSITIVOS[type(nodo)])
        elif isinstance(nodo, Evento):
            self._visitar_evento(nodo)
        elif isinstance(nodo, Mostrar):
            self._visitar_mostrar(nodo)
        elif isinstance(nodo, (Descansar, Estado)):
            pass
        elif isinstance(nodo, Si):
            self._visitar_si(nodo)
        elif isinstance(nodo, Repetir):
            self._visitar_repetir(nodo)

    def _visitar_asignar(self, nodo):
        tipo_expr = self._inferir_tipo(nodo.expr)

        if nodo.nombre in VARIABLES_JUEGO:
            if tipo_expr != TIPO_DESCONOCIDO and tipo_expr != TIPO_NUMERO:
                self._reportar(
                    nodo,
                    f"la variable del juego '{nodo.nombre}' debe ser de tipo "
                    f"'{TIPO_NUMERO}', no '{tipo_expr}'",
                )
            elif tipo_expr == TIPO_NUMERO:
                valor = self._evaluar_entero_constante(nodo.expr)
                if valor is not None:
                    minimo, maximo = VARIABLES_JUEGO[nodo.nombre]
                    if minimo is not None and valor < minimo:
                        rango = f"{minimo} a {maximo}" if maximo is not None else f">= {minimo}"
                        self._reportar(
                            nodo,
                            f"'{nodo.nombre}' con valor {valor} está fuera de los "
                            f"límites del juego (permitido: {rango})",
                        )
                    elif maximo is not None and valor > maximo:
                        self._reportar(
                            nodo,
                            f"'{nodo.nombre}' con valor {valor} está fuera de los "
                            f"límites del juego (permitido: {minimo} a {maximo})",
                        )
        else:
            self.tabla_simbolos[nodo.nombre] = tipo_expr

    def _visitar_comando_positivo(self, nodo, nombre_cmd):
        if nodo.argumento is None:
            self._reportar(
                nodo,
                f"el comando {nombre_cmd} requiere un argumento numérico positivo",
            )
            return

        tipo = self._inferir_tipo(nodo.argumento)
        if tipo == TIPO_DESCONOCIDO:
            return
        if tipo != TIPO_NUMERO:
            self._reportar(
                nodo.argumento,
                f"el argumento de {nombre_cmd} debe ser de tipo '{TIPO_NUMERO}', "
                f"no '{tipo}'",
            )
            return

        valor = self._evaluar_entero_constante(nodo.argumento)
        if valor is not None and valor <= 0:
            self._reportar(
                nodo.argumento,
                f"el argumento de {nombre_cmd} debe ser positivo (se recibió {valor})",
            )

    def _visitar_evento(self, nodo):
        if nodo.nombre is None:
            self._reportar(
                nodo,
                "el comando EVENTO requiere el nombre de un evento "
                "(TRANQUE, LLUVIA o PARCIAL)",
            )
            return
        if nodo.nombre not in EVENTOS_VALIDOS:
            self._reportar(
                nodo,
                f"el evento '{nodo.nombre}' no existe "
                f"(eventos válidos: TRANQUE, LLUVIA, PARCIAL)",
            )

    def _visitar_mostrar(self, nodo):
        if nodo.argumento is None:
            self._reportar(
                nodo,
                "el comando MOSTRAR requiere una expresión o texto para imprimir",
            )
            return
        self._inferir_tipo(nodo.argumento)

    def _visitar_si(self, nodo):
        tipo_cond = self._inferir_tipo(nodo.condicion)
        if tipo_cond != TIPO_DESCONOCIDO and tipo_cond != TIPO_BOOLEANO:
            self._reportar(
                nodo.condicion,
                f"la condición de IF debe ser de tipo '{TIPO_BOOLEANO}', "
                f"no '{tipo_cond}'",
            )
        self._visitar_lista(nodo.entonces)
        self._visitar_lista(nodo.si_no)

    def _visitar_repetir(self, nodo):
        tipo_veces = self._inferir_tipo(nodo.veces)
        if tipo_veces != TIPO_DESCONOCIDO:
            if tipo_veces != TIPO_NUMERO:
                self._reportar(
                    nodo.veces,
                    f"la cantidad de repeticiones en REPEAT debe ser de tipo "
                    f"'{TIPO_NUMERO}', no '{tipo_veces}'",
                )
            else:
                valor = self._evaluar_entero_constante(nodo.veces)
                if valor is not None and valor <= 0:
                    self._reportar(
                        nodo.veces,
                        f"REPEAT requiere un número positivo de repeticiones "
                        f"(se recibió {valor})",
                    )
        self._visitar_lista(nodo.cuerpo)

    # -------------------------------------------------------------------------
    # Inferencia y validación de tipos en expresiones
    # -------------------------------------------------------------------------

    def _inferir_tipo(self, nodo):
        if isinstance(nodo, Numero):
            return TIPO_NUMERO
        if isinstance(nodo, Cadena):
            return TIPO_TEXTO
        if isinstance(nodo, Booleano):
            return TIPO_BOOLEANO
        if isinstance(nodo, Variable):
            if nodo.nombre not in self.tabla_simbolos:
                self._reportar(
                    nodo,
                    f"la variable '{nodo.nombre}' no ha sido declarada",
                )
                return TIPO_DESCONOCIDO
            return self.tabla_simbolos[nodo.nombre]
        if isinstance(nodo, UnOp):
            return self._inferir_unop(nodo)
        if isinstance(nodo, BinOp):
            return self._inferir_binop(nodo)
        return TIPO_DESCONOCIDO

    def _inferir_unop(self, nodo):
        tipo = self._inferir_tipo(nodo.expr)
        if tipo == TIPO_DESCONOCIDO:
            return TIPO_DESCONOCIDO

        if nodo.op == '-':
            if tipo != TIPO_NUMERO:
                self._reportar(
                    nodo,
                    f"el operador '-' unario requiere '{TIPO_NUMERO}', no '{tipo}'",
                )
                return TIPO_DESCONOCIDO
            return TIPO_NUMERO

        if nodo.op == 'NOT':
            if tipo != TIPO_BOOLEANO:
                self._reportar(
                    nodo,
                    f"el operador 'NOT' requiere '{TIPO_BOOLEANO}', no '{tipo}'",
                )
                return TIPO_DESCONOCIDO
            return TIPO_BOOLEANO

        return TIPO_DESCONOCIDO

    def _inferir_binop(self, nodo):
        tipo_izq = self._inferir_tipo(nodo.izq)
        tipo_der = self._inferir_tipo(nodo.der)
        if tipo_izq == TIPO_DESCONOCIDO or tipo_der == TIPO_DESCONOCIDO:
            return TIPO_DESCONOCIDO

        op = nodo.op
        if op in ('+', '-', '*', '/'):
            if tipo_izq != TIPO_NUMERO or tipo_der != TIPO_NUMERO:
                self._reportar(
                    nodo,
                    f"tipos incompatibles para '{op}': no se puede operar "
                    f"'{tipo_izq}' con '{tipo_der}' (se esperan números)",
                )
                return TIPO_DESCONOCIDO
            if op == '/':
                divisor = self._evaluar_entero_constante(nodo.der)
                if divisor == 0:
                    self._reportar(nodo, "división entre cero")
                    return TIPO_DESCONOCIDO
            return TIPO_NUMERO

        if op in ('>', '<', '>=', '<='):
            if tipo_izq != TIPO_NUMERO or tipo_der != TIPO_NUMERO:
                self._reportar(
                    nodo,
                    f"tipos incompatibles para '{op}': no se puede comparar "
                    f"'{tipo_izq}' con '{tipo_der}' (se esperan números)",
                )
                return TIPO_DESCONOCIDO
            return TIPO_BOOLEANO

        if op in ('==', '!='):
            if tipo_izq != tipo_der:
                self._reportar(
                    nodo,
                    f"tipos incompatibles para '{op}': no se puede comparar "
                    f"'{tipo_izq}' con '{tipo_der}'",
                )
                return TIPO_DESCONOCIDO
            return TIPO_BOOLEANO

        if op in ('AND', 'OR'):
            if tipo_izq != TIPO_BOOLEANO or tipo_der != TIPO_BOOLEANO:
                self._reportar(
                    nodo,
                    f"tipos incompatibles para '{op}': se requieren valores "
                    f"de tipo '{TIPO_BOOLEANO}', no '{tipo_izq}' y '{tipo_der}'",
                )
                return TIPO_DESCONOCIDO
            return TIPO_BOOLEANO

        return TIPO_DESCONOCIDO


def analizar(arbol):
    """Función pública invocada por main.py.

    Recibe un nodo Programa y devuelve la lista de mensajes de error semántico
    formateados (vacía si el programa es válido). No imprime nada.
    """
    return AnalizadorSemantico().analizar(arbol)


def obtener_tabla_simbolos(arbol):
    """Analiza el árbol y devuelve (tabla_simbolos, errores) para inspección."""
    analizador = AnalizadorSemantico()
    errores = analizador.analizar(arbol)
    return dict(analizador.tabla_simbolos), errores


def main(argumentos):
    if len(argumentos) != 1:
        print("Uso: python3 semantica.py programa.dsl")
        return 2
    try:
        with open(argumentos[0], encoding='utf-8-sig') as archivo:
            texto = archivo.read()
    except OSError as error:
        print(f"No se pudo leer '{argumentos[0]}': {error}")
        return 2

    from parser import analizar as analizar_sintaxis
    arbol, errores_lex, errores_sint = analizar_sintaxis(texto)
    if errores_lex or errores_sint:
        print(f"\n{len(errores_lex)} error(es) léxico(s), "
              f"{len(errores_sint)} error(es) sintáctico(s).")
        return 1

    errores = analizar(arbol)
    for error in errores:
        print(error)
    if errores:
        print(f"\n{len(errores)} error(es) semántico(s).")
        return 1
    print("Análisis semántico correcto: 0 errores.")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
