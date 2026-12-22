from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass(frozen=True)
class Evenement:
    heure: str
    action: str
    identifiant: str
    resultat: str
    avant: str
    apres: str


class Journal:
    """Journal horodaté en mémoire, exportable au format CSV."""

    CHAMPS = ("heure", "action", "id", "résultat", "avant", "après")

    def __init__(self) -> None:
        self.evenements: list[Evenement] = []

    def ajouter(self, action: str, identifiant: str, resultat: str, avant: str, apres: str) -> Evenement:
        evenement = Evenement(datetime.now(timezone.utc).isoformat(), action, identifiant, resultat, avant, apres)
        self.evenements.append(evenement)
        return evenement

    def export(self, chemin: str | Path) -> None:
        with Path(chemin).open("w", newline="", encoding="utf-8") as fichier:
            writer = csv.writer(fichier)
            writer.writerow(self.CHAMPS)
            writer.writerows((e.heure, e.action, e.identifiant, e.resultat, e.avant, e.apres) for e in self.evenements)
