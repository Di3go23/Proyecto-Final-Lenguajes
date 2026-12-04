# -----------------------------------------------------------------------------
# ast_nodos.py - Nodos del árbol de sintaxis abstracta (AST) de UTP Trail
#
# Dueño: P3 (AST y recorrido). Las clases se escribieron junto con parser.py
# (P2) siguiendo los nombres acordados en el README; formatear_ast() es el
# aporte de P3 para el modo --debug. Los NOMBRES de las clases y de sus campos
# son la interfaz que usan parser.py, semantica.py e interprete.py: si se
# cambian, hay que avisar al grupo.
#
# Reglas de diseño (sección 6.4.7 del enunciado):
#   - Un tipo de nodo por cada construcción de la gramática.
#   - Cada nodo guarda la línea y la columna donde empieza (desde 1), para que
#     los mensajes semánticos apunten al lugar correcto.
#   - Los nodos NO guardan resultados de ejecución: el árbol se recorre dos
#     veces (semántica y simulación) y debe quedar igual después de cada pasada.
# -----------------------------------------------------------------------------

from dataclasses import dataclass, field, fields


@dataclass
class Nodo:
    """Clase base de todos los nodos.

    linea y columna se declaran kw_only=True (solo por nombre). Así no chocan
    con los campos posicionales de las subclases: sin kw_only, Python no deja
    poner campos sin valor por defecto después de campos que sí lo tienen.
    """
    linea: int = field(default=0, kw_only=True)
    columna: int = field(default=0, kw_only=True)


# =============================================================================
# Programa y bloques
# =============================================================================

@dataclass
class Programa(Nodo):
    sentencias: list            # lista de nodos de sentencia (puede estar vacía)


@dataclass
class Bloque(Nodo):
    sentencias: list            # BEGIN ... END


# =============================================================================
# Comandos
# =============================================================================
# Los comandos que reciben un argumento lo guardan en "argumento". Si el
# programa lo omite (por ejemplo "AVANZAR;"), el parser lo acepta y deja
# argumento = None: la semántica es quien reporta el argumento obligatorio.

@dataclass
class Asignar(Nodo):
    nombre: str                 # SET nombre = expr;
    expr: Nodo


@dataclass
class Avanzar(Nodo):
    argumento: Nodo | None      # kilómetros


@dataclass
class Descansar(Nodo):
    pass


@dataclass
class Comer(Nodo):
    argumento: Nodo | None      # unidades de comida


@dataclass
class Comprar(Nodo):
    argumento: Nodo | None      # unidades de comida


@dataclass
class Trabajar(Nodo):
    argumento: Nodo | None      # horas


@dataclass
class Evento(Nodo):
    nombre: str | None          # TRANQUE, LLUVIA, PARCIAL (lo valida la semántica)


@dataclass
class Mostrar(Nodo):
    argumento: Nodo | None      # texto o expresión a imprimir


@dataclass
class Estado(Nodo):
    pass


# =============================================================================
# Control de flujo
# =============================================================================

@dataclass
class Si(Nodo):
    condicion: Nodo
    entonces: list              # sentencias de la rama THEN
    si_no: list                 # sentencias de la rama ELSE ([] si no hay ELSE)


@dataclass
class Repetir(Nodo):
    veces: Nodo                 # REPEAT veces TIMES ... ENDREPEAT
    cuerpo: list


# =============================================================================
# Expresiones
# =============================================================================

@dataclass
class BinOp(Nodo):
    op: str                     # '+', '-', '*', '/', '==', '!=', '>', '<', '>=', '<=', 'AND', 'OR'
    izq: Nodo
    der: Nodo


@dataclass
class UnOp(Nodo):
    op: str                     # '-' (negativo) o 'NOT'
    expr: Nodo


@dataclass
class Numero(Nodo):
    valor: int


@dataclass
class Cadena(Nodo):
    valor: str


@dataclass
class Booleano(Nodo):
    valor: bool


@dataclass
class Variable(Nodo):
    nombre: str


# =============================================================================
# Impresión del árbol (modo --debug)
# =============================================================================

def formatear_ast(raiz):
    """Devuelve el árbol como texto indentado, un nodo por línea.

    Cada nodo muestra su tipo y su posición; debajo van sus campos con el
    nombre del campo. Recorre el árbol con una pila en lugar de recursión, así
    que no tiene límite de profundidad. Aporte de P3.

    Ejemplo:
        Avanzar (línea 5, col 3)
          argumento: Numero (línea 5, col 11)
            valor: 5
    """
    lineas = []
    pendientes = [(raiz, "", 0)]          # (valor, etiqueta, nivel de sangría)
    while pendientes:
        valor, etiqueta, nivel = pendientes.pop()
        prefijo = "  " * nivel + etiqueta
        if isinstance(valor, Nodo):
            lineas.append(f"{prefijo}{type(valor).__name__} "
                          f"(línea {valor.linea}, col {valor.columna})")
            hijos = [
                (getattr(valor, campo.name), f"{campo.name}: ", nivel + 1)
                for campo in fields(valor)
                if campo.name not in ("linea", "columna")
            ]
            # La pila saca el último primero: se invierte para conservar el orden.
            pendientes.extend(reversed(hijos))
        elif isinstance(valor, list) and valor:
            lineas.append(prefijo.rstrip())
            pendientes.extend((hijo, "", nivel + 1) for hijo in reversed(valor))
        else:
            # Valores simples (números, textos, None) y listas vacías
            lineas.append(f"{prefijo}{valor!r}")
    return "\n".join(lineas)
