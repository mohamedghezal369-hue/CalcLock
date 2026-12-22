"""Point d'entrée graphique et démonstrations de CalcLock."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from calculator import Calculatrice
from simulation.engine import Engine

RACINE = Path(__file__).resolve().parent


def executer_scenario(numero: int, export: str | Path | None = None) -> tuple[str, Engine]:
    """Exécute un scénario livré avec le projet et retourne son rapport."""
    if numero not in (1, 2):
        raise ValueError("Le scénario doit être 1 ou 2")
    chemin = RACINE / "scenarios" / f"scenario_{numero}.json"
    with chemin.open(encoding="utf-8") as fichier:
        scenario = json.load(fichier)
    moteur = Engine(scenario)
    lignes = [f"Scénario {numero}", "Profil fictif :"]
    lignes.extend(f"  {categorie} : {nombre}" for categorie, nombre in moteur.lire_profil().items())
    lignes.append(f"Avant : {moteur.compteurs()}")
    if numero == 1:
        moteur.bloquer("F01")
        lignes.append(f"Pendant (premier blocage) : {moteur.compteurs()}")
        moteur.bloquer("F01")
        lignes.append(f"Pendant (second blocage) : {moteur.compteurs()}")
    else:
        for identifiant in moteur.registre.ids():
            moteur.bloquer(identifiant)
        lignes.append(f"Pendant : {moteur.compteurs()}")
    moteur.restaurer_tout()
    lignes.append(f"Après restauration : {moteur.compteurs()}")
    if export is not None:
        moteur.journal.export(export)
        lignes.append(f"Journal exporté : {Path(export)}")
    return "\n".join(lignes), moteur


def main() -> None:
    """Lance l'interface ou le mode démo en ligne de commande."""
    analyseur = argparse.ArgumentParser(description="Calculatrice et simulation éducative CalcLock")
    analyseur.add_argument("--demo", type=int, choices=(1, 2), metavar="SCENARIO", help="exécuter un scénario sans interface")
    analyseur.add_argument("--export", metavar="CSV", help="exporter le journal du scénario en CSV")
    arguments = analyseur.parse_args()
    if arguments.export and arguments.demo is None:
        analyseur.error("--export nécessite --demo SCENARIO")
    if arguments.demo is not None:
        rapport, _moteur = executer_scenario(arguments.demo, arguments.export)
        print(rapport)
    else:
        Calculatrice(executer_scenario).mainloop()


if __name__ == "__main__":
    main()
