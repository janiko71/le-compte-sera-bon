import io
from contextlib import redirect_stderr, redirect_stdout
import unittest
from unittest.mock import patch

from compte_dp import main, solve_compte


class SolveurTests(unittest.TestCase):
    def test_accumule_les_operations_qui_donnent_la_meme_valeur(self):
        exactes, meilleur, _, _ = solve_compte([2, 2, 100, 3, 7, 9], 104)
        self.assertIn("((2 + 2) + 100)", exactes)
        self.assertIn("((2 x 2) + 100)", exactes)
        self.assertEqual(meilleur, (104, "((2 + 2) + 100)"))

    def test_ticket_2_donne_les_memes_solutions_dans_les_deux_ordres(self):
        premier, meilleur, _, _ = solve_compte([7, 8, 3, 50, 5, 8], 949)
        second, autre_meilleur, _, _ = solve_compte([7, 3, 8, 50, 5, 8], 949)
        self.assertIn("((((3 x 8) - 5) x 50) - (8 - 7))", premier)
        self.assertEqual(premier, second)
        self.assertEqual(meilleur, autre_meilleur)

    def test_chaque_exemplaire_d_une_plaque_ne_sert_qu_une_fois(self):
        une_plaque, _, _, _ = solve_compte([2, 100], 104)
        deux_plaques, _, _, _ = solve_compte([2, 2, 100], 104)
        self.assertFalse(une_plaque)
        self.assertIn("((2 x 2) + 100)", deux_plaques)

    def test_canonise_les_operandes_commutatifs_de_valeur_egale(self):
        premier, _, _, _ = solve_compte([1, 2, 3], 6)
        second, _, _, _ = solve_compte([3, 1, 2], 6)
        self.assertEqual(premier, second)
        self.assertIn("((1 + 2) + 3)", premier)
        self.assertNotIn("(3 + (1 + 2))", premier)

    def test_conserve_les_deux_divisions_entre_expressions_de_meme_valeur(self):
        exactes, meilleur, _, _ = solve_compte([1, 2, 3], 1)
        self.assertIn("((1 + 2) : 3)", exactes)
        self.assertIn("(3 : (1 + 2))", exactes)
        self.assertEqual(meilleur, (1, "1"))

    def test_meilleur_resultat_approche_du_readme(self):
        for tirage in ([2, 2, 3, 4, 6, 10], [10, 4, 3, 2, 6, 2]):
            with self.subTest(tirage=tirage):
                exactes, meilleur, _, premier = solve_compte(tirage, 631)
                self.assertFalse(exactes)
                self.assertIsNone(premier)
                self.assertEqual(meilleur, (630, "((2 + (2 x 4)) x (3 + (6 x 10)))"))

    def test_le_plafond_autorise_un_resultat_final_superieur(self):
        exactes, _, _, _ = solve_compte([100, 2], 200, cap=150)
        self.assertEqual(exactes, {"(2 x 100)"})
        exactes, _, _, _ = solve_compte([100, 2, 75], 125, cap=150)
        self.assertNotIn("((2 x 100) - 75)", exactes)

    def test_le_tirage_vide_conserve_le_format_de_retour(self):
        self.assertEqual(solve_compte([], 100), (set(), None, 0, None))


class CommandeTests(unittest.TestCase):
    def test_affiche_un_calcul_par_defaut_et_les_autres_sur_demande(self):
        commande = ["--plaques", "2", "2", "100", "3", "7", "9", "--cible", "104"]
        court, toutes = io.StringIO(), io.StringIO()
        with redirect_stdout(court):
            main(commande)
        with redirect_stdout(toutes):
            main([*commande, "--toutes"])
        self.assertEqual(
            [ligne for ligne in court.getvalue().splitlines() if ligne.startswith("104 = ")],
            ["104 = ((2 + 2) + 100)"],
        )
        lignes = [ligne for ligne in toutes.getvalue().splitlines() if ligne.startswith("104 = ")]
        self.assertEqual(lignes[0], "104 = ((2 + 2) + 100)")
        self.assertIn("104 = ((2 x 2) + 100)", lignes)
        self.assertNotIn("\r", toutes.getvalue())

    def test_saisie_interactive_et_cible_aleatoire_pouvant_atteindre_999(self):
        sortie = io.StringIO()
        with patch("builtins.input", side_effect=["7, 10; 25  50\t75/100", ""]), patch(
            "compte_dp.random.randint", return_value=999
        ) as aleatoire, redirect_stdout(sortie):
            main([])
        aleatoire.assert_called_once_with(100, 999)
        self.assertIn("Nombre à trouver : 999", sortie.getvalue())
        self.assertIn("Tirage : 7 10 25 50 75 100", sortie.getvalue())
        self.assertIn("999 = ", sortie.getvalue())

    def test_rejette_les_tirages_et_cibles_invalides(self):
        cas = [
            (["--plaques", "2", "2", "2", "3", "7", "9"], "nombre d’exemplaires"),
            (["--plaques", "11", "2", "100", "3", "7", "9"], "24 plaques"),
            (["--plaques", "2", "2", "100", "3", "7"], "--plaques"),
            (["--cible", "1000"], "cible doit être comprise entre 100 et 999"),
            (["--cible", "99"], "cible doit être comprise entre 100 et 999"),
        ]
        for commande, message in cas:
            with self.subTest(commande=commande):
                erreur = io.StringIO()
                with redirect_stderr(erreur), self.assertRaises(SystemExit) as arret:
                    main(commande)
                self.assertEqual(arret.exception.code, 2)
                self.assertIn(message, erreur.getvalue())
