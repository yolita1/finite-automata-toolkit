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


if __name__ == "__main__":
    unittest.main()
