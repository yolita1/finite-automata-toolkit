"""Finite automata without epsilon transitions."""

from collections.abc import Iterable

Transition = tuple[str, str, str]


class Automaton:
    """Represent an automaton (Q, alphabet, transitions, I, F)."""

    def __init__(
        self,
        states: Iterable[str],
        alphabet: Iterable[str],
        transitions: Iterable[Transition],
        initial_states: Iterable[str],
        final_states: Iterable[str],
    ) -> None:
        self.states = frozenset(states)
        self.alphabet = frozenset(alphabet)
        self.transitions = frozenset(transitions)
        self.initial_states = frozenset(initial_states)
        self.final_states = frozenset(final_states)

        if not self.initial_states <= self.states:
            raise ValueError("Initial states must belong to Q.")
        if not self.final_states <= self.states:
            raise ValueError("Final states must belong to Q.")
        if any(len(symbol) != 1 for symbol in self.alphabet):
            raise ValueError("Alphabet symbols must be single characters.")

        for source, symbol, target in self.transitions:
            if source not in self.states or target not in self.states:
                raise ValueError("Transition endpoints must belong to Q.")
            if symbol not in self.alphabet:
                raise ValueError("Transition symbol must belong to the alphabet.")

    def successeurs(self, etats: Iterable[str], lettre: str) -> set[str]:
        """Calcule les états accessibles en lisant une lettre."""
        etats = frozenset(etats)
        if not etats <= self.states:
            raise ValueError("Les états doivent appartenir à Q.")

        return {
            arrivee
            for depart, symbole, arrivee in self.transitions
            if depart in etats and symbole == lettre
        }

    def accepte(self, mot: str) -> bool:
        """Indique si le mot appartient au langage de l'automate."""
        etats = self.initial_states

        for lettre in mot:
            etats = self.successeurs(etats, lettre)

        return bool(etats & self.final_states)

    def determinise(self) -> "Automaton":
        """Construit un automate déterministe reconnaissant le même langage."""
        initial = self.initial_states
        noms = {initial: "D0"}
        en_attente = [initial]
        transitions = set()

        while en_attente:
            etats = en_attente.pop()

            for lettre in sorted(self.alphabet):
                suivants = frozenset(self.successeurs(etats, lettre))

                if suivants not in noms:
                    noms[suivants] = f"D{len(noms)}"
                    en_attente.append(suivants)

                transitions.add((noms[etats], lettre, noms[suivants]))

        finaux = {
            nom for etats, nom in noms.items()
            if etats & self.final_states
        }

        return Automaton(
            noms.values(), self.alphabet,
            transitions, {"D0"}, finaux
        )
