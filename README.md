# Finite Automata Toolkit

An independent Python implementation of finite automata and algorithms from formal language theory.

## Data model

An automaton is a tuple A = (Q, Σ, Δ, I, F), where Q is a finite set of states, Σ is an alphabet, Δ is a transition relation, and I and F are subsets of Q.

The current implementation supports nondeterministic automata with zero or more initial states, single-character alphabet symbols, and no epsilon transitions. The constructor validates the defining set inclusions.

## Run tests

Requires Python 3.10 or later. No third-party dependencies.

```sh
python -m unittest -v
```

## Roadmap

- Word recognition and successor computation
- Determinism, completion and subset construction
- Language operations
- Minimization and language equivalence
- Text analysis and examples
