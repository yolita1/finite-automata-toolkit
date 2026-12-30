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

    def _produit(self, autre, est_final):
        """Construit le produit de deux automates sur le même alphabet."""
        if self.alphabet != autre.alphabet:
            raise ValueError("Les alphabets doivent être identiques.")
        a, b = self.determinise(), autre.determinise()
        delta_a = {(p, l): r for p, l, r in a.transitions}
        delta_b = {(q, l): r for q, l, r in b.transitions}
        couples = [(p, q) for p in a.states for q in b.states]
        noms = {(p, q): f"{p}:{q}" for p, q in couples}
        transitions = {
            (noms[p, q], l, noms[delta_a[p, l], delta_b[q, l]])
            for p, q in couples for l in a.alphabet
        }
        finaux = {
            noms[p, q] for p, q in couples
            if est_final(p in a.final_states, q in b.final_states)
        }
        return Automaton(noms.values(), a.alphabet, transitions,
                         {noms["D0", "D0"]}, finaux)

    def union(self, autre):
        return self._produit(autre, lambda x, y: x or y)

    def intersection(self, autre):
        return self._produit(autre, lambda x, y: x and y)

    def complementaire(self) -> "Automaton":
        """Reconnaît le complémentaire du langage dans alphabet*."""
        automate = self.determinise()
        return Automaton(
            automate.states, automate.alphabet, automate.transitions,
            automate.initial_states, automate.states - automate.final_states
        )

    def difference(self, autre: "Automaton") -> "Automaton":
        """Reconnaît les mots acceptés par self mais pas par autre."""
        return self._produit(autre, lambda x, y: x and not y)

    def est_vide(self) -> bool:
        voisins = {etat: set() for etat in self.states}

        for depart, _, arrivee in self.transitions:
            voisins[depart].add(arrivee)

        visites = set(self.initial_states)
        en_attente = list(visites)

        while en_attente:
            etat = en_attente.pop()

            if etat in self.final_states:
                return False

            for suivant in voisins[etat] - visites:
                visites.add(suivant)
                en_attente.append(suivant)

        return True

    def est_equivalent(self, autre: "Automaton") -> bool:
        """Indique si les deux automates reconnaissent le même langage."""
        return self._produit(
            autre, lambda x, y: x != y
        ).est_vide()

    def minimise(self) -> "Automaton":
        """Construit un automate déterministe complet minimal."""
        a = self.determinise()
        delta = {(p, l): q for p, l, q in a.transitions}
        lettres = sorted(a.alphabet)

        classes = {p: int(p in a.final_states)
                   for p in a.states}

        while True:
            groupes = {}
            nouvelles = {}

            for p in sorted(a.states):
                signature = (
                    classes[p],
                    tuple(classes[delta[p, l]] for l in lettres)
                )
                nouvelles[p] = groupes.setdefault(
                    signature, len(groupes)
                )

            if nouvelles == classes:
                break

            classes = nouvelles

        noms = {p: f"M{c}" for p, c in classes.items()}

        return Automaton(
            noms.values(), a.alphabet,
            {(noms[p], l, noms[q]) for p, l, q in a.transitions},
            {noms[p] for p in a.initial_states},
            {noms[p] for p in a.final_states}
        )
