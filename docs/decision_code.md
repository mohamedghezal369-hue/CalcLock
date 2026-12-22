# Décision de code : registre et journal

Le compteur des fichiers indisponibles lit l’état courant du registre.
Chaque identifiant du registre représente un fichier fictif distinct.
Une tentative répétée ne peut donc pas gonfler ce compteur.
Le journal conserve les tentatives pour expliquer la chronologie.
Le blocage est idempotent : bloquer deux fois garde le même état.
La seconde action renvoie « déjà bloqué / aucun changement ».
Cela rend les relances sûres et sépare actions et changements réels.

Pour F01, l’état initial est disponible et le compteur vaut zéro.
La première tentative le bloque : le compteur passe à un.
La seconde tentative laisse F01 bloqué : le compteur reste à un.
Il y a donc deux tentatives, mais un seul changement réel.
La restauration remet F01 à disponible et le compteur revient à zéro.
Les lignes du journal prouvent chaque état avant et après.

Le CSV expose les colonnes heure, action, id, résultat, avant, après.
L’heure est enregistrée en ISO 8601 avec fuseau UTC.
Le journal reste en mémoire jusqu’à son export explicite.

restaurer_tout journalise un événement par fichier du registre.
Chaque ligne rend visible l’état avant et l’état initial restauré.
Même un fichier déjà dans son état initial reçoit une ligne explicite.
Cette trace permet de vérifier la restauration complète du scénario.
