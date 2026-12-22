from __future__ import annotations

from .journal import Evenement, Journal
from .profile import ProfilFictif
from .registry import EtatFichier, Registre


class Engine:
    """Moteur de simulation isolé, entièrement fictif et en mémoire."""

    CATEGORIES_PROFIL = ("identifiants", "cookies", "historique")

    def __init__(self, scenario: dict) -> None:
        if not isinstance(scenario, dict):
            raise TypeError("Le scénario doit être un dictionnaire")
        profil = scenario.get("profile", scenario.get("profil", {}))
        if isinstance(profil, dict) and "categories" in profil:
            profil = profil["categories"]
        self.profil = ProfilFictif(profil)
        fichiers = scenario.get("files", scenario.get("fichiers", []))
        if isinstance(fichiers, dict):
            etats = fichiers
        else:
            etats = {item if isinstance(item, str) else item["id"]: (
                EtatFichier.DISPONIBLE if isinstance(item, str) else item.get("etat", EtatFichier.DISPONIBLE)
            ) for item in fichiers}
        self.registre = Registre(etats)
        self.journal = Journal()

    def lire_profil(self) -> dict[str, int]:
        compteurs = self.profil.lire()
        resultats = {categorie: compteurs.pop(categorie, 0) for categorie in self.CATEGORIES_PROFIL}
        resultats.update(compteurs)
        for categorie, nombre in resultats.items():
            self.journal.ajouter("lire_profil", categorie, f"{nombre} entrée(s) traitée(s)", "—", str(nombre))
        return resultats

    def bloquer(self, id_fichier: str) -> Evenement:
        try:
            fichier = self.registre.obtenir(id_fichier)
        except KeyError:
            return self.journal.ajouter(
                "bloquer", id_fichier, "inconnu / aucun changement", "inconnu", "inconnu"
            )
        avant = fichier.etat
        if avant == EtatFichier.BLOQUE:
            resultat = "déjà bloqué / aucun changement"
        else:
            fichier.etat = EtatFichier.BLOQUE
            resultat = "bloqué"
        return self.journal.ajouter("bloquer", id_fichier, resultat, avant.value, fichier.etat.value)

    def restaurer_tout(self) -> list[Evenement]:
        evenements = []
        for identifiant in self.registre.ids():
            fichier = self.registre.obtenir(identifiant)
            avant = fichier.etat
            fichier.etat = fichier.etat_initial
            resultat = "restauré" if avant != fichier.etat else "déjà dans l'état initial / aucun changement"
            evenements.append(self.journal.ajouter("restaurer", identifiant, resultat, avant.value, fichier.etat.value))
        return evenements

    def compteurs(self) -> dict[str, int]:
        disponibles = self.registre.compter(EtatFichier.DISPONIBLE)
        bloques = self.registre.compter(EtatFichier.BLOQUE)
        return {"disponible": disponibles, "bloque": bloques, "indisponibles_distincts": bloques}
