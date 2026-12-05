"""Simulación de UTP Trail sobre el AST validado."""

from operator import add, sub, mul, floordiv, eq, ne, lt, le, gt, ge

from ast_nodos import (
    Asignar, Avanzar, BinOp, Bloque, Booleano, Cadena, Comer, Comprar,
    Descansar, Estado, Evento, Mostrar, Numero, Repetir, Si, Trabajar,
    UnOp, Variable,
)

META = 30
OPERACIONES = {
    "+": add, "-": sub, "*": mul, "/": floordiv,
    "==": eq, "!=": ne, "<": lt, "<=": le, ">": gt, ">=": ge,
}


class ErrorSimulacion(Exception):
    def __init__(self, nodo, mensaje):
        super().__init__(
            f"[Error de simulación] línea {nodo.linea}, col {nodo.columna}: {mensaje}"
        )


class Partida:
    def __init__(self):
        self.estado = dict(dia=1, km=0, salud=100, energia=100, dinero=20, comida=10)
        self.variables = {}

    def resultado(self):
        if self.estado["salud"] == 0:
            return "Perdiste: la salud llegó a 0."
        if self.estado["km"] >= META:
            return "Ganaste: llegaste a la UTP."
        return None

    def mostrar_estado(self, etiqueta):
        e = self.estado
        print(
            f"{etiqueta} | Día {e['dia']} | Km {e['km']}/{META} | "
            f"Salud {e['salud']} | Energía {e['energia']} | "
            f"Dinero ${e['dinero']} | Comida {e['comida']}"
        )

    def evaluar(self, nodo):
        if isinstance(nodo, (Numero, Cadena, Booleano)):
            return nodo.valor
        if isinstance(nodo, Variable):
            if nodo.nombre in self.estado:
                return self.estado[nodo.nombre]
            if nodo.nombre in self.variables:
                return self.variables[nodo.nombre]
            raise ErrorSimulacion(nodo, f"'{nodo.nombre}' no tiene un valor en esta ruta")

        if isinstance(nodo, UnOp):
            valor = self.evaluar(nodo.expr)
            if nodo.op == "NOT" and type(valor) is bool:
                return not valor
            if nodo.op == "-" and type(valor) is int:
                return -valor
            raise ErrorSimulacion(nodo, f"operando inválido para '{nodo.op}'")

        if isinstance(nodo, BinOp):
            return self.evaluar_binaria(nodo)
        raise ErrorSimulacion(nodo, "expresión desconocida")

    def evaluar_binaria(self, nodo):
        izquierda = self.evaluar(nodo.izq)
        op = nodo.op
        if op in ("AND", "OR"):
            if type(izquierda) is not bool:
                raise ErrorSimulacion(nodo, f"'{op}' requiere valores booleanos")
            if (op == "AND" and not izquierda) or (op == "OR" and izquierda):
                return izquierda
            return self.booleano(nodo.der)

        derecha = self.evaluar(nodo.der)
        if op in ("==", "!="):
            compatibles = type(izquierda) is type(derecha)
        else:
            compatibles = type(izquierda) is int and type(derecha) is int
        if not compatibles:
            raise ErrorSimulacion(nodo, f"operandos incompatibles para '{op}'")
        if op == "/" and derecha == 0:
            raise ErrorSimulacion(nodo, "división entre cero")
        return OPERACIONES[op](izquierda, derecha)

    def booleano(self, nodo):
        valor = self.evaluar(nodo)
        if type(valor) is not bool:
            raise ErrorSimulacion(nodo, "se esperaba un valor booleano")
        return valor

    def cantidad(self, nodo):
        valor = self.evaluar(nodo)
        if type(valor) is not int or valor <= 0:
            raise ErrorSimulacion(nodo, "se esperaba un entero positivo")
        return valor

    def recorrer(self, sentencias):
        for nodo in sentencias:
            if self.resultado():
                break
            if isinstance(nodo, Bloque):
                self.recorrer(nodo.sentencias)
            elif isinstance(nodo, Si):
                rama = nodo.entonces if self.booleano(nodo.condicion) else nodo.si_no
                self.recorrer(rama)
            elif isinstance(nodo, Repetir):
                for _ in range(self.cantidad(nodo.veces)):
                    self.recorrer(nodo.cuerpo)
                    if self.resultado():
                        break
            else:
                self.comando(nodo)

    def comando(self, nodo):
        e = self.estado
        nombre = type(nodo).__name__.upper()
        if isinstance(nodo, Asignar):
            nombre = f"SET {nodo.nombre}"
            if nodo.nombre in e:
                raise ErrorSimulacion(nodo, f"'{nodo.nombre}' es de solo lectura")
            self.variables[nodo.nombre] = self.evaluar(nodo.expr)
        elif isinstance(nodo, Avanzar):
            km = self.cantidad(nodo.argumento)
            e["km"] = min(META, e["km"] + km)
            e["energia"] = max(0, e["energia"] - 2 * km)
            e["comida"] = max(0, e["comida"] - 1)
        elif isinstance(nodo, Descansar):
            e["energia"] = min(100, e["energia"] + 30)
            e["dia"] += 1
        elif isinstance(nodo, Comer):
            unidades = self.cantidad(nodo.argumento)
            if unidades > e["comida"]:
                raise ErrorSimulacion(nodo, "no hay suficiente comida para COMER")
            e["comida"] -= unidades
            e["salud"] = min(100, e["salud"] + 5 * unidades)
        elif isinstance(nodo, Comprar):
            unidades = self.cantidad(nodo.argumento)
            costo = 2 * unidades
            if costo > e["dinero"]:
                raise ErrorSimulacion(nodo, "no hay suficiente dinero para COMPRAR")
            e["dinero"] -= costo
            e["comida"] += unidades
        elif isinstance(nodo, Trabajar):
            horas = self.cantidad(nodo.argumento)
            e["dinero"] += 5 * horas
            e["energia"] = max(0, e["energia"] - 5 * horas)
        elif isinstance(nodo, Evento):
            nombre = f"EVENTO {nodo.nombre}"
            if nodo.nombre == "TRANQUE":
                e["dia"] += 1
            elif nodo.nombre == "LLUVIA":
                e["salud"] = max(0, e["salud"] - 10)
            elif nodo.nombre == "PARCIAL":
                e["energia"] = max(0, e["energia"] - 20)
            else:
                raise ErrorSimulacion(nodo, f"evento desconocido: {nodo.nombre}")
        elif isinstance(nodo, Mostrar):
            valor = self.evaluar(nodo.argumento)
            print(str(valor).upper() if type(valor) is bool else valor)
        elif not isinstance(nodo, Estado):
            raise ErrorSimulacion(nodo, "comando desconocido")
        self.mostrar_estado(nombre)


def ejecutar(arbol):
    """Ejecuta una partida nueva y muestra el estado después de cada comando."""
    partida = Partida()
    partida.mostrar_estado("Inicio")
    try:
        partida.recorrer(arbol.sentencias)
    except ErrorSimulacion as error:
        print(error)
        return 1
    print(partida.resultado() or "Partida incompleta: aún no llegaste a la UTP.")
    return 0
