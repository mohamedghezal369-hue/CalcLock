# CalcLock — simulation éducative « Silent Execution »

## Sujet

CalcLock est un projet pédagogique de sécurité comprenant une calculatrice et une simulation de blocage de fichiers fictifs. Les profils et fichiers sont des données JSON inventées. Le programme ne lit aucun fichier utilisateur ni profil de navigateur, ne chiffre rien et n'utilise pas le réseau. Les états restent en mémoire; l'export du journal en CSV est explicite.

## Installation

Python 3.10 ou ultérieur est requis. Le projet utilise uniquement la bibliothèque standard. Tkinter est nécessaire pour la fenêtre; les modes CLI et les tests ne le chargent pas. Sous Linux, installez le paquet Tkinter de votre distribution si besoin.

```bash
python --version
```

## Lancement

Interface graphique :

```bash
python main.py
```

La calculatrice accepte `+`, `-`, `*`, `/`, parenthèses et décimales. Elle analyse l'expression par une liste blanche AST, sans `eval`. Les boutons lancent explicitement les simulations et un bouton exporte le journal CSV.

Démos intégrées et scénario JSON arbitraire :

```bash
python main.py --demo 1 --export logs/exemple_journal.csv
python main.py --demo 2 --export logs/scenario_2.csv
python main.py --scenario scenarios/scenario_1.json --export logs/exemple_journal.csv
```

Un fichier de scénario contient `nom`, les données `profile` et `files`, puis `actions`. Les actions possibles sont `{"action": "bloquer", "id": "F01"}` et `{"action": "restaurer_tout"}`. Le rapport CLI et GUI affiche le profil, les compteurs avant/après chaque action, chaque ligne du journal et le total des tentatives et changements réels.

## Résultats attendus

Le scénario 1 contient F01 et le bloque deux fois avant restauration. Le compteur distinct de fichiers bloqués vaut 1 après la première action et reste à 1 après la seconde; le rapport final indique `tentatives de blocage: 2, changements réels: 1`, puis l'état est restauré.

Le scénario 2 omet la catégorie `cookies`, qui est rapportée à 0, et bloque quatre fichiers avant de tous les restaurer. Le rapport indique `tentatives de blocage: 4, changements réels: 4`.

## Structure du dépôt

```text
CalcLock/
├── calculator.py            # calculatrice et chargement différé de Tkinter
├── main.py                  # interface, CLI et exécution des scénarios JSON
├── scenarios/               # scénarios reproductibles
├── simulation/              # moteur, registre, profil et journal (Member A)
├── tests/                   # tests du moteur, de la calculatrice et des scénarios
├── logs/                    # journaux CSV d'exemple générés par le programme
├── docs/                    # décisions de conception
└── README.md
```

## Tests

```bash
python -m unittest discover -s tests
```

## Déclaration d'aide par IA

Claude et Codex ont aidé à examiner le dépôt, proposer et rédiger du code, des tests et cette documentation. Member A a réalisé le moteur de simulation dans `simulation/` et ses tests dans `tests/test_registry.py`. Member B a réalisé la calculatrice, l'interface, les options CLI, les scénarios JSON, les tests associés et ce README. Member A n'a pas été modifié dans ce travail.
