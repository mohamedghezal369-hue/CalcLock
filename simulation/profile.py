from __future__ import annotations


class ProfilFictif:
    """Catégories et entrées inventées, sans accès au navigateur réel."""

    def __init__(self, categories: dict | None = None) -> None:
        self.categories = dict(categories or {})

    def lire(self) -> dict[str, int]:
        """Retourne le nombre d'entrées par catégorie, y compris zéro."""
        result: dict[str, int] = {}
        for categorie, entrees in self.categories.items():
            if entrees is None:
                nombre = 0
            elif isinstance(entrees, int) and not isinstance(entrees, bool):
                nombre = entrees
            else:
                try:
                    nombre = len(entrees)
                except TypeError:
                    nombre = 1
            if nombre < 0:
                raise ValueError(f"Nombre d'entrées négatif pour {categorie}")
            result[str(categorie)] = nombre
        return result
