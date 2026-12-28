"""Point d'entrée CLI et graphique de CalcLock."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from simulation.engine import Engine

RACINE = Path(__file__).resolve().parent


def executer_fichier(chemin: str | Path, export: str | Path | None = None) -> tuple[str, Engine]:
    """Charge et exécute un scénario JSON décrit par ses actions."""
    chemin = Path(chemin)
    if not chemin.is_absolute():
        chemin = RACINE / chemin
    with chemin.open(encoding="utf-8-sig") as fichier:
        scenario = json.load(fichier)
    moteur = Engine(scenario)
    nom = scenario.get("nom", chemin.stem)
    lignes = [f"Scénario : {nom}", "Lecture du profil fictif :"]
    lignes.extend(f"  {categorie} : {nombre}" for categorie, nombre in moteur.lire_profil().items())
    lignes.append(f"Compteurs avant : {moteur.compteurs()}")
    evenements_blocage = []
    for action in scenario.get("actions", []):
        if action == "restaurer_tout":
            evenements = moteur.restaurer_tout()
        elif isinstance(action, dict) and action.get("action") == "bloquer":
            evenements = [moteur.bloquer(action.get("id", ""))]
        elif isinstance(action, dict) and action.get("action") == "restaurer_tout":
            evenements = moteur.restaurer_tout()
        else:
            raise ValueError(f"Action de scénario inconnue : {action!r}")
        for evenement in evenements:
            lignes.append(
                f"Action {evenement.action} {evenement.identifiant} : "
                f"{evenement.avant} -> {evenement.apres} ({evenement.resultat})"
            )
            if evenement.action == "bloquer":
                evenements_blocage.append(evenement)
    lignes.append(f"Compteurs après blocage : {moteur.compteurs()}")
    moteur.restaurer_tout()
    lignes.append(f"Compteurs après restauration : {moteur.compteurs()}")
    lignes.append("Journal :")
    for evenement in moteur.journal.evenements:
        lignes.append(
            f"{evenement.heure}, {evenement.action}, {evenement.identifiant}, "
            f"{evenement.resultat}, {evenement.avant} -> {evenement.apres}"
        )
    changements = sum(e.avant != e.apres for e in evenements_blocage)
    lignes.append(f"tentatives de blocage: {len(evenements_blocage)}, changements réels: {changements}")
    if export is not None:
        export_path = Path(export)
        if not export_path.is_absolute():
            export_path = RACINE / export_path
        moteur.journal.export(export_path)
        lignes.append(f"Journal exporté : {export_path}")
    return "\n".join(lignes), moteur


def executer_scenario(numero: int, export: str | Path | None = None) -> tuple[str, Engine]:
    """Conserve le contrat utilisé par les boutons de démonstration."""
    if numero not in (1, 2):
        raise ValueError("Le scénario doit être 1 ou 2")
    return executer_fichier(Path("scenarios") / f"scenario_{numero}.json", export)


def main() -> None:
    analyseur = argparse.ArgumentParser(description="Calculatrice et simulation éducative CalcLock")
    choix = analyseur.add_mutually_exclusive_group()
    choix.add_argument("--demo", type=int, choices=(1, 2), metavar="SCENARIO", help="exécuter la démo sans interface")
    choix.add_argument("--scenario", metavar="JSON", help="exécuter un fichier de scénario sans interface")
    analyseur.add_argument("--export", metavar="CSV", help="exporter le journal CSV")
    arguments = analyseur.parse_args()
    if arguments.export and not (arguments.demo is not None or arguments.scenario):
        analyseur.error("--export nécessite --demo ou --scenario")
    if arguments.demo is not None:
        rapport, _ = executer_scenario(arguments.demo, arguments.export)
        print(rapport)
    elif arguments.scenario:
        rapport, _ = executer_fichier(arguments.scenario, arguments.export)
        print(rapport)
    else:
        from calculator import Calculatrice

        Calculatrice(executer_scenario).mainloop()


if __name__ == "__main__":
    main()
