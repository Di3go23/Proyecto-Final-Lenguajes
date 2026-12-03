# -----------------------------------------------------------------------------
# test_lexer.py - Pruebas automáticas del analizador léxico de UTP Trail (P1)
#
# Usa solo unittest (biblioteca estándar de Python), sin dependencias extra.
# Ejecutar desde la carpeta codigo/:
#     python3 -m unittest test_lexer -v
#
# Los programas de ejemplo están en ../pruebas/lexer/ (separados de los
# programas válidos e inválidos de P5 en pruebas/validos y pruebas/invalidos).
# -----------------------------------------------------------------------------

import io
import os
import unittest
from contextlib import redirect_stdout

import ply
import lexer as modulo_lexer
from lexer import tokens, reservadas, construir_lexer, tokenizar, columna, columna_token

CARPETA_PRUEBAS = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               '..', 'pruebas', 'lexer')


def analizar(texto):
    """Devuelve (tokens, errores, salida_impresa) sin ensuciar la consola."""
    salida = io.StringIO()
    with redirect_stdout(salida):
        lista, errores = tokenizar(texto)
    return lista, errores, salida.getvalue()


def leer(nombre):
    with open(os.path.join(CARPETA_PRUEBAS, nombre), encoding='utf-8-sig') as f:
        return f.read()


def tipos(lista):
    return [t.type for t in lista]


def pares(lista):
    return [(t.type, t.value) for t in lista]


def cuadruplas(lista, texto):
    """(tipo, valor, línea, columna) de cada token."""
    return [(t.type, t.value, t.lineno, columna(texto, t.lexpos)) for t in lista]


class TestConfiguracion(unittest.TestCase):

    def test_ply_es_la_copia_local_311(self):
        carpeta_codigo = os.path.dirname(os.path.abspath(modulo_lexer.__file__))
        carpeta_ply = os.path.dirname(os.path.abspath(ply.__file__))
        self.assertEqual(carpeta_ply, os.path.join(carpeta_codigo, 'ply'))
        self.assertEqual(ply.__version__, '3.11')

    def test_nombres_oficiales_de_tokens(self):
        oficiales_reservadas = ('SET AVANZAR DESCANSAR COMER COMPRAR TRABAJAR EVENTO '
                                'MOSTRAR ESTADO IF THEN ELSE ENDIF REPEAT TIMES ENDREPEAT '
                                'BEGIN END AND OR NOT TRUE FALSE').split()
        oficiales_otros = ('ID NUMERO CADENA MAS MENOS POR DIV ASIGNAR IGUAL DISTINTO '
                           'MAYOR MENOR MAYORIGUAL MENORIGUAL LPAREN RPAREN PUNTOYCOMA').split()
        self.assertEqual(tokens, oficiales_reservadas + oficiales_otros)
        self.assertEqual(len(tokens), len(set(tokens)), 'tokens repetidos')
        self.assertEqual(sorted(reservadas), sorted(oficiales_reservadas))

    def test_cada_reservada_se_reconoce(self):
        for palabra in reservadas:
            lista, errores, _ = analizar(palabra)
            self.assertEqual(pares(lista), [(palabra, palabra)], palabra)
            self.assertEqual(errores, [])


class TestPruebasObligatorias(unittest.TestCase):

    def test_1_comandos_basicos(self):
        texto = leer('01_comandos_basicos.dsl')
        lista, errores, _ = analizar(texto)
        self.assertEqual(errores, [])
        self.assertEqual(pares(lista), [
            ('SET', 'SET'), ('ID', 'porcion'), ('ASIGNAR', '='), ('NUMERO', 2), ('PUNTOYCOMA', ';'),
            ('AVANZAR', 'AVANZAR'), ('NUMERO', 5), ('PUNTOYCOMA', ';'),
            ('DESCANSAR', 'DESCANSAR'), ('PUNTOYCOMA', ';'),
            ('COMER', 'COMER'), ('NUMERO', 2), ('PUNTOYCOMA', ';'),
            ('COMPRAR', 'COMPRAR'), ('NUMERO', 3), ('PUNTOYCOMA', ';'),
            ('TRABAJAR', 'TRABAJAR'), ('NUMERO', 2), ('PUNTOYCOMA', ';'),
            ('EVENTO', 'EVENTO'), ('ID', 'TRANQUE'), ('PUNTOYCOMA', ';'),
            ('MOSTRAR', 'MOSTRAR'), ('CADENA', 'Hola UTP'), ('PUNTOYCOMA', ';'),
            ('ESTADO', 'ESTADO'), ('PUNTOYCOMA', ';'),
        ])
        # Primera línea con línea y columna (como en el ejemplo del enunciado)
        self.assertEqual(cuadruplas(lista, texto)[:5], [
            ('SET', 'SET', 1, 1), ('ID', 'porcion', 1, 5), ('ASIGNAR', '=', 1, 13),
            ('NUMERO', 2, 1, 15), ('PUNTOYCOMA', ';', 1, 16),
        ])
        self.assertEqual([t.lexpos for t in lista[:5]], [0, 4, 12, 14, 15])
        # La última instrucción está en la línea 9
        self.assertEqual(lista[-1].lineno, 9)

    def test_2_estructuras_control(self):
        texto = leer('02_estructuras_control.dsl')
        lista, errores, _ = analizar(texto)
        self.assertEqual(errores, [])
        self.assertEqual(tipos(lista), [
            'IF', 'ID', 'MENOR', 'NUMERO', 'THEN',
            'DESCANSAR', 'PUNTOYCOMA',
            'ELSE',
            'TRABAJAR', 'NUMERO', 'PUNTOYCOMA',
            'ENDIF',
            'REPEAT', 'NUMERO', 'TIMES',
            'AVANZAR', 'NUMERO', 'PUNTOYCOMA',
            'ENDREPEAT',
            'BEGIN',
            'COMER', 'NUMERO', 'PUNTOYCOMA',
            'DESCANSAR', 'PUNTOYCOMA',
            'END',
        ])
        # Las palabras compuestas no se parten: ENDIF no es END + IF
        lineas = {t.type: t.lineno for t in lista}
        self.assertEqual(lineas['ENDIF'], 5)
        self.assertEqual(lineas['ENDREPEAT'], 8)
        self.assertEqual(lineas['END'], 12)
        # Columna con sangría: "  DESCANSAR;" en la línea 2 empieza en la col 3
        descansar = lista[5]
        self.assertEqual((descansar.lineno, columna(texto, descansar.lexpos)), (2, 3))

    def test_3_operadores(self):
        texto = leer('03_operadores.dsl')
        lista, errores, _ = analizar(texto)
        self.assertEqual(errores, [])
        self.assertEqual(pares(lista), [
            ('SET', 'SET'), ('ID', 'resultado'), ('ASIGNAR', '='),
            ('LPAREN', '('), ('NUMERO', 5), ('MAS', '+'), ('NUMERO', 3), ('RPAREN', ')'),
            ('POR', '*'), ('NUMERO', 2), ('PUNTOYCOMA', ';'),
            ('IF', 'IF'), ('ID', 'resultado'), ('MAYORIGUAL', '>='), ('NUMERO', 10),
            ('AND', 'AND'), ('ID', 'resultado'), ('DISTINTO', '!='), ('NUMERO', 15),
            ('THEN', 'THEN'),
            ('MOSTRAR', 'MOSTRAR'), ('CADENA', 'Correcto'), ('PUNTOYCOMA', ';'),
            ('ENDIF', 'ENDIF'),
        ])

    def test_4_booleanos_e_identificadores(self):
        lista, errores, _ = analizar(leer('04_booleanos_identificadores.dsl'))
        self.assertEqual(errores, [])
        self.assertEqual(pares(lista)[:10], [
            ('SET', 'SET'), ('ID', 'activo'), ('ASIGNAR', '='), ('TRUE', 'TRUE'), ('PUNTOYCOMA', ';'),
            ('SET', 'SET'), ('ID', 'terminado'), ('ASIGNAR', '='), ('FALSE', 'FALSE'), ('PUNTOYCOMA', ';'),
        ])
        variables = [t.value for t in lista if t.type == 'ID'][2:]
        self.assertEqual(variables, ['salud', 'energia', 'dinero', 'comida', 'km', 'dia'])

    def test_5_comentarios(self):
        texto = leer('05_comentarios.dsl')
        lista, errores, _ = analizar(texto)
        self.assertEqual(errores, [])
        self.assertEqual(cuadruplas(lista, texto), [
            ('SET', 'SET', 2, 1), ('ID', 'porcion', 2, 5), ('ASIGNAR', '=', 2, 13),
            ('NUMERO', 2, 2, 15), ('PUNTOYCOMA', ';', 2, 16),
            ('AVANZAR', 'AVANZAR', 4, 1), ('NUMERO', 5, 4, 9), ('PUNTOYCOMA', ';', 4, 10),
        ])

    def test_6_errores_lexicos(self):
        texto = leer('06_errores_lexicos.dsl')
        lista, errores, salida = analizar(texto)
        self.assertEqual(errores, [
            "[Error léxico] línea 2, col 9: carácter no reconocido '@'",
            "[Error léxico] línea 3, col 7: carácter no reconocido '$'",
        ])
        # Los errores también se imprimen
        self.assertEqual(salida.splitlines(), errores)
        # El análisis continúa: se reconocen todos los tokens válidos
        self.assertEqual(cuadruplas(lista, texto), [
            ('SET', 'SET', 1, 1), ('ID', 'porcion', 1, 5), ('ASIGNAR', '=', 1, 13),
            ('NUMERO', 2, 1, 15), ('PUNTOYCOMA', ';', 1, 16),
            ('AVANZAR', 'AVANZAR', 2, 1), ('NUMERO', 5, 2, 11), ('PUNTOYCOMA', ';', 2, 12),
            ('COMER', 'COMER', 3, 1), ('PUNTOYCOMA', ';', 3, 8),
            ('MOSTRAR', 'MOSTRAR', 4, 1), ('CADENA', 'Hola', 4, 9), ('PUNTOYCOMA', ';', 4, 15),
            ('DESCANSAR', 'DESCANSAR', 5, 1), ('PUNTOYCOMA', ';', 5, 10),
        ])


class TestCasosAdicionales(unittest.TestCase):

    def test_cadena_vacia_y_con_espacios(self):
        lista, errores, _ = analizar('MOSTRAR ""; MOSTRAR "  a   b  ";')
        self.assertEqual(errores, [])
        self.assertEqual([t.value for t in lista if t.type == 'CADENA'], ['', '  a   b  '])

    def test_cadena_con_simbolos_y_tildes(self):
        # Dentro de una cadena se acepta cualquier carácter excepto '"' y '\n'
        lista, errores, _ = analizar('MOSTRAR "¡Energía @ 100% # no es comentario // tampoco!";')
        self.assertEqual(errores, [])
        self.assertEqual(pares(lista), [
            ('MOSTRAR', 'MOSTRAR'),
            ('CADENA', '¡Energía @ 100% # no es comentario // tampoco!'),
            ('PUNTOYCOMA', ';'),
        ])

    def test_identificadores_con_numeros(self):
        lista, errores, _ = analizar('dia2 _x x_1 a1b2 porcion')
        self.assertEqual(errores, [])
        self.assertEqual(pares(lista), [('ID', 'dia2'), ('ID', '_x'), ('ID', 'x_1'),
                                        ('ID', 'a1b2'), ('ID', 'porcion')])

    def test_numero_seguido_de_letras(self):
        # Un ID no puede empezar con dígito: "5km" son dos tokens
        lista, _, _ = analizar('5km')
        self.assertEqual(pares(lista), [('NUMERO', 5), ('ID', 'km')])

    def test_eventos_y_variables_son_id(self):
        texto = 'TRANQUE LLUVIA PARCIAL TERREMOTO salud energia dinero comida km dia'
        lista, errores, _ = analizar(texto)
        self.assertEqual(errores, [])
        self.assertEqual(set(tipos(lista)), {'ID'})

    def test_reservadas_no_se_confunden_con_id(self):
        lista, _, _ = analizar('ENDIF ENDREPEAT END IF SETX ENDIFX endif set True NOTA ORDEN')
        self.assertEqual(pares(lista), [
            ('ENDIF', 'ENDIF'), ('ENDREPEAT', 'ENDREPEAT'), ('END', 'END'), ('IF', 'IF'),
            ('ID', 'SETX'), ('ID', 'ENDIFX'), ('ID', 'endif'), ('ID', 'set'),
            ('ID', 'True'), ('ID', 'NOTA'), ('ID', 'ORDEN'),
        ])

    def test_operadores_de_dos_caracteres(self):
        lista, errores, _ = analizar('== != >= <= > < =')
        self.assertEqual(errores, [])
        self.assertEqual(tipos(lista), ['IGUAL', 'DISTINTO', 'MAYORIGUAL', 'MENORIGUAL',
                                        'MAYOR', 'MENOR', 'ASIGNAR'])

    def test_operadores_consecutivos_sin_espacios(self):
        lista, errores, _ = analizar('(a<=b)==(c>=d)!=x<y>z+-*/1')
        self.assertEqual(errores, [])
        self.assertEqual(tipos(lista), [
            'LPAREN', 'ID', 'MENORIGUAL', 'ID', 'RPAREN', 'IGUAL',
            'LPAREN', 'ID', 'MAYORIGUAL', 'ID', 'RPAREN', 'DISTINTO',
            'ID', 'MENOR', 'ID', 'MAYOR', 'ID', 'MAS', 'MENOS', 'POR', 'DIV', 'NUMERO',
        ])

    def test_maximal_munch(self):
        # PLY toma la coincidencia más larga entre los operadores:
        # '===' es IGUAL + ASIGNAR, '>==' es MAYORIGUAL + ASIGNAR, '<>' son dos
        lista, _, _ = analizar('=== >== <>')
        self.assertEqual(tipos(lista), ['IGUAL', 'ASIGNAR', 'MAYORIGUAL', 'ASIGNAR',
                                        'MENOR', 'MAYOR'])

    def test_negativo_es_menos_mas_numero(self):
        lista, _, _ = analizar('AVANZAR -3;')
        self.assertEqual(pares(lista), [('AVANZAR', 'AVANZAR'), ('MENOS', '-'),
                                        ('NUMERO', 3), ('PUNTOYCOMA', ';')])

    def test_division_no_es_comentario(self):
        lista, _, _ = analizar('SET x = 10 / 2; // comentario')
        self.assertEqual(tipos(lista), ['SET', 'ID', 'ASIGNAR', 'NUMERO', 'DIV',
                                        'NUMERO', 'PUNTOYCOMA'])

    def test_comentario_al_final_de_instruccion(self):
        texto = 'SET porcion = 2; # comentario\nAVANZAR 5; // otro\n# solo\nESTADO;'
        lista, errores, _ = analizar(texto)
        self.assertEqual(errores, [])
        self.assertEqual([(t.type, t.lineno) for t in lista], [
            ('SET', 1), ('ID', 1), ('ASIGNAR', 1), ('NUMERO', 1), ('PUNTOYCOMA', 1),
            ('AVANZAR', 2), ('NUMERO', 2), ('PUNTOYCOMA', 2),
            ('ESTADO', 4), ('PUNTOYCOMA', 4),
        ])

    def test_comentario_al_final_del_archivo_sin_salto(self):
        lista, errores, _ = analizar('ESTADO; # fin sin salto de línea')
        self.assertEqual(errores, [])
        self.assertEqual(tipos(lista), ['ESTADO', 'PUNTOYCOMA'])

    def test_varias_lineas_en_blanco(self):
        texto = '\n\n\nSET x = 1;\n\n\n   \n\t\nAVANZAR 2;\n\n'
        lista, errores, _ = analizar(texto)
        self.assertEqual(errores, [])
        self.assertEqual([(t.type, t.lineno, columna(texto, t.lexpos)) for t in lista], [
            ('SET', 4, 1), ('ID', 4, 5), ('ASIGNAR', 4, 7), ('NUMERO', 4, 9), ('PUNTOYCOMA', 4, 10),
            ('AVANZAR', 9, 1), ('NUMERO', 9, 9), ('PUNTOYCOMA', 9, 10),
        ])

    def test_saltos_de_linea_windows(self):
        texto = 'SET x = 1;\r\n\r\nCOMER 2;\r\n'
        lista, errores, _ = analizar(texto)
        self.assertEqual(errores, [])
        self.assertEqual([(t.type, t.lineno, columna(texto, t.lexpos)) for t in lista][-3:], [
            ('COMER', 3, 1), ('NUMERO', 3, 7), ('PUNTOYCOMA', 3, 8),
        ])

    def test_espacios_no_generan_tokens(self):
        lista, errores, _ = analizar('   \t  \n \t \n')
        self.assertEqual((lista, errores), ([], []))

    def test_archivo_vacio(self):
        self.assertEqual(analizar('')[:2], ([], []))

    def test_varios_errores_en_un_programa(self):
        texto = leer('08_varios_errores.dsl')
        lista, errores, _ = analizar(texto)
        self.assertEqual(errores, [
            "[Error léxico] línea 1, col 11: carácter no reconocido '@'",
            "[Error léxico] línea 2, col 10: carácter no reconocido '$'",
            "[Error léxico] línea 2, col 11: carácter no reconocido '$'",
            "[Error léxico] línea 3, col 9: cadena sin cerrar (falta la comilla doble final)",
            "[Error léxico] línea 4, col 9: carácter no reconocido '!'",
            "[Error léxico] línea 5, col 10: carácter no reconocido 'í'",
        ])
        # Después de todos los errores la línea 6 se sigue leyendo bien
        self.assertEqual(cuadruplas(lista, texto)[-2:], [
            ('ESTADO', 'ESTADO', 6, 1), ('PUNTOYCOMA', ';', 6, 7),
        ])
        # La cadena sin cerrar descarta solo el resto de su línea
        self.assertNotIn(3, [t.lineno for t in lista if t.type != 'MOSTRAR'])
        # 'energía': se reconoce 'energ', se reporta 'í' y sigue con 'a'
        linea5 = [(t.type, t.value) for t in lista if t.lineno == 5]
        self.assertEqual(linea5, [('SET', 'SET'), ('ID', 'energ'), ('ID', 'a'),
                                  ('ASIGNAR', '='), ('NUMERO', 3), ('PUNTOYCOMA', ';')])

    def test_casos_limite_archivo(self):
        lista, errores, _ = analizar(leer('07_casos_limite.dsl'))
        self.assertEqual(errores, [])
        self.assertIn(('CADENA', ''), pares(lista))
        self.assertIn(('ID', 'ENDIFX'), pares(lista))
        self.assertIn(('ID', 'LLUVIA'), pares(lista))
        self.assertIn(('ID', 'PARCIAL'), pares(lista))


class TestInterfazParaParser(unittest.TestCase):

    def test_atributos_de_los_tokens(self):
        lx = construir_lexer()
        lx.input('SET x = 1;')
        tok = lx.token()
        self.assertEqual((tok.type, tok.value, tok.lineno, tok.lexpos), ('SET', 'SET', 1, 0))

    def test_columna_token_con_y_sin_atributo_lexer(self):
        lx = construir_lexer()
        lx.input('SET x\n  = 1;')
        lista = list(lx)
        # ID se crea con una función, así que trae tok.lexer
        self.assertEqual(columna_token(lista[1]), 5)
        # ASIGNAR es una regla de cadena: se pasa el lexer explícitamente
        self.assertEqual(columna_token(lista[2], lx), 3)

    def test_cada_lexer_nuevo_empieza_en_linea_1(self):
        with redirect_stdout(io.StringIO()):
            uno = construir_lexer()
            uno.input('\n\n@\n')
            list(uno)
            dos = construir_lexer()
            dos.input('SET')
            self.assertEqual(dos.token().lineno, 1)
            self.assertEqual(dos.errores, [])
            self.assertEqual(len(uno.errores), 1)

    def test_lexer_global_importable(self):
        self.assertTrue(hasattr(modulo_lexer, 'lexer'))
        self.assertEqual(modulo_lexer.lexer.errores, [])

    def test_columna(self):
        texto = 'abc\nde\n\nfgh'
        self.assertEqual(columna(texto, 0), 1)
        self.assertEqual(columna(texto, 2), 3)
        self.assertEqual(columna(texto, 4), 1)   # 'd'
        self.assertEqual(columna(texto, 5), 2)   # 'e'
        self.assertEqual(columna(texto, 8), 1)   # 'f' (después de una línea vacía)
        self.assertEqual(columna(texto, 9), 2)   # 'g'


if __name__ == '__main__':
    unittest.main()
