# CalcLock — simulation éducative « Silent Execution »

## Sujet

CalcLock présente une calculatrice et une simulation pédagogique de blocage de fichiers fictifs. Les profils et les fichiers sont définis dans les scénarios du projet; la simulation ne lit aucun fichier utilisateur ni profil de navigateur, ne chiffre rien et n'utilise pas le réseau. Les états restent en mémoire. Le journal est exporté en CSV uniquement à la demande.

## Installation

Python 3.10 ou ultérieur est requis. Le projet n'utilise que la bibliothèque standard de Python, dont Tkinter pour l'interface. Sur Linux, installez aussi le paquet système Tkinter si votre distribution le sépare de Python.

Depuis le dossier du projet :

```bash
python --version
```

## Lancement

```bash
python main.py
```

La calculatrice accepte `+`, `-`, `*`, `/`, les parenthèses et les décimales. Elle analyse l'expression avec une liste blanche de nœuds AST; elle n'utilise jamais `eval`. Une expression invalide ou une division par zéro affiche une erreur sans fermer la fenêtre. Pour la simulation, cliquez sur « Lancer la simulation 1 » ou « Lancer la simulation 2 », puis exportez le dernier journal avec le bouton CSV.

## Démonstrations reproductibles

Les scénarios sont des données JSON fictives livrées dans `scenarios/`. Les commandes suivantes ne lancent pas Tkinter :

```bash
python main.py --demo 1 --export logs/exemple_journal.csv
python main.py --demo 2 --export logs/scenario_2.csv
```

Le scénario 1 lit le profil (1 identifiant, 1 cookie, 2 entrées d'historique), commence avec un fichier disponible, bloque F01 deux fois, puis le restaure. Résultats attendus : compteurs avant `disponible=1, bloque=0`; pendant `disponible=0, bloque=1` après chacune des tentatives; après restauration `disponible=1, bloque=0`. La seconde tentative est journalisée comme « déjà bloqué / aucun changement ».

Le scénario 2 contient quatre fichiers fictifs et omet la catégorie `cookies`. Cette catégorie doit apparaître avec le compte zéro. Les quatre fichiers sont bloqués pendant la simulation puis restaurés; le compteur d'indisponibles passe de 0 à 4 puis revient à 0.

## Tests

```bash
python -m unittest discover -s tests
```

## Déclaration d'aide par IA

Une IA générative a aidé à examiner la structure du projet, proposer et rédiger les fichiers de Member B, ainsi qu'à préparer les cas de tests et cette documentation. Les résultats ont été exécutés et vérifiés dans ce dépôt. Les fichiers du moteur `simulation/` et `tests/test_registry.py` n'ont pas été modifiés.
