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
