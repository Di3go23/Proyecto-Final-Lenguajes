# -----------------------------------------------------------------------------
# test_main.py - Pruebas del AST impreso y del punto de entrada (P3)
#
# Usa solo unittest (biblioteca estándar de Python).
# Ejecutar desde la carpeta codigo/:
#     python3 -m unittest test_main -v
# -----------------------------------------------------------------------------

import io
import os
import sys
import tempfile
import types
import unittest
from contextlib import redirect_stdout
from unittest import mock

import main as modulo_main
from ast_nodos import formatear_ast, Programa, Avanzar, Numero
from parser import analizar

CARPETA_PRUEBAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pruebas')
EJEMPLO = os.path.join(CARPETA_PRUEBAS, 'ast', '01_ejemplo_readme.dsl')


def ejecutar_main(*argumentos, modulos=None):
    """Ejecuta main.main() y devuelve (código de salida, texto impreso).

    modulos permite reemplazar semantica e interprete por dobles de prueba.
    Si un nombre se asigna a None, se simula que el archivo no existe.
    """
    salida = io.StringIO()
    reemplazos = {}
    for nombre, modulo in (modulos or {}).items():
        reemplazos[nombre] = modulo
    with mock.patch.dict(sys.modules, reemplazos), redirect_stdout(salida):
        codigo = modulo_main.main(list(argumentos))
    return codigo, salida.getvalue()


def doble(nombre, **funciones):
    modulo = types.ModuleType(nombre)
    for clave, funcion in funciones.items():
        setattr(modulo, clave, funcion)
    return modulo


class TestFormatearAst(unittest.TestCase):

    def test_nodo_simple(self):
        nodo = Avanzar(Numero(5, linea=1, columna=9), linea=1, columna=1)
        self.assertEqual(formatear_ast(nodo),
                         "Avanzar (línea 1, col 1)\n"
                         "  argumento: Numero (línea 1, col 9)\n"
                         "    valor: 5")

    def test_listas_y_valores_vacios(self):
        with redirect_stdout(io.StringIO()):
            arbol, _, _ = analizar('IF km > 5 THEN AVANZAR; ENDIF')
        texto = formatear_ast(arbol)
        self.assertIn("argumento: None", texto)   # argumento omitido
        self.assertIn("si_no: []", texto)         # IF sin ELSE

    def test_orden_de_los_campos(self):
        with redirect_stdout(io.StringIO()):
            arbol, _, _ = analizar('IF energia < 50 THEN DESCANSAR; ELSE ESTADO; ENDIF')
        lineas = formatear_ast(arbol).splitlines()
        etiquetas = [l.strip().split(':')[0] for l in lineas if ':' in l]
        self.assertEqual(etiquetas[:5], ['sentencias', 'condicion', 'op', 'izq', 'nombre'])
        self.assertLess(etiquetas.index('entonces'), etiquetas.index('si_no'))

    def test_el_arbol_no_cambia_al_imprimirlo(self):
        with open(EJEMPLO, encoding='utf-8') as f, redirect_stdout(io.StringIO()):
            arbol, _, _ = analizar(f.read())
        antes = repr(arbol)
        formatear_ast(arbol)
        formatear_ast(arbol)
        self.assertEqual(repr(arbol), antes)


class TestMain(unittest.TestCase):

    def test_programa_valido_pasa_por_las_dos_pasadas(self):
        llamadas = []
        semantica = doble('semantica', analizar=lambda a: llamadas.append(('semantica', a)) or [])
        interprete = doble('interprete', ejecutar=lambda a: llamadas.append(('interprete', a)))
        codigo, _ = ejecutar_main(EJEMPLO, modulos={'semantica': semantica, 'interprete': interprete})
        self.assertEqual(codigo, 0)
        self.assertEqual([n for n, _ in llamadas], ['semantica', 'interprete'])
        # Las dos pasadas reciben el MISMO árbol
        self.assertIs(llamadas[0][1], llamadas[1][1])
        self.assertIsInstance(llamadas[0][1], Programa)

    def test_errores_semanticos_detienen_la_simulacion(self):
        llamadas = []
        semantica = doble('semantica', analizar=lambda a: ['[Error semántico] línea 2, col 1: prueba'])
        interprete = doble('interprete', ejecutar=lambda a: llamadas.append(a))
        codigo, salida = ejecutar_main(EJEMPLO, modulos={'semantica': semantica, 'interprete': interprete})
        self.assertEqual(codigo, 1)
        self.assertEqual(llamadas, [])
        self.assertIn('[Error semántico] línea 2, col 1: prueba', salida)

    def test_errores_sintacticos_detienen_todo(self):
        llamadas = []
        semantica = doble('semantica', analizar=lambda a: llamadas.append(a) or [])
        ruta = os.path.join(CARPETA_PRUEBAS, 'parser', '02_errores_sintacticos.dsl')
        codigo, salida = ejecutar_main(ruta, modulos={'semantica': semantica})
        self.assertEqual(codigo, 1)
        self.assertEqual(llamadas, [])
        self.assertEqual(salida.count('[Error sintáctico]'), 4)

    def test_debug_muestra_tokens_ast_y_semantica(self):
        semantica = doble('semantica', analizar=lambda a: [])
        interprete = doble('interprete', ejecutar=lambda a: print('simulando'))
        codigo, salida = ejecutar_main(EJEMPLO, '--debug',
                                       modulos={'semantica': semantica, 'interprete': interprete})
        self.assertEqual(codigo, 0)
        for seccion in ('=== Tokens ===', '=== AST ===', '=== Semántica ===', '=== Simulación ==='):
            self.assertIn(seccion, salida)
        self.assertIn('Sin errores semánticos', salida)
        self.assertIn('simulando', salida)

    def test_debug_no_repite_los_errores_lexicos(self):
        with tempfile.NamedTemporaryFile('w', suffix='.dsl', delete=False, encoding='utf-8') as f:
            f.write('AVANZAR 5 @;\n')
        try:
            codigo, salida = ejecutar_main(f.name, '--debug')
        finally:
            os.remove(f.name)
        self.assertEqual(codigo, 1)
        self.assertEqual(salida.count("carácter no reconocido '@'"), 1)

    def test_falta_semantica(self):
        codigo, salida = ejecutar_main(EJEMPLO, modulos={'semantica': None})
        self.assertEqual(codigo, 0)
        self.assertIn('semantica.py todavía no existe', salida)

    def test_archivo_inexistente(self):
        codigo, salida = ejecutar_main('no_existe.dsl')
        self.assertEqual(codigo, 2)
        self.assertIn('[Error de lectura]', salida)


if __name__ == '__main__':
    unittest.main()
