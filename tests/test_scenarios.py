import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from main import executer_fichier, executer_scenario, main


class ScenariosTests(unittest.TestCase):
    def test_scenario_1_bloque_deux_fois_puis_restaure(self):
        rapport, moteur = executer_scenario(1)
        self.assertIn("Pendant (action 1 : bloquer)", rapport)
        self.assertEqual(moteur.compteurs()["indisponibles_distincts"], 0)
        blocages = [e for e in moteur.journal.evenements if e.action == "bloquer"]
        self.assertEqual(len(blocages), 2)
        self.assertEqual(blocages[1].resultat, "déjà bloqué / aucun changement")
        self.assertEqual(moteur.journal.evenements[-1].apres, "disponible")
        self.assertIn("tentatives de blocage: 2, changements réels: 1", rapport)
        self.assertIn("Journal :", rapport)

    def test_scenario_2_categorie_absente_et_plusieurs_fichiers(self):
        rapport, moteur = executer_scenario(2)
        self.assertIn("cookies : 0", rapport)
        self.assertEqual(len(moteur.registre.ids()), 4)
        profil = [e for e in moteur.journal.evenements if e.action == "lire_profil"]
        self.assertEqual(next(e.apres for e in profil if e.identifiant == "cookies"), "0")
        self.assertEqual(moteur.compteurs()["indisponibles_distincts"], 0)

    def test_fichier_personnalise_et_export(self):
        scenario = {"nom": "Essai libre", "profile": {}, "files": ["X"], "actions": [
            {"action": "bloquer", "id": "X"}, {"action": "restaurer_tout"}
        ]}
        with tempfile.TemporaryDirectory() as dossier:
            source = Path(dossier) / "libre.json"
            export = Path(dossier) / "journal.csv"
            source.write_text(json.dumps(scenario), encoding="utf-8")
            rapport, moteur = executer_fichier(source, export)
            self.assertIn("Scénario : Essai libre", rapport)
            self.assertIn("tentatives de blocage: 1, changements réels: 1", rapport)
            self.assertTrue(export.is_file())
            self.assertEqual(moteur.compteurs()["indisponibles_distincts"], 0)

    def test_options_cli_demo_et_scenario(self):
        for arguments in (("--demo", "1"),):
            sortie = io.StringIO()
            with contextlib.redirect_stdout(sortie):
                main(list(arguments))
            self.assertIn("tentatives de blocage: 2, changements réels: 1", sortie.getvalue())
        with tempfile.TemporaryDirectory() as dossier:
            source = Path(dossier) / "custom.json"
            source.write_text(json.dumps({"nom": "CLI", "files": [], "actions": []}), encoding="utf-8")
            sortie = io.StringIO()
            with contextlib.redirect_stdout(sortie):
                main(["--scenario", str(source)])
            self.assertIn("Scénario : CLI", sortie.getvalue())

    def test_import_cli_ne_charge_pas_tkinter(self):
        resultat = subprocess.run(
            [sys.executable, "-c", "import sys, main; assert 'tkinter' not in sys.modules"],
            check=False, capture_output=True, text=True,
        )
        self.assertEqual(resultat.returncode, 0, resultat.stderr)


if __name__ == "__main__":
    unittest.main()
