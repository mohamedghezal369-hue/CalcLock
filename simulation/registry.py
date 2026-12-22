from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class EtatFichier(str, Enum):
    DISPONIBLE = "disponible"
    BLOQUE = "bloqué"


@dataclass
class FichierFictif:
    """Fichier simulé conservant son état initial en mémoire."""

    identifiant: str
    etat_initial: EtatFichier = EtatFichier.DISPONIBLE
    etat: EtatFichier = EtatFichier.DISPONIBLE

    def __post_init__(self) -> None:
        self.etat_initial = EtatFichier(self.etat_initial)
        self.etat = EtatFichier(self.etat)


class Registre:
    """Registre en mémoire des fichiers fictifs."""

    def __init__(self, fichiers: dict[str, EtatFichier | str] | None = None) -> None:
        self._fichiers: dict[str, FichierFictif] = {}
        for identifiant, etat in (fichiers or {}).items():
            self.ajouter(identifiant, etat)

    def ajouter(self, identifiant: str, etat: EtatFichier | str = EtatFichier.DISPONIBLE) -> None:
        if identifiant in self._fichiers:
            raise ValueError(f"Fichier déjà enregistré : {identifiant}")
        valeur = EtatFichier(etat)
        self._fichiers[identifiant] = FichierFictif(identifiant, valeur, valeur)

    def obtenir(self, identifiant: str) -> FichierFictif:
        try:
            return self._fichiers[identifiant]
        except KeyError as exc:
            raise KeyError(f"Fichier fictif inconnu : {identifiant}") from exc

    def ids(self) -> tuple[str, ...]:
        return tuple(self._fichiers)

    def compter(self, etat: EtatFichier | str) -> int:
        valeur = EtatFichier(etat)
        return sum(f.etat == valeur for f in self._fichiers.values())
