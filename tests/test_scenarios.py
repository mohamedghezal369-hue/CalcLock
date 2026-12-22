import unittest

from main import executer_scenario


class ScenariosTests(unittest.TestCase):
    def test_scenario_1_bloque_deux_fois_puis_restaure(self):
        rapport, moteur = executer_scenario(1)
        self.assertIn("Pendant (premier blocage)", rapport)
        self.assertEqual(moteur.compteurs()["indisponibles_distincts"], 0)
        blocages = [e for e in moteur.journal.evenements if e.action == "bloquer"]
        self.assertEqual(len(blocages), 2)
        self.assertEqual(blocages[1].resultat, "déjà bloqué / aucun changement")
        self.assertEqual(moteur.journal.evenements[-1].apres, "disponible")

    def test_scenario_2_categorie_absente_et_plusieurs_fichiers(self):
        rapport, moteur = executer_scenario(2)
        self.assertIn("cookies : 0", rapport)
        self.assertEqual(len(moteur.registre.ids()), 4)
        profil = [e for e in moteur.journal.evenements if e.action == "lire_profil"]
        self.assertEqual(next(e.apres for e in profil if e.identifiant == "cookies"), "0")
        self.assertEqual(moteur.compteurs()["indisponibles_distincts"], 0)


if __name__ == "__main__":
    unittest.main()
