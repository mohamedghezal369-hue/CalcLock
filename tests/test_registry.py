import csv
import tempfile
import unittest
from pathlib import Path

from simulation.engine import Engine
from simulation.registry import EtatFichier, Registre


class RegistreTests(unittest.TestCase):
    def test_compte_des_fichiers_distincts(self):
        registre = Registre({"F01": "bloqué", "F02": "disponible"})
        self.assertEqual(registre.compter(EtatFichier.BLOQUE), 1)
        self.assertEqual(registre.compter(EtatFichier.DISPONIBLE), 1)

    def test_blocage_repete_ne_change_pas_les_compteurs(self):
        moteur = Engine({"files": ["F01"]})
        premier = moteur.bloquer("F01")
        second = moteur.bloquer("F01")
        self.assertEqual((premier.avant, premier.apres), ("disponible", "bloqué"))
        self.assertEqual((second.avant, second.apres), ("bloqué", "bloqué"))
        self.assertEqual(second.resultat, "déjà bloqué / aucun changement")
        self.assertEqual(moteur.compteurs()["indisponibles_distincts"], 1)

    def test_cas_f01_restaure_et_journalise(self):
        moteur = Engine({"files": ["F01"]})
        self.assertEqual(moteur.compteurs()["indisponibles_distincts"], 0)
        moteur.bloquer("F01")
        moteur.bloquer("F01")
        self.assertEqual(moteur.compteurs()["indisponibles_distincts"], 1)
        moteur.restaurer_tout()
        self.assertEqual(moteur.compteurs()["indisponibles_distincts"], 0)
        self.assertEqual([(e.avant, e.apres) for e in moteur.journal.evenements], [
            ("disponible", "bloqué"), ("bloqué", "bloqué"), ("bloqué", "disponible")
        ])

    def test_categorie_absente_retourne_zero_et_est_journalisee(self):
        moteur = Engine({"profile": {"identifiants": ["x"]}, "files": []})
        resultats = moteur.lire_profil()
        self.assertEqual(resultats["identifiants"], 1)
        self.assertEqual(resultats["cookies"], 0)
        self.assertEqual(resultats["historique"], 0)
        cookies = next(e for e in moteur.journal.evenements if e.identifiant == "cookies")
        self.assertEqual((cookies.resultat, cookies.apres), ("0 entrée(s) traitée(s)", "0"))

    def test_categorie_vide_est_comptee_a_zero(self):
        moteur = Engine({"profile": {"identifiants": [], "cookies": None}, "files": []})
        self.assertEqual(moteur.lire_profil(), {"identifiants": 0, "cookies": 0, "historique": 0})

    def test_bloquer_id_inconnu_ne_leve_pas_et_journalise(self):
        moteur = Engine({"files": ["F01"]})
        evenement = moteur.bloquer("F99")
        self.assertEqual(evenement.resultat, "inconnu / aucun changement")
        self.assertEqual((evenement.avant, evenement.apres), ("inconnu", "inconnu"))
        self.assertEqual(moteur.compteurs()["indisponibles_distincts"], 0)

    def test_export_csv(self):
        moteur = Engine({"files": ["F01"]})
        moteur.bloquer("F01")
        with tempfile.TemporaryDirectory() as dossier:
            chemin = Path(dossier) / "journal.csv"
            moteur.journal.export(chemin)
            with chemin.open(encoding="utf-8", newline="") as fichier:
                lignes = list(csv.DictReader(fichier))
        self.assertEqual(lignes[0]["id"], "F01")
        self.assertEqual(lignes[0]["avant"], "disponible")
        self.assertEqual(lignes[0]["après"], "bloqué")
        self.assertTrue(lignes[0]["heure"])


if __name__ == "__main__":
    unittest.main()
