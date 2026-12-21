"""
    Testes de Unidade da calculadora.py.
"""
import unittest

import calculadora

class CalculadoraTest(unittest.TestCase):
    """
        Classe de Teste da calculadora.

    Args:
        unittest ([TestCase]): Testa as funções da calculadora.
    """

    def test(self):
        """
            Testa a função de soma para dois números.
        """
        self.assertEqual(calculadora.somar(3, 5), 8)

    def test_multiplicar(self):
        """
            Testa a função de multiplicação para dois números.
        """
        self.assertEqual(calculadora.multiplicar(3, 5), 15)
        self.assertEqual(calculadora.multiplicar(0, 5), 0)

if __name__ == '__main__':
    unittest.main()
