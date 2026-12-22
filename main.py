"""Point d'entrée graphique et démonstrations de CalcLock."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from simulation.engine import Engine

RACINE = Path(__file__).resolve().parent


def executer_fichier(chemin: str | Path, export: str | Path | None = None) -> tuple[str, Engine]:
    """Exécute les actions décrites dans un fichier de scénario JSON."""
    source = Path(chemin)
    if not source.is_absolute():
        source = Path.cwd() / source
    with source.open(encoding="utf-8") as fichier:
        scenario = json.load(fichier)
    if not isinstance(scenario, dict) or not isinstance(scenario.get("actions"), list):
        raise ValueError("Le scénario doit contenir une liste actions")
    moteur = Engine(scenario)
    lignes = [f"Scénario : {scenario.get('nom', source.stem)}", "Profil fictif :"]
    lignes.extend(f"  {categorie} : {nombre}" for categorie, nombre in moteur.lire_profil().items())
    lignes.append(f"Avant : {moteur.compteurs()}")
    for index, action in enumerate(scenario["actions"], start=1):
        if not isinstance(action, dict):
            raise ValueError(f"Action {index} invalide")
        nom_action = action.get("action")
        if nom_action == "bloquer":
            identifiant = action.get("id")
            if not isinstance(identifiant, str):
                raise ValueError(f"L'action {index} doit préciser un id")
            moteur.bloquer(identifiant)
        elif nom_action == "restaurer_tout":
            moteur.restaurer_tout()
        else:
            raise ValueError(f"Action inconnue à l'index {index} : {nom_action}")
        lignes.append(f"Pendant (action {index} : {nom_action}) : {moteur.compteurs()}")
    lignes.append(f"Après : {moteur.compteurs()}")
    lignes.append("Journal :")
    lignes.extend(
        f"  {evenement.heure} | {evenement.action} | {evenement.identifiant} | {evenement.resultat} | {evenement.avant} -> {evenement.apres}"
        for evenement in moteur.journal.evenements
    )
    tentatives = [e for e in moteur.journal.evenements if e.action == "bloquer"]
    changements = sum(e.avant != e.apres for e in tentatives)
    lignes.append(f"tentatives de blocage: {len(tentatives)}, changements réels: {changements}")
    if export is not None:
        moteur.journal.export(export)
        lignes.append(f"Journal exporté : {Path(export)}")
    return "\n".join(lignes), moteur


def executer_scenario(numero: int, export: str | Path | None = None) -> tuple[str, Engine]:
    """Exécute un scénario intégré par son numéro de démonstration."""
    if numero not in (1, 2):
        raise ValueError("Le scénario doit être 1 ou 2")
    chemin = RACINE / "scenarios" / f"scenario_{numero}.json"
    return executer_fichier(chemin, export)


def main(argv: list[str] | None = None) -> None:
    """Lance une démonstration, un scénario JSON ou l'interface graphique."""
    analyseur = argparse.ArgumentParser(description="Calculatrice et simulation éducative CalcLock")
    choix = analyseur.add_mutually_exclusive_group()
    choix.add_argument("--demo", type=int, choices=(1, 2), metavar="SCENARIO", help="exécuter une démo intégrée")
    choix.add_argument("--scenario", metavar="JSON", help="exécuter un fichier JSON quelconque")
    analyseur.add_argument("--export", metavar="CSV", help="exporter le journal du scénario en CSV")
    arguments = analyseur.parse_args(argv)
    if arguments.export and arguments.demo is None and arguments.scenario is None:
        analyseur.error("--export nécessite --demo SCENARIO ou --scenario JSON")
    if arguments.demo is not None:
        rapport, _moteur = executer_scenario(arguments.demo, arguments.export)
        print(rapport)
    elif arguments.scenario is not None:
        rapport, _moteur = executer_fichier(arguments.scenario, arguments.export)
        print(rapport)
    else:
        from calculator import lancer_interface

        lancer_interface(executer_scenario)


if __name__ == "__main__":
    main()
