import contextlib
import io
import unittest
from pathlib import Path
from unittest.mock import patch

from main import executer_fichier, executer_scenario, main


class ScenariosTests(unittest.TestCase):
    def test_scenario_1_f01_et_ligne_tentatives(self):
        rapport, moteur = executer_scenario(1)
        self.assertIn("tentatives de blocage: 2, changements réels: 1", rapport)
        self.assertIn("bloqué -> bloqué", rapport)
        self.assertEqual(moteur.compteurs()["indisponibles_distincts"], 0)

    def test_scenario_2_categorie_absente(self):
        rapport, _ = executer_scenario(2)
        self.assertIn("cookies : 0", rapport)

    def test_scenario_3_categorie_absente_et_id_inconnu(self):
        rapport, moteur = executer_fichier("scenarios/scenario_3.json")
        self.assertIn("historique : 0", rapport)
        self.assertIn("inconnu / aucun changement", rapport)
        self.assertIn("tentatives de blocage: 4, changements réels: 2", rapport)
        self.assertEqual(moteur.compteurs()["indisponibles_distincts"], 0)

    def test_commande_scenario_pour_chaque_fichier(self):
        for numero in (1, 2, 3):
            sortie = io.StringIO()
            with self.subTest(numero=numero), patch("sys.argv", ["main.py", "--scenario", f"scenarios/scenario_{numero}.json"]), contextlib.redirect_stdout(sortie):
                main()
            self.assertIn("tentatives de blocage:", sortie.getvalue())

    def test_export_fonctionne_avec_scenario(self):
        with unittest.mock.patch("sys.argv", ["main.py", "--scenario", "scenarios/scenario_1.json", "--export", "logs/test_export.csv"]), contextlib.redirect_stdout(io.StringIO()):
            main()
        Path("logs/test_export.csv").unlink()


if __name__ == "__main__":
    unittest.main()
