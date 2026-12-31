# Le compte sera bon

Algorithme de résolution du jeu "le compte est bon". S'il n'y a pas de solution exacte, la solution la plus proche est indiquée.

## Principe

Il s'agit de retrouver (calculer) un nombre compris entre 100 et 999, à partir de 6 nombres tirés aléatoirement parmi 24 plaques. Ces 6 nombres peuvent être combinés par des opérations arithmétiques. Les opérations autorisées sont donc l'addition, la soustraction, la multiplication et la division entière.

Tous les nombres de ce problème doivent être des entiers positifs, y compris les résultats intermédiaires.
 
Une plaque peut être utilisée au plus une fois. Le solveur cherche aussi les
calculs qui n'utilisent qu'une partie du tirage.

## Utilisation

Le point d'entrée est `compte_dp.py`. Il utilise uniquement la bibliothèque
standard de Python 3.

```sh
python3 compte_dp.py --plaques 7 8 3 50 5 8 --cible 949
python3 compte_dp.py --plaques 7 8 3 50 5 8 --cible 949 --toutes
python3 compte_dp.py
```

Par défaut, le programme affiche le calcul exact le plus court, mesuré en nombre
d'opérations. En l'absence de solution exacte, il affiche la valeur la plus
proche, au-dessus ou au-dessous de la cible, et son écart. Parmi les calculs à
même écart, il privilégie le moins d'opérations. À égalité, il choisit
l'expression qui vient en premier dans l'ordre lexicographique.

`--toutes` affiche toutes les expressions exactes distinctes, classées selon
le même ordre. Les permutations des opérandes d'une addition ou d'une
multiplication sont fusionnées, de même que les échanges de plaques identiques.
Les autres différences d'écriture restent visibles, notamment le parenthésage
et les opérations par 1.

La commande sans argument ouvre la saisie interactive. La touche Entrée choisit
un tirage ou une cible aléatoire. Avec un seul des paramètres `--plaques` ou
`--cible`, l'autre est généré sans invite. La cible peut aller de 100 à 999 inclus.
Le tirage doit respecter les valeurs et les quantités du jeu de plaques.

## Algorithme

`compte_dp.py` utilise une programmation dynamique sur sous-ensembles. Chaque
plaque occupe un bit dans le masque du tirage, y compris si plusieurs plaques
portent la même valeur. Pour chaque masque, le solveur associe chaque valeur
atteignable à l'ensemble des expressions qui la produisent.

Il initialise les masques à une seule plaque, puis calcule les autres en
combinant deux sous-ensembles disjoints. Il ne parcourt qu'une fois chaque
partition et ne conserve que les soustractions strictement positives et les
divisions entières exactes. Les expressions issues d'opérations différentes
sont accumulées lorsqu'elles donnent une même valeur.

Par défaut, la recherche ne plafonne aucune valeur intermédiaire. Pour un appel
Python à `solve_compte`, l'option `cap` peut interdire de réutiliser les résultats
calculés au-dessus d'un plafond. Ces valeurs restent candidates comme résultats
finaux. Cette option peut écarter des solutions et reste désactivée en ligne de
commande.

`compte.py` contient le solveur historique. `bench.py` compare le temps
d'exécution des deux scripts sur trois tirages reproductibles.

## Tests

```sh
python3 -m unittest -v
```

## Les 24 plaques

Parmi les 24 plaques, il y a les entiers de 1 à 10 (chacun étant en double exemplaire), soit 20 plaques. Les 4 dernières plaques sont 25, 50, 75, 100 (un seul exemplaire).

## Exemples
### Exemple avec une solution
Tirage : 5 9 7 4 1 6

Nombre à trouver : 945

Solution : 945 = (5 x 9) x (7 - 4) x (6 + 1)

### Exemple sans solution exacte
Tirage : 2 2 3 4 6 10

Nombre recherché : 631

Meilleure solution possible : [630] = ((6 x 10) + 3) x ((2 x 4) + 2) 

## Pourquoi ce programme ?

Au cours d'une discussion avec des collègues, au sujet des ordinateurs et de l'intelligence artificielle, j'avais lancé un exemple d'emploi détruit par les ordinateurs : celui (entre autres) de l'animateur [des Chiffres et des Lettres](https://fr.wikipedia.org/wiki/Des_chiffres_et_des_lettres) en charge du jeu le Compte est Bon.

En effet, pendant de très longues années, aucun ordinateur ne pouvait analyser **toutes** les combinaisons possibles pour être sûr de trouver une solution. Le problème était parfois résolu grâce à des optimisations de calculs, permettant de trouver _souvent_ une solution dans le temps imparti (40 secondes, pour les candidats), mais sans aucune assurance d'aboutir. 

Quant à la meilleure solution possible, c'est-à-dire la plus proche de la valeur recherchée, le problème était encore plus complexe car on ne peut être sûr de ne pas avoir de solution qu'après avoir examiné toutes les combinaisons possibles, et la meilleure solution ne peut apparaître qu'une fois avoir épuisé toutes les solutions.

Donc, par défi, j'ai voulu voir comment résoudre le problème et surtout en combien de temps. L'algorithme n'est pas spécialement optimisé, mais il tourne sur un smartphone, en Python, en moins d'une seconde... Un problème à la combinatoire de ce niveau, impossible à résoudre rapidement il y a encore quelques années, et aujourd'hui largement à la portée de mon smartphone (à vérifier avec le nouvel algo).
