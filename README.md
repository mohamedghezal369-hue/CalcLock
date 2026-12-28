# CalcLock — simulation éducative « Silent Execution »

## Sujet

CalcLock associe une calculatrice fonctionnelle à une simulation pédagogique d’incident. Tous les profils, fichiers et événements sont fictifs et restent en mémoire. Le programme ne lit aucun fichier utilisateur ou profil de navigateur, ne chiffre rien et n’utilise pas le réseau. Le journal CSV est écrit uniquement après une demande d’export.

## Installation

Python 3.10 ou ultérieur est requis. Le projet utilise uniquement la bibliothèque standard. Tkinter est nécessaire pour la fenêtre graphique; sur Linux, installez le paquet système Tkinter si votre distribution le sépare de Python.

Depuis la racine du dépôt, vérifiez Python :

```bash
python --version
```

## Lancement

Interface graphique :

```bash
python main.py
```

Démonstrations intégrées en ligne de commande :

```bash
python main.py --demo 1
python main.py --demo 2
python main.py --demo 1 --export logs/exemple_journal.csv
```

Tout fichier JSON de scénario peut être exécuté directement :

```bash
python main.py --scenario scenarios/scenario_3.json
python main.py --scenario scenarios/scenario_1.json --export logs/mon_journal.csv
```

Un scénario porte un nom, un profil, une liste de fichiers et des actions `bloquer` ou `restaurer_tout`. Pour bloquer, l’action JSON a la forme `{"action": "bloquer", "id": "F01"}`. Les boutons de la fenêtre lancent les scénarios 1 et 2; le rapport détaillé apparaît dans la zone de texte défilante. La calculatrice accepte `+`, `-`, `*`, `/`, les parenthèses et les décimaux. Elle utilise un parseur AST à liste blanche, jamais `eval`.

## Démonstration reproductible et prédiction F01

Avant d’exécuter le scénario 1, le registre contient F01 à l’état disponible et le compteur d’indisponibles vaut zéro. Voici la prédiction à vérifier :

| Événement | État de F01 après l’événement | Fichiers indisponibles | Changement réel ? |
| --- | --- | ---: | --- |
| Départ | disponible | 0 | — |
| E1 : bloquer F01 | bloqué | 1 | Oui |
| E2 : bloquer F01 une seconde fois | bloqué | 1 | Non |
| E3 : restaurer tout | disponible | 0 | Oui |

Lancez `python main.py --demo 1`. Le rapport doit afficher deux tentatives de blocage et un changement réel; la ligne de restauration doit prouver `bloqué -> disponible`. Pour créer le journal d’exemple à partir d’une exécution réelle :

```bash
python main.py --demo 1 --export logs/exemple_journal.csv
python main.py --demo 2 --export logs/scenario_2.csv
```

Le scénario 2 omet `cookies` et bloque quatre fichiers avant de les restaurer. Le scénario 3 omet `historique`, contient trois fichiers, répète un blocage et tente de bloquer l’identifiant inconnu F99. Les catégories absentes valent zéro; un identifiant inconnu est journalisé sans changement d’état.

## Tests

Lancez toute la suite depuis la racine :

```bash
python -m unittest discover -s tests
```

## Structure du dépôt

- `main.py` : interface CLI, chargement JSON, exécution générique et rapports.
- `calculator.py` : calculatrice AST sûre et fenêtre Tkinter.
- `simulation/` : profil, registre, moteur et journal en mémoire.
- `scenarios/` : trois scénarios JSON rejouables.
- `tests/` : tests du moteur, des scénarios et de la calculatrice.
- `logs/` : journaux CSV d’exemple générés par les commandes ci-dessus.
- `docs/decision_code.md` : justification des choix du moteur.

## Aide extérieure / IA

Claude et Codex ont apporté une aide à la compréhension du cahier des charges, à la conception, à la rédaction et à la relecture du projet. Le membre A a réalisé le profil fictif, le registre, le moteur de simulation, le journal et les tests associés. Le membre B a réalisé la calculatrice, le point d’entrée, les scénarios, les tests d’intégration et la documentation. Les deux membres ont participé à l’intégration et à la vérification des exigences. Les sorties ont été revues et les tests exécutés dans le dépôt.
