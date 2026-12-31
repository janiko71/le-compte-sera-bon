#!/usr/bin/env python3
"""Résout Le compte est bon par programmation dynamique sur sous-ensembles."""

import argparse
from collections import Counter
import random
import re
import time
from typing import Dict, List, Optional, Set, Tuple


PLAQUES = [1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 25, 50, 75, 100]


def tirage_aleatoire(n: int = 6) -> List[int]:
    """Tire des plaques sans remise."""
    return random.sample(PLAQUES, n)


def _combine_expressions(a: int, b: int, ea: Set[str], eb: Set[str]) -> Dict[int, Set[str]]:
    """Combine deux sous-ensembles dans toutes les orientations autorisées."""
    if a > b:
        a, b = b, a
        ea, eb = eb, ea

    resultats: Dict[int, Set[str]] = {}
    for gauche in ea:
        for droite in eb:
            # À valeur égale, le texte départage les opérandes commutatifs.
            premier, second = gauche, droite
            if a == b and premier > second:
                premier, second = second, premier

            resultats.setdefault(a + b, set()).add(f"({premier} + {second})")
            resultats.setdefault(a * b, set()).add(f"({premier} x {second})")
            if b > a:
                resultats.setdefault(b - a, set()).add(f"({droite} - {gauche})")
            if b % a == 0:
                quotients = resultats.setdefault(b // a, set())
                quotients.add(f"({droite} : {gauche})")
                if a == b:
                    quotients.add(f"({gauche} : {droite})")

    return resultats


def _ordre_expression(expression: str) -> Tuple[int, str]:
    # Chaque opération du solveur ajoute une paire de parenthèses.
    return expression.count("("), expression


def solve_compte(
    tirage: List[int],
    cible: int,
    cap: Optional[int] = None,
) -> Tuple[Set[str], Optional[Tuple[int, str]], int, Optional[Tuple[str, float]]]:
    """Renvoie les solutions exactes, le meilleur calcul, le compteur et le premier exact.

    Le premier résultat exact est accompagné de son délai de découverte.
    Un plafond éventuel interdit de réutiliser les résultats calculés au-dessus
    de ce plafond comme opérandes.
    """
    if any(type(valeur) is not int or valeur <= 0 for valeur in tirage):
        raise ValueError("Les plaques doivent être des entiers strictement positifs.")

    debut = time.perf_counter()
    # dp[masque] associe chaque valeur aux expressions du sous-ensemble.
    dp: List[Dict[int, Set[str]]] = [dict() for _ in range(1 << len(tirage))]
    for indice, valeur in enumerate(tirage):
        dp[1 << indice][valeur] = {str(valeur)}

    solutions: Set[str] = set()
    meilleur = None
    meilleur_ordre = None
    premier_exact = None
    combinaisons = 0

    def noter_premier_exact(expressions: Set[str]) -> None:
        nonlocal premier_exact
        if premier_exact is None:
            premier_exact = (min(expressions, key=_ordre_expression), time.perf_counter() - debut)

    def examiner(valeur: int, expressions: Set[str]) -> None:
        nonlocal meilleur, meilleur_ordre
        if valeur == cible:
            solutions.update(expressions)

        distance = abs(valeur - cible)
        if meilleur_ordre is None or distance <= meilleur_ordre[0]:
            operations, expression = min(map(_ordre_expression, expressions))
            ordre = (distance, operations, expression)
            if meilleur_ordre is None or ordre < meilleur_ordre:
                meilleur_ordre = ordre
                meilleur = (valeur, expression)

    for masque in range(1, len(dp)):
        if masque & (masque - 1) == 0:
            for valeur, expressions in dp[masque].items():
                if valeur == cible:
                    noter_premier_exact(expressions)
                examiner(valeur, expressions)
            continue

        # Chaque partition est parcourue une fois. Les deux états sont déjà calculés.
        sous_masque = (masque - 1) & masque
        while sous_masque:
            autre = masque ^ sous_masque
            if sous_masque < autre:
                for a, ea in dp[sous_masque].items():
                    for b, eb in dp[autre].items():
                        resultats = _combine_expressions(a, b, ea, eb)
                        combinaisons += len(resultats)
                        if cible in resultats:
                            noter_premier_exact(resultats[cible])
                        for valeur, expressions in resultats.items():
                            if cap is None or valeur <= cap:
                                dp[masque].setdefault(valeur, set()).update(expressions)
                            else:
                                examiner(valeur, expressions)
            sous_masque = (sous_masque - 1) & masque

        for valeur, expressions in dp[masque].items():
            examiner(valeur, expressions)

    return solutions, meilleur, combinaisons, premier_exact


def main(argv: Optional[List[str]] = None) -> None:
    parser = argparse.ArgumentParser(description="Résout un tirage du jeu Le compte est bon.")
    parser.add_argument("--plaques", nargs=6, type=int, help="les six plaques du tirage")
    parser.add_argument("--cible", type=int, help="le nombre à atteindre, de 100 à 999")
    parser.add_argument("--toutes", action="store_true", help="affiche toutes les solutions exactes")
    args = parser.parse_args(argv)
    tirage = args.plaques
    cible = args.cible

    interactif = tirage is None and cible is None

    if interactif:
        saisie = input("Entrez les 6 nombres du tirage (plaques) : ").strip()
        if saisie:
            try:
                tirage = [int(s) for s in re.split(r"[,\s:;/]+", saisie) if s]
            except ValueError:
                parser.error("les plaques doivent être des nombres entiers.")

    if tirage is None:
        tirage = tirage_aleatoire()
    if len(tirage) != 6:
        parser.error("saisissez exactement six plaques.")
    if Counter(tirage) - Counter(PLAQUES):
        parser.error("le tirage doit respecter les valeurs et le nombre d’exemplaires des 24 plaques.")

    if interactif:
        saisie = input("Entrez le nombre à trouver : ").strip()
        if saisie:
            try:
                cible = int(saisie)
            except ValueError:
                parser.error("la cible doit être un nombre entier.")

    if cible is None:
        cible = random.randint(100, 999)
    if not 100 <= cible <= 999:
        parser.error("la cible doit être comprise entre 100 et 999.")

    print(f"Nombre à trouver : {cible}")
    print("Tirage :", *tirage)
    debut = time.perf_counter()
    solutions, meilleur, combinaisons, _ = solve_compte(tirage, cible)
    duree = time.perf_counter() - debut

    if solutions and args.toutes:
        for expression in sorted(solutions, key=_ordre_expression):
            print(f"{cible} = {expression}")
    elif meilleur is not None:
        valeur, expression = meilleur
        if valeur == cible:
            print(f"{cible} = {expression}")
        else:
            print(f"Solution la plus proche : {valeur} = {expression} (écart de {abs(cible - valeur)})")

    compteur = f"{combinaisons:,}".replace(",", " ")
    print(f"Durée de la recherche : {duree:.2f} s, {compteur} combinaisons testées.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nRecherche interrompue.")
