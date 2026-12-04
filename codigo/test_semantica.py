# -----------------------------------------------------------------------------
# test_semantica.py - Pruebas del analizador semántico (P4)
#
# Usa solo unittest (biblioteca estándar de Python).
# Ejecutar desde la carpeta codigo/:
#     python3 -m unittest test_semantica -v
# -----------------------------------------------------------------------------

import io
import os
import unittest
from contextlib import redirect_stdout

from parser import analizar as analizar_sintaxis
from semantica import (
    analizar,
    obtener_tabla_simbolos,
    TIPO_NUMERO,
    TIPO_TEXTO,
    TIPO_BOOLEANO,
)

CARPETA_PRUEBAS = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), '..', 'pruebas'
)


def analizar_codigo(codigo):
    """Parsea un texto DSL y ejecuta el análisis semántico."""
    with redirect_stdout(io.StringIO()):
        arbol, err_lex, err_sint = analizar_sintaxis(codigo)
    assert not err_lex and not err_sint, f"Error previo: {err_lex} {err_sint}"
    return arbol, analizar(arbol)


class TestTablaDeSimbolos(unittest.TestCase):

    def test_variables_del_juego_predeclaradas(self):
        arbol, _ = analizar_codigo('')
        tabla, errores = obtener_tabla_simbolos(arbol)
        self.assertEqual(errores, [])
        for var in ('salud', 'energia', 'dinero', 'comida', 'km', 'dia'):
            self.assertEqual(tabla[var], TIPO_NUMERO)

    def test_registro_de_tipos_en_set(self):
        codigo = (
            'SET pasos = 5;\n'
            'SET nombre = "Ana";\n'
            'SET listo = TRUE;\n'
            'SET comparacion = km < 30;\n'
        )
        arbol, _ = analizar_codigo(codigo)
        tabla, errores = obtener_tabla_simbolos(arbol)
        self.assertEqual(errores, [])
        self.assertEqual(tabla['pasos'], TIPO_NUMERO)
        self.assertEqual(tabla['nombre'], TIPO_TEXTO)
        self.assertEqual(tabla['listo'], TIPO_BOOLEANO)
        self.assertEqual(tabla['comparacion'], TIPO_BOOLEANO)


class TestVariableNoDeclarada(unittest.TestCase):

    def test_variable_no_declarada_en_comando(self):
        _, errores = analizar_codigo('MOSTRAR gasolina;')
        self.assertEqual(len(errores), 1)
        self.assertIn('[Error semántico] línea 1, col 9:', errores[0])
        self.assertIn('gasolina', errores[0])

    def test_autodeclaracion_invalida(self):
        _, errores = analizar_codigo('SET x = x + 1;')
        self.assertEqual(len(errores), 1)
        self.assertIn("'x'", errores[0])

    def test_variable_declarada_despues_de_usarse(self):
        _, errores = analizar_codigo('AVANZAR pasos;\nSET pasos = 3;')
        self.assertEqual(len(errores), 1)
        self.assertIn('línea 1, col 9:', errores[0])


class TestTiposIncompatibles(unittest.TestCase):

    def test_sumar_texto_con_numero(self):
        _, errores = analizar_codigo('MOSTRAR "hola" + 5;')
        self.assertEqual(len(errores), 1)
        self.assertIn('línea 1, col 16:', errores[0])
        self.assertIn('+', errores[0])

    def test_condicion_if_no_booleana(self):
        _, errores = analizar_codigo('IF 5 THEN DESCANSAR; ENDIF')
        self.assertEqual(len(errores), 1)
        self.assertIn('línea 1, col 4:', errores[0])
        self.assertIn('booleano', errores[0])

    def test_repeat_con_texto(self):
        _, errores = analizar_codigo('REPEAT "tres" TIMES DESCANSAR; ENDREPEAT')
        self.assertEqual(len(errores), 1)
        self.assertIn('REPEAT', errores[0])

    def test_operadores_logicos_y_unarios(self):
        codigo = (
            'SET a = NOT 5;\n'
            'SET b = -"hola";\n'
            'SET c = TRUE AND 1;\n'
            'SET d = "x" < 2;\n'
            'SET e = "x" == 2;\n'
        )
        _, errores = analizar_codigo(codigo)
        self.assertEqual(len(errores), 5)

    def test_asignar_texto_a_variable_del_juego(self):
        _, errores = analizar_codigo('SET salud = "alta";')
        self.assertEqual(len(errores), 1)
        self.assertIn('salud', errores[0])


class TestArgumentosObligatoriosYPositivos(unittest.TestCase):

    def test_argumentos_faltantes(self):
        codigo = (
            'AVANZAR;\n'
            'COMER;\n'
            'COMPRAR;\n'
            'TRABAJAR;\n'
            'MOSTRAR;\n'
            'EVENTO;\n'
        )
        _, errores = analizar_codigo(codigo)
        self.assertEqual(len(errores), 6)

    def test_argumentos_negativos_o_cero(self):
        codigo = (
            'AVANZAR -3;\n'
            'COMER 0;\n'
            'COMPRAR -1;\n'
            'TRABAJAR 0;\n'
            'REPEAT 0 TIMES DESCANSAR; ENDREPEAT\n'
        )
        _, errores = analizar_codigo(codigo)
        self.assertEqual(len(errores), 5)

    def test_mostrar_permite_negativos_y_cero(self):
        _, errores = analizar_codigo('MOSTRAR -3;\nMOSTRAR 0;\nMOSTRAR TRUE;')
        self.assertEqual(errores, [])


class TestLimitesDelJuego(unittest.TestCase):

    def test_salud_fuera_de_rango(self):
        _, errores = analizar_codigo('SET salud = 150;\nSET salud = -5;')
        self.assertEqual(len(errores), 2)
        self.assertIn('línea 1, col 1:', errores[0])
        self.assertIn('línea 2, col 1:', errores[1])

    def test_otros_limites_del_juego(self):
        codigo = (
            'SET energia = 101;\n'
            'SET km = 31;\n'
            'SET dinero = -1;\n'
            'SET comida = -2;\n'
            'SET dia = 0;\n'
        )
        _, errores = analizar_codigo(codigo)
        self.assertEqual(len(errores), 5)

    def test_evento_inexistente(self):
        _, errores = analizar_codigo('EVENTO TERREMOTO;')
        self.assertEqual(len(errores), 1)
        self.assertIn('TERREMOTO', errores[0])

    def test_eventos_validos(self):
        _, errores = analizar_codigo(
            'EVENTO TRANQUE;\nEVENTO LLUVIA;\nEVENTO PARCIAL;'
        )
        self.assertEqual(errores, [])


class TestFormatoYComportamiento(unittest.TestCase):

    def test_reporta_todos_los_errores_sin_imprimir(self):
        codigo = (
            'SET salud = 150;\n'
            'AVANZAR -3;\n'
            'MOSTRAR gasolina;\n'
            'EVENTO TERREMOTO;\n'
            'SET x = "a" + 1;\n'
        )
        salida = io.StringIO()
        with redirect_stdout(salida):
            arbol, err_lex, err_sint = analizar_sintaxis(codigo)
            self.assertEqual(err_lex, [])
            self.assertEqual(err_sint, [])
            antes = repr(arbol)
            errores = analizar(arbol)
        self.assertEqual(salida.getvalue(), '')
        self.assertEqual(repr(arbol), antes)
        self.assertEqual(len(errores), 5)
        for err in errores:
            self.assertRegex(err, r'^\[Error semántico\] línea \d+, col \d+: .+')

    def test_programas_validos_del_repositorio(self):
        rutas = [
            os.path.join(CARPETA_PRUEBAS, 'ast', '01_ejemplo_readme.dsl'),
            os.path.join(CARPETA_PRUEBAS, 'parser', '01_valido_completo.dsl'),
        ]
        for ruta in rutas:
            with open(ruta, encoding='utf-8') as f:
                _, errores = analizar_codigo(f.read())
            self.assertEqual(errores, [], f"Falló {ruta}: {errores}")


if __name__ == '__main__':
    unittest.main()
