import unittest

from calculator import calculer


class CalculatriceTests(unittest.TestCase):
    def test_operations_priorites_parentheses_et_decimales(self):
        self.assertEqual(calculer("2 + 3 * (4 - 1)"), 11)
        self.assertAlmostEqual(calculer("(5.5 + 0.5) / 2"), 3)
        self.assertEqual(calculer("-3 + +5"), 2)

    def test_division_par_zero_est_signalee(self):
        with self.assertRaises(ValueError):
            calculer("4 / (2 - 2)")

    def test_syntaxe_et_constructions_interdites(self):
        for expression in ("2 +", "__import__('os')", "2 ** 100", "x + 1"):
            with self.subTest(expression=expression), self.assertRaises(ValueError):
                calculer(expression)


if __name__ == "__main__":
    unittest.main()
