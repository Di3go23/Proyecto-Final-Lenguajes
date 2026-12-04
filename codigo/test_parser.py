# -----------------------------------------------------------------------------
# test_parser.py - Pruebas automáticas del analizador sintáctico (P2)
#
# Usa solo unittest (biblioteca estándar de Python).
# Ejecutar desde la carpeta codigo/:
#     python3 -m unittest test_parser -v
# -----------------------------------------------------------------------------

import io
import os
import unittest
from contextlib import redirect_stdout

import ply.yacc as yacc
import parser as modulo_parser
from parser import analizar
from ast_nodos import (
    Programa, Bloque, Asignar, Avanzar, Descansar, Comer, Comprar, Trabajar,
    Evento, Mostrar, Estado, Si, Repetir, BinOp, UnOp, Numero, Cadena,
    Booleano, Variable,
)

CARPETA_PRUEBAS = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               '..', 'pruebas')


def analizar_silencioso(texto):
    """Devuelve (arbol, errores_lexicos, errores_sintacticos) sin imprimir."""
    with redirect_stdout(io.StringIO()):
        return analizar(texto)


def expr_de(texto_expr):
    """AST de una expresión, envuelta en MOSTRAR para poder analizarla."""
    arbol, el, es = analizar_silencioso(f'MOSTRAR {texto_expr};')
    assert not el and not es, (el, es)
    return arbol.sentencias[0].argumento


def forma(nodo):
    """Versión compacta de una expresión, sin líneas ni columnas.

    Ejemplo: 2 + 3 * 4  ->  ('+', 2, ('*', 3, 4))
    """
    if isinstance(nodo, BinOp):
        return (nodo.op, forma(nodo.izq), forma(nodo.der))
    if isinstance(nodo, UnOp):
        return (nodo.op, forma(nodo.expr))
    if isinstance(nodo, Variable):
        return nodo.nombre
    return nodo.valor


class TestConstruccion(unittest.TestCase):

    def test_gramatica_sin_conflictos(self):
        registro = io.StringIO()
        modulo_parser.construir_parser(registro=yacc.PlyLogger(registro))
        self.assertNotIn('conflict', registro.getvalue())
        self.assertNotIn('ERROR', registro.getvalue())

    def test_sin_precedencia_hay_conflictos(self):
        # Demuestra para qué sirve la tabla de precedencia: sin ella, la
        # regla ambigua de expresiones produce conflictos shift/reduce.
        original = modulo_parser.precedence
        try:
            modulo_parser.precedence = (('right', 'UMENOS'),)
            registro = io.StringIO()
            modulo_parser.construir_parser(registro=yacc.PlyLogger(registro))
            self.assertIn('shift/reduce conflict', registro.getvalue())
        finally:
            modulo_parser.precedence = original


class TestComandos(unittest.TestCase):

    def test_los_nueve_comandos(self):
        texto = ('SET x = 1;\nAVANZAR 5;\nDESCANSAR;\nCOMER 2;\nCOMPRAR 3;\n'
                 'TRABAJAR 2;\nEVENTO TRANQUE;\nMOSTRAR "Hola";\nESTADO;')
        arbol, el, es = analizar_silencioso(texto)
        self.assertEqual((el, es), ([], []))
        self.assertIsInstance(arbol, Programa)
        self.assertEqual([type(n) for n in arbol.sentencias],
                         [Asignar, Avanzar, Descansar, Comer, Comprar,
                          Trabajar, Evento, Mostrar, Estado])
        self.assertEqual(arbol.sentencias[0].nombre, 'x')
        self.assertEqual(arbol.sentencias[6].nombre, 'TRANQUE')
        self.assertEqual(arbol.sentencias[7].argumento, Cadena('Hola', linea=8, columna=9))

    def test_linea_y_columna_de_cada_comando(self):
        arbol, _, _ = analizar_silencioso('ESTADO;\n\n   AVANZAR 5;')
        avanzar = arbol.sentencias[1]
        self.assertEqual((avanzar.linea, avanzar.columna), (3, 4))
        self.assertEqual((avanzar.argumento.linea, avanzar.argumento.columna), (3, 12))

    def test_argumento_omitido_lo_decide_la_semantica(self):
        arbol, el, es = analizar_silencioso('AVANZAR;\nCOMER;\nEVENTO;\nMOSTRAR;')
        self.assertEqual((el, es), ([], []))
        self.assertIsNone(arbol.sentencias[0].argumento)
        self.assertIsNone(arbol.sentencias[1].argumento)
        self.assertIsNone(arbol.sentencias[2].nombre)
        self.assertIsNone(arbol.sentencias[3].argumento)

    def test_programa_vacio_o_solo_comentarios(self):
        for texto in ('', '# nada\n// tampoco\n'):
            arbol, el, es = analizar_silencioso(texto)
            self.assertEqual((el, es), ([], []))
            self.assertEqual(arbol.sentencias, [])


class TestEstructuras(unittest.TestCase):

    def test_if_sin_else(self):
        arbol, _, es = analizar_silencioso('IF km > 5 THEN DESCANSAR; ENDIF')
        self.assertEqual(es, [])
        si = arbol.sentencias[0]
        self.assertIsInstance(si, Si)
        self.assertEqual(forma(si.condicion), ('>', 'km', 5))
        self.assertEqual(len(si.entonces), 1)
        self.assertEqual(si.si_no, [])

    def test_if_con_else(self):
        arbol, _, es = analizar_silencioso(
            'IF energia < 50 THEN DESCANSAR; ELSE TRABAJAR 2; EVENTO LLUVIA; ENDIF')
        self.assertEqual(es, [])
        si = arbol.sentencias[0]
        self.assertEqual([type(n) for n in si.entonces], [Descansar])
        self.assertEqual([type(n) for n in si.si_no], [Trabajar, Evento])

    def test_else_anidado_pertenece_al_if_interior(self):
        # El caso del "else colgante": como cada IF cierra con ENDIF, el ELSE
        # solo puede ser del IF interior, que es el que sigue abierto.
        arbol, _, es = analizar_silencioso(
            'IF a THEN IF b THEN AVANZAR 1; ELSE COMER 1; ENDIF ENDIF')
        self.assertEqual(es, [])
        exterior = arbol.sentencias[0]
        interior = exterior.entonces[0]
        self.assertEqual(exterior.si_no, [])
        self.assertEqual([type(n) for n in interior.si_no], [Comer])

    def test_repeat(self):
        arbol, _, es = analizar_silencioso('REPEAT 3 TIMES AVANZAR 5; COMER 1; ENDREPEAT')
        self.assertEqual(es, [])
        rep = arbol.sentencias[0]
        self.assertIsInstance(rep, Repetir)
        self.assertEqual(forma(rep.veces), 3)
        self.assertEqual([type(n) for n in rep.cuerpo], [Avanzar, Comer])

    def test_begin_end(self):
        arbol, _, es = analizar_silencioso('BEGIN COMER 1; DESCANSAR; END')
        self.assertEqual(es, [])
        self.assertIsInstance(arbol.sentencias[0], Bloque)
        self.assertEqual(len(arbol.sentencias[0].sentencias), 2)

    def test_estructuras_anidadas(self):
        texto = ('REPEAT 2 TIMES\n'
                 '  IF km < 30 THEN\n'
                 '    BEGIN AVANZAR 5; EVENTO TRANQUE; END\n'
                 '  ENDIF\n'
                 'ENDREPEAT')
        arbol, _, es = analizar_silencioso(texto)
        self.assertEqual(es, [])
        bloque = arbol.sentencias[0].cuerpo[0].entonces[0]
        self.assertIsInstance(bloque, Bloque)
        self.assertEqual((bloque.linea, bloque.columna), (3, 5))

    def test_ejemplo_del_readme(self):
        texto = ('# Primer día rumbo a la UTP\nSET porcion = 2;\nCOMPRAR 3;\n'
                 'REPEAT 3 TIMES\n  AVANZAR 5;\nENDREPEAT\nCOMER porcion;\n'
                 'IF energia < 50 THEN\n  DESCANSAR;\nELSE\n  BEGIN\n'
                 '    TRABAJAR 2;\n    EVENTO TRANQUE;\n  END\nENDIF\n'
                 'ESTADO;  // muestra el estado final\n')
        arbol, el, es = analizar_silencioso(texto)
        self.assertEqual((el, es), ([], []))
        self.assertEqual([type(n) for n in arbol.sentencias],
                         [Asignar, Comprar, Repetir, Comer, Si, Estado])


class TestPrecedencia(unittest.TestCase):

    def test_multiplicacion_antes_que_suma(self):
        self.assertEqual(forma(expr_de('2 + 3 * 4')), ('+', 2, ('*', 3, 4)))
        self.assertEqual(forma(expr_de('2 * 3 + 4')), ('+', ('*', 2, 3), 4))

    def test_asociatividad_izquierda(self):
        self.assertEqual(forma(expr_de('10 - 3 - 2')), ('-', ('-', 10, 3), 2))
        self.assertEqual(forma(expr_de('8 / 4 / 2')), ('/', ('/', 8, 4), 2))

    def test_parentesis(self):
        self.assertEqual(forma(expr_de('(2 + 3) * 4')), ('*', ('+', 2, 3), 4))

    def test_menos_unario(self):
        self.assertEqual(forma(expr_de('-3')), ('-', 3))
        self.assertEqual(forma(expr_de('-a * b')), ('*', ('-', 'a'), 'b'))
        self.assertEqual(forma(expr_de('5 - -2')), ('-', 5, ('-', 2)))

    def test_aritmetica_antes_que_comparacion(self):
        self.assertEqual(forma(expr_de('km + 5 >= 30')), ('>=', ('+', 'km', 5), 30))

    def test_and_antes_que_or(self):
        self.assertEqual(forma(expr_de('a OR b AND c')), ('OR', 'a', ('AND', 'b', 'c')))

    def test_not(self):
        self.assertEqual(forma(expr_de('NOT x != y')), ('NOT', ('!=', 'x', 'y')))
        self.assertEqual(forma(expr_de('NOT a AND b')), ('AND', ('NOT', 'a'), 'b'))

    def test_literales(self):
        self.assertEqual(expr_de('TRUE'), Booleano(True, linea=1, columna=9))
        self.assertEqual(expr_de('FALSE').valor, False)
        self.assertEqual(expr_de('"hola"'), Cadena('hola', linea=1, columna=9))
        self.assertEqual(expr_de('42'), Numero(42, linea=1, columna=9))

    def test_comparaciones_encadenadas_son_error(self):
        _, _, es = analizar_silencioso('IF 1 < km < 30 THEN ESTADO; ENDIF')
        self.assertEqual(len(es), 1)
        self.assertIn("col 11", es[0])

    def test_comparaciones_con_parentesis_si(self):
        self.assertEqual(forma(expr_de('(a <= b) == (c >= d)')),
                         ('==', ('<=', 'a', 'b'), ('>=', 'c', 'd')))


class TestErrores(unittest.TestCase):

    def test_formato_del_mensaje(self):
        _, _, es = analizar_silencioso('SET = 3;')
        self.assertEqual(es, ["[Error sintáctico] línea 1, col 5: no se esperaba '='"])

    def test_falta_punto_y_coma(self):
        _, _, es = analizar_silencioso('AVANZAR 5\nDESCANSAR;')
        self.assertEqual(len(es), 1)
        self.assertIn("línea 2, col 1: no se esperaba 'DESCANSAR'", es[0])
        self.assertIn("¿falta un ';'", es[0])

    def test_varios_errores_en_una_ejecucion(self):
        texto = 'SET x = ;\nAVANZAR 5;\nCOMER (2;\nESTADO;\nMOSTRAR x + * 3;\nDESCANSAR;'
        arbol, _, es = analizar_silencioso(texto)
        self.assertEqual([e.split(':')[0] for e in es],
                         ['[Error sintáctico] línea 1, col 9',
                          '[Error sintáctico] línea 3, col 9',
                          '[Error sintáctico] línea 5, col 13'])
        # Las instrucciones correctas se siguen reconociendo
        self.assertEqual([type(n) for n in arbol.sentencias], [Avanzar, Estado, Descansar])

    def test_error_dentro_de_un_bloque(self):
        texto = 'IF km > 5 THEN\n  AVANZAR (;\n  DESCANSAR;\nENDIF\nESTADO;'
        arbol, _, es = analizar_silencioso(texto)
        self.assertEqual(len(es), 1)
        self.assertIn('línea 2', es[0])
        self.assertEqual([type(n) for n in arbol.sentencias], [Si, Estado])

    def test_fin_de_archivo_inesperado(self):
        arbol, _, es = analizar_silencioso('IF km > 5 THEN\n  DESCANSAR;\n')
        self.assertEqual(len(es), 1)
        self.assertIn('línea 3', es[0])
        self.assertIn('ENDIF', es[0])
        self.assertIsInstance(arbol, Programa)   # siempre devuelve un Programa

    def test_bloque_vacio(self):
        _, _, es = analizar_silencioso('BEGIN END')
        self.assertEqual(len(es), 1)
        self.assertIn("no se esperaba 'END'", es[0])

    def test_errores_lexicos_y_sintacticos_juntos(self):
        _, el, es = analizar_silencioso('AVANZAR 5 @;\nSET = 3;\nESTADO;')
        self.assertEqual(len(el), 1)
        self.assertIn('[Error léxico] línea 1, col 11', el[0])
        self.assertEqual(len(es), 1)
        self.assertIn('[Error sintáctico] línea 2, col 5', es[0])

    def test_minusculas_no_son_palabras_reservadas(self):
        _, _, es = analizar_silencioso('avanzar 5;')
        self.assertEqual(len(es), 1)


class TestProgramasDePrueba(unittest.TestCase):

    def leer(self, ruta):
        with open(os.path.join(CARPETA_PRUEBAS, ruta), encoding='utf-8-sig') as f:
            return f.read()

    def test_programas_validos_del_lexer_tambien_son_sintacticamente_validos(self):
        for nombre in ('01_comandos_basicos.dsl', '02_estructuras_control.dsl',
                       '03_operadores.dsl', '04_booleanos_identificadores.dsl',
                       '05_comentarios.dsl', '07_casos_limite.dsl'):
            with self.subTest(nombre=nombre):
                _, el, es = analizar_silencioso(self.leer(os.path.join('lexer', nombre)))
                self.assertEqual((el, es), ([], []))

    def test_programas_del_parser(self):
        _, el, es = analizar_silencioso(self.leer('parser/01_valido_completo.dsl'))
        self.assertEqual((el, es), ([], []))
        _, el, es = analizar_silencioso(self.leer('parser/02_errores_sintacticos.dsl'))
        self.assertEqual(el, [])
        self.assertEqual(len(es), 4)


if __name__ == '__main__':
    unittest.main()
