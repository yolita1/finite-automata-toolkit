"""Tests for the finite automaton data model."""

import unittest
from automaton import Automaton


class AutomatonTests(unittest.TestCase):
    def make_automaton(self, **changes):
        config = {
            "states": {"0", "1"},
            "alphabet": {"a"},
            "transitions": {("0", "a", "1")},
            "initial_states": {"0"},
            "final_states": {"1"},
        }
        config.update(changes)
        return Automaton(**config)

    def test_valid_automaton(self):
        automaton = self.make_automaton()
        self.assertEqual(automaton.transitions, {("0", "a", "1")})
        self.assertIsInstance(automaton.states, frozenset)

    def test_multiple_or_no_initial_states(self):
        for initial in ({"0", "1"}, set()):
            with self.subTest(initial=initial):
                self.assertEqual(
                    self.make_automaton(initial_states=initial).initial_states,
                    initial,
                )

    def test_unknown_initial_state(self):
        with self.assertRaises(ValueError):
            self.make_automaton(initial_states={"2"})

    def test_unknown_final_state(self):
        with self.assertRaises(ValueError):
            self.make_automaton(final_states={"2"})

    def test_unknown_endpoint(self):
        for transition in (("2", "a", "1"), ("0", "a", "2")):
            with self.subTest(transition=transition):
                with self.assertRaises(ValueError):
                    self.make_automaton(transitions={transition})

    def test_unknown_symbol(self):
        with self.assertRaises(ValueError):
            self.make_automaton(transitions={("0", "b", "1")})

    def test_invalid_alphabet(self):
        for symbol in ("", "ab"):
            with self.subTest(symbol=symbol):
                with self.assertRaises(ValueError):
                    self.make_automaton(alphabet={symbol}, transitions=set())

    def test_input_collection_is_copied(self):
        states = {"0", "1"}
        automaton = self.make_automaton(states=states)
        states.clear()
        self.assertEqual(automaton.states, {"0", "1"})


    def test_successeurs(self):
        automate = self.make_automaton(
            transitions={("0", "a", "0"), ("0", "a", "1")}
        )
        self.assertEqual(automate.successeurs({"0"}, "a"), {"0", "1"})
        self.assertEqual(automate.successeurs({"1"}, "a"), set())
        with self.assertRaises(ValueError):
            automate.successeurs({"2"}, "a")

    def test_reconnaissance(self):
        automate = self.make_automaton()
        self.assertTrue(automate.accepte("a"))
        for mot in ("", "aa", "b"):
            with self.subTest(mot=mot):
                self.assertFalse(automate.accepte(mot))

    def test_reconnaissance_non_deterministe(self):
        automate = self.make_automaton(
            transitions={("0", "a", "0"), ("0", "a", "1")}
        )
        self.assertTrue(automate.accepte("aa"))

    def test_mot_vide(self):
        self.assertTrue(self.make_automaton(final_states={"0"}).accepte(""))
        self.assertFalse(self.make_automaton(initial_states=set()).accepte(""))
        self.assertTrue(
            self.make_automaton(initial_states={"0", "1"}).accepte("")
        )


    def test_determinisation(self):
        automate = self.make_automaton(
            transitions={("0", "a", "0"), ("0", "a", "1")}
        )
        resultat = automate.determinise()
        self.assertEqual(len(resultat.initial_states), 1)
        for etat in resultat.states:
            for lettre in resultat.alphabet:
                self.assertEqual(len(resultat.successeurs({etat}, lettre)), 1)
        for mot in ("", "a", "aa", "aaa", "b"):
            self.assertEqual(resultat.accepte(mot), automate.accepte(mot))

    def test_determinisation_puits(self):
        resultat = self.make_automaton().determinise()
        self.assertEqual(len(resultat.states), 3)
        self.assertTrue(resultat.accepte("a"))
        self.assertFalse(resultat.accepte("aa"))

    def test_determinisation_initial_vide(self):
        resultat = self.make_automaton(initial_states=set()).determinise()
        self.assertEqual(len(resultat.states), 1)
        self.assertFalse(resultat.accepte(""))
        self.assertFalse(resultat.accepte("a"))

    def test_determinisation_multiples_initiaux(self):
        automate = self.make_automaton(initial_states={"0", "1"})
        resultat = automate.determinise()
        self.assertTrue(resultat.accepte(""))
        self.assertTrue(resultat.accepte("a"))
        self.assertFalse(resultat.accepte("aa"))


    def test_produit(self):
        a = self.make_automaton(
            alphabet={"a", "b"},
            transitions={("0", "a", "0"), ("0", "a", "1")}
        )
        b = self.make_automaton(
            alphabet={"a", "b"},
            transitions={("0", "b", "0"), ("0", "a", "1")}
        )
        u, i = a.union(b), a.intersection(b)
        for mot in ("", "a", "aa", "ba", "b", "ab", "c"):
            self.assertEqual(u.accepte(mot), a.accepte(mot) or b.accepte(mot))
            self.assertEqual(i.accepte(mot), a.accepte(mot) and b.accepte(mot))

    def test_produit_mot_vide(self):
        a = self.make_automaton(final_states={"0"})
        b = self.make_automaton()
        self.assertTrue(a.union(b).accepte(""))
        self.assertFalse(a.intersection(b).accepte(""))

    def test_produit_alphabet_vide(self):
        a = self.make_automaton(alphabet=set(), transitions=set(), final_states={"0"})
        b = self.make_automaton(alphabet=set(), transitions=set(), initial_states=set())
        self.assertTrue(a.union(b).accepte(""))
        self.assertFalse(a.intersection(b).accepte(""))

    def test_produit_alphabets_distincts(self):
        a = self.make_automaton()
        b = self.make_automaton(alphabet={"b"}, transitions=set())
        for operation in (a.union, a.intersection):
            with self.assertRaises(ValueError):
                operation(b)


    def test_complementaire(self):
        automate = self.make_automaton()
        resultat = automate.complementaire()
        for mot in ("", "a", "aa", "aaa"):
            self.assertEqual(resultat.accepte(mot), not automate.accepte(mot))
        self.assertFalse(resultat.accepte("b"))

    def test_complementaire_initial_vide(self):
        automate = self.make_automaton(initial_states=set())
        resultat = automate.complementaire()
        for mot in ("", "a", "aa"):
            self.assertTrue(resultat.accepte(mot))

    def test_complementaire_alphabet_vide(self):
        automate = self.make_automaton(alphabet=set(), transitions=set())
        self.assertTrue(automate.complementaire().accepte(""))
        self.assertFalse(automate.complementaire().accepte("a"))


    def test_difference(self):
        a = self.make_automaton(
            transitions={("0", "a", "0"), ("0", "a", "1")}
        )
        b = self.make_automaton()
        resultat = a.difference(b)
        for mot in ("", "a", "aa", "aaa", "b"):
            self.assertEqual(resultat.accepte(mot),
                             a.accepte(mot) and not b.accepte(mot))

    def test_difference_identique(self):
        a = self.make_automaton()
        for mot in ("", "a", "aa"):
            self.assertFalse(a.difference(a).accepte(mot))

    def test_difference_mot_vide(self):
        a = self.make_automaton(alphabet=set(), transitions=set(),
                                final_states={"0"})
        b = self.make_automaton(alphabet=set(), transitions=set())
        self.assertTrue(a.difference(b).accepte(""))
        self.assertFalse(b.difference(a).accepte(""))

    def test_difference_alphabets_distincts(self):
        a = self.make_automaton()
        b = self.make_automaton(alphabet={"b"}, transitions=set())
        with self.assertRaises(ValueError):
            a.difference(b)


    def test_langage_non_vide(self):
        self.assertFalse(self.make_automaton().est_vide())

    def test_langage_vide_cycle(self):
        automate = self.make_automaton(transitions={("0", "a", "0")})
        self.assertTrue(automate.est_vide())

    def test_langage_mot_vide(self):
        automate = self.make_automaton(
            initial_states={"0", "1"}, alphabet=set(), transitions=set()
        )
        self.assertFalse(automate.est_vide())

    def test_langage_vide_sans_initial_ou_final(self):
        self.assertTrue(self.make_automaton(initial_states=set()).est_vide())
        self.assertTrue(self.make_automaton(final_states=set()).est_vide())


    def test_equivalence_renommage(self):
        a = self.make_automaton()
        b = Automaton({"x", "y"}, {"a"}, {("x", "a", "y")}, {"x"}, {"y"})
        self.assertTrue(a.est_equivalent(b))
        self.assertTrue(a.est_equivalent(a.determinise()))

    def test_equivalence_langages_distincts(self):
        a = self.make_automaton()
        b = self.make_automaton(final_states={"0"})
        self.assertFalse(a.est_equivalent(b))
        self.assertFalse(b.est_equivalent(a))

    def test_equivalence_langages_vides(self):
        a = self.make_automaton(initial_states=set())
        b = self.make_automaton(final_states=set())
        self.assertTrue(a.est_equivalent(b))

    def test_equivalence_alphabets_distincts(self):
        a = self.make_automaton()
        b = self.make_automaton(alphabet={"b"}, transitions=set())
        with self.assertRaises(ValueError):
            a.est_equivalent(b)


    def test_minimisation_etats_equivalents(self):
        a = Automaton(
            {"0", "1", "2", "3"}, {"a", "b"},
            {("0", "a", "1"), ("0", "b", "2"),
             ("1", "a", "1"), ("1", "b", "1"),
             ("2", "a", "2"), ("2", "b", "2"),
             ("3", "a", "3"), ("3", "b", "3")}, {"0"}, {"1", "2"}
        )
        b = a.minimise()
        self.assertEqual(len(b.states), 2)
        self.assertTrue(a.est_equivalent(b))

    def test_minimisation_langage_fini(self):
        a = self.make_automaton()
        b = a.minimise()
        self.assertEqual(len(b.states), 3)
        self.assertTrue(a.est_equivalent(b))
        self.assertEqual(len(b.minimise().states), len(b.states))

    def test_minimisation_langages_triviaux(self):
        for a in (
            self.make_automaton(initial_states=set()),
            self.make_automaton(alphabet=set(), transitions=set(),
                                final_states={"0"}),
            self.make_automaton(final_states={"0", "1"},
                                transitions={("0", "a", "1"), ("1", "a", "1")}),
        ):
            b = a.minimise()
            self.assertEqual(len(b.states), 1)
            self.assertTrue(a.est_equivalent(b))

    def test_minimisation_non_deterministe(self):
        a = self.make_automaton(transitions={("0", "a", "0"), ("0", "a", "1")})
        b = a.minimise()
        self.assertEqual(len(b.states), 2)
        self.assertTrue(a.est_equivalent(b))


    def test_pipeline_suffixe_01(self):
        from itertools import product

        a = Automaton(
            {"0", "1", "2"}, {"0", "1"},
            {("0", "0", "0"), ("0", "1", "0"),
             ("0", "0", "1"), ("1", "1", "2")},
            {"0"}, {"2"}
        )

        b = a.minimise()
        c = b.complementaire()

        self.assertEqual(len(b.states), 3)
        self.assertTrue(a.est_equivalent(b))
        self.assertTrue(b.intersection(c).est_vide())

        union = b.union(c)

        for n in range(7):
            for lettres in product("01", repeat=n):
                mot = "".join(lettres)
                attendu = mot.endswith("01")

                self.assertEqual(a.accepte(mot), attendu)
                self.assertEqual(b.accepte(mot), attendu)
                self.assertEqual(c.accepte(mot), not attendu)
                self.assertTrue(union.accepte(mot))


if __name__ == "__main__":
    unittest.main()
